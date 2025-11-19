from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.conf import settings
from datetime import timedelta, datetime
import pandas as pd
import numpy as np
import os
from django_filters.rest_framework import DjangoFilterBackend

from .models import ModeloML, Predicao
from .serializers import ModeloMLSerializer, PredicaoSerializer
from api.models import CasoDengue, AgregacaoCasos, Municipio
from .lstm_model import LSTMPredictor


class ModeloMLViewSet(viewsets.ModelViewSet):
    queryset = ModeloML.objects.all()
    serializer_class = ModeloMLSerializer
    
    @action(detail=False, methods=['post'])
    def treinar_lstm(self, request):
        """Treina um modelo LSTM para predição de casos"""
        municipio_id = request.data.get('municipio_id')
        data_inicio = request.data.get('data_inicio')
        data_fim = request.data.get('data_fim')
        sequence_length = int(request.data.get('sequence_length', 30))
        epochs = int(request.data.get('epochs', 100))
        
        try:
            municipio = Municipio.objects.get(id=municipio_id)
        except Municipio.DoesNotExist:
            return Response(
                {'erro': 'Município não encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Buscar dados agregados
        queryset = AgregacaoCasos.objects.filter(
            municipio=municipio,
            periodo='DIARIO'
        ).order_by('data')
        
        if data_inicio:
            queryset = queryset.filter(data__gte=data_inicio)
        if data_fim:
            queryset = queryset.filter(data__lte=data_fim)
        
        if queryset.count() < sequence_length * 2:
            return Response(
                {'erro': f'Dados insuficientes. Necessário pelo menos {sequence_length * 2} registros'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Preparar dados
        df = pd.DataFrame(list(queryset.values('data', 'total_casos')))
        df['data'] = pd.to_datetime(df['data'])
        df = df.set_index('data').sort_index()
        
        # Dividir em treino e validação (80/20)
        split_idx = int(len(df) * 0.8)
        train_data = df[:split_idx]['total_casos']
        val_data = df[split_idx:]['total_casos']
        
        # Treinar modelo
        predictor = LSTMPredictor(sequence_length=sequence_length)
        X_train, y_train = predictor.prepare_data(train_data)
        X_val, y_val = predictor.prepare_data(val_data)
        
        history = predictor.train(X_train, y_train, X_val, y_val, epochs=epochs)
        
        # Avaliar
        metrics = predictor.evaluate(X_val, y_val)
        
        # Salvar modelo
        modelo_nome = f"LSTM_{municipio.nome}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        modelo_path = os.path.join(settings.ML_MODELS_DIR, f"{modelo_nome}.h5")
        predictor.save_model(modelo_path)
        
        # Criar registro no banco
        modelo_ml = ModeloML.objects.create(
            nome=modelo_nome,
            tipo_modelo='LSTM',
            municipio=municipio,
            arquivo_modelo=modelo_path,
            precisao=metrics['r2_score'],
            mae=metrics['mae'],
            mse=metrics['mse'],
            r2_score=metrics['r2_score'],
            parametros={
                'sequence_length': sequence_length,
                'epochs': epochs,
                'data_inicio': data_inicio,
                'data_fim': data_fim,
            }
        )
        
        return Response({
            'modelo_id': modelo_ml.id,
            'precisao': metrics['r2_score'],
            'mae': metrics['mae'],
            'mse': metrics['mse'],
            'rmse': metrics['rmse'],
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def prever(self, request, pk=None):
        """Faz predições usando um modelo treinado"""
        modelo = self.get_object()
        municipio_id = request.data.get('municipio_id')
        dias_futuros = int(request.data.get('dias_futuros', 7))
        
        try:
            municipio = Municipio.objects.get(id=municipio_id)
        except Municipio.DoesNotExist:
            return Response(
                {'erro': 'Município não encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if modelo.tipo_modelo != 'LSTM':
            return Response(
                {'erro': 'Tipo de modelo não suportado para predição automática'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Buscar dados históricos
        queryset = AgregacaoCasos.objects.filter(
            municipio=municipio,
            periodo='DIARIO'
        ).order_by('data')
        
        if queryset.count() < modelo.parametros.get('sequence_length', 30):
            return Response(
                {'erro': 'Dados históricos insuficientes'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Preparar dados
        df = pd.DataFrame(list(queryset.values('data', 'total_casos')))
        df['data'] = pd.to_datetime(df['data'])
        df = df.set_index('data').sort_index()
        
        # Carregar e usar modelo
        predictor = LSTMPredictor(sequence_length=modelo.parametros.get('sequence_length', 30))
        predictor.load_model(modelo.arquivo_modelo.path)
        
        # Fazer predições
        predictions = predictor.predict(df['total_casos'], days_ahead=dias_futuros)
        
        # Criar predições no banco
        data_base = df.index[-1]
        predicoes_criadas = []
        
        for i, pred in enumerate(predictions):
            data_predicao = data_base + timedelta(days=i+1)
            
            predicao = Predicao.objects.create(
                modelo=modelo,
                municipio=municipio,
                data_predicao=data_predicao,
                casos_previstos=max(0, round(pred)),  # Garantir não negativo
                intervalo_confianca_min=max(0, round(pred * 0.8)),
                intervalo_confianca_max=round(pred * 1.2),
            )
            predicoes_criadas.append(predicao)
        
        serializer = PredicaoSerializer(predicoes_criadas, many=True)
        return Response(serializer.data)


class PredicaoViewSet(viewsets.ModelViewSet):
    queryset = Predicao.objects.select_related('modelo', 'municipio').all()
    serializer_class = PredicaoSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['municipio', 'modelo', 'data_predicao']

