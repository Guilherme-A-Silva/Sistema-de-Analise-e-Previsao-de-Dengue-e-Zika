from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta, datetime
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    Municipio, CasoDengue, VariavelAmbiental,
    VariavelSocioeconomica, DadosLimpezaPublica, AgregacaoCasos
)
from .serializers import (
    MunicipioSerializer, CasoDengueSerializer, VariavelAmbientalSerializer,
    VariavelSocioeconomicaSerializer, DadosLimpezaPublicaSerializer,
    AgregacaoCasosSerializer, EstatisticasCasosSerializer, PredicaoSerializer
)


class MunicipioViewSet(viewsets.ModelViewSet):
    queryset = Municipio.objects.all()
    serializer_class = MunicipioSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['estado', 'nome']
    search_fields = ['nome', 'codigo_ibge']
    ordering_fields = ['nome', 'populacao']


class CasoDengueViewSet(viewsets.ModelViewSet):
    queryset = CasoDengue.objects.select_related('municipio').all()
    serializer_class = CasoDengueSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['municipio', 'tipo_doenca', 'status', 'data_notificacao']
    search_fields = ['bairro', 'municipio__nome']
    ordering_fields = ['data_notificacao', 'criado_em']
    
    @action(detail=False, methods=['get'])
    def estatisticas(self, request):
        """Retorna estatísticas agregadas de casos"""
        municipio_id = request.query_params.get('municipio')
        data_inicio = request.query_params.get('data_inicio')
        data_fim = request.query_params.get('data_fim')
        tipo_doenca = request.query_params.get('tipo_doenca')
        
        queryset = CasoDengue.objects.filter(status='CONFIRMADO')
        
        if municipio_id:
            queryset = queryset.filter(municipio_id=municipio_id)
        if data_inicio:
            queryset = queryset.filter(data_notificacao__gte=data_inicio)
        if data_fim:
            queryset = queryset.filter(data_notificacao__lte=data_fim)
        if tipo_doenca:
            queryset = queryset.filter(tipo_doenca=tipo_doenca)
        
        stats = queryset.values('municipio__nome').annotate(
            total_casos=Count('id'),
            casos_dengue=Count('id', filter=Q(tipo_doenca='DENGUE')),
            casos_zika=Count('id', filter=Q(tipo_doenca='ZIKA')),
            casos_chikungunya=Count('id', filter=Q(tipo_doenca='CHIKUNGUNYA')),
        )
        
        resultado = []
        for stat in stats:
            municipio = Municipio.objects.get(nome=stat['municipio__nome'])
            populacao = municipio.populacao or 100000  # Default se não houver população
            
            resultado.append({
                'municipio': stat['municipio__nome'],
                'total_casos': stat['total_casos'],
                'casos_dengue': stat['casos_dengue'],
                'casos_zika': stat['casos_zika'],
                'casos_chikungunya': stat['casos_chikungunya'],
                'taxa_incidencia': (stat['total_casos'] / populacao) * 100000 if populacao > 0 else 0,
                'periodo_inicio': data_inicio or queryset.earliest('data_notificacao').data_notificacao if queryset.exists() else None,
                'periodo_fim': data_fim or queryset.latest('data_notificacao').data_notificacao if queryset.exists() else None,
            })
        
        serializer = EstatisticasCasosSerializer(resultado, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def georreferenciamento(self, request):
        """Retorna casos georreferenciados para visualização em mapa"""
        municipio_id = request.query_params.get('municipio')
        data_inicio = request.query_params.get('data_inicio')
        data_fim = request.query_params.get('data_fim')
        tipo_doenca = request.query_params.get('tipo_doenca')
        
        queryset = CasoDengue.objects.filter(
            status='CONFIRMADO',
            latitude__isnull=False,
            longitude__isnull=False
        ).select_related('municipio')
        
        if municipio_id:
            queryset = queryset.filter(municipio_id=municipio_id)
        if data_inicio:
            queryset = queryset.filter(data_notificacao__gte=data_inicio)
        if data_fim:
            queryset = queryset.filter(data_notificacao__lte=data_fim)
        if tipo_doenca:
            queryset = queryset.filter(tipo_doenca=tipo_doenca)
        
        casos = []
        for caso in queryset:
            casos.append({
                'id': caso.id,
                'latitude': caso.latitude,
                'longitude': caso.longitude,
                'tipo_doenca': caso.tipo_doenca,
                'data_notificacao': caso.data_notificacao,
                'municipio': caso.municipio.nome,
                'bairro': caso.bairro,
            })
        
        return Response(casos)
    
    @action(detail=False, methods=['get'])
    def hotspots(self, request):
        """Identifica hotspots (áreas de maior concentração de casos)"""
        municipio_id = request.query_params.get('municipio')
        raio_km = float(request.query_params.get('raio_km', 5.0))
        min_casos = int(request.query_params.get('min_casos', 10))
        
        queryset = CasoDengue.objects.filter(
            status='CONFIRMADO',
            latitude__isnull=False,
            longitude__isnull=False
        )
        
        if municipio_id:
            queryset = queryset.filter(municipio_id=municipio_id)
        
        # Agrupar por bairro ou coordenadas aproximadas
        from django.db.models import Count
        hotspots = queryset.values('bairro', 'municipio__nome').annotate(
            total_casos=Count('id'),
            lat_media=Avg('latitude'),
            lng_media=Avg('longitude')
        ).filter(total_casos__gte=min_casos).order_by('-total_casos')
        
        resultado = []
        for hotspot in hotspots:
            resultado.append({
                'bairro': hotspot['bairro'] or 'Não informado',
                'municipio': hotspot['municipio__nome'],
                'total_casos': hotspot['total_casos'],
                'latitude': hotspot['lat_media'],
                'longitude': hotspot['lng_media'],
                'raio_km': raio_km,
            })
        
        return Response(resultado)


class VariavelAmbientalViewSet(viewsets.ModelViewSet):
    queryset = VariavelAmbiental.objects.select_related('municipio').all()
    serializer_class = VariavelAmbientalSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['municipio', 'tipo_variavel', 'data']
    ordering_fields = ['data', 'valor']


class VariavelSocioeconomicaViewSet(viewsets.ModelViewSet):
    queryset = VariavelSocioeconomica.objects.select_related('municipio').all()
    serializer_class = VariavelSocioeconomicaSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['municipio', 'tipo_variavel', 'ano']
    ordering_fields = ['ano', 'valor']


class DadosLimpezaPublicaViewSet(viewsets.ModelViewSet):
    queryset = DadosLimpezaPublica.objects.select_related('municipio').all()
    serializer_class = DadosLimpezaPublicaSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['municipio', 'data']
    ordering_fields = ['data']


class AgregacaoCasosViewSet(viewsets.ModelViewSet):
    queryset = AgregacaoCasos.objects.select_related('municipio').all()
    serializer_class = AgregacaoCasosSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['municipio', 'periodo', 'data']
    ordering_fields = ['data', 'total_casos']
    
    @action(detail=False, methods=['get'])
    def serie_temporal(self, request):
        """Retorna série temporal de casos agregados"""
        municipio_id = request.query_params.get('municipio')
        periodo = request.query_params.get('periodo', 'DIARIO')
        data_inicio = request.query_params.get('data_inicio')
        data_fim = request.query_params.get('data_fim')
        
        queryset = AgregacaoCasos.objects.filter(periodo=periodo)
        
        if municipio_id:
            queryset = queryset.filter(municipio_id=municipio_id)
        if data_inicio:
            queryset = queryset.filter(data__gte=data_inicio)
        if data_fim:
            queryset = queryset.filter(data__lte=data_fim)
        
        queryset = queryset.order_by('data')
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

