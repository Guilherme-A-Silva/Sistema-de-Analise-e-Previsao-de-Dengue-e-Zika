from rest_framework import serializers
from .models import (
    Municipio, CasoDengue, VariavelAmbiental,
    VariavelSocioeconomica, DadosLimpezaPublica, AgregacaoCasos
)


class MunicipioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Municipio
        fields = '__all__'


class CasoDengueSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    municipio_estado = serializers.CharField(source='municipio.estado', read_only=True)
    
    class Meta:
        model = CasoDengue
        fields = '__all__'
        read_only_fields = ['criado_em', 'atualizado_em']


class VariavelAmbientalSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    
    class Meta:
        model = VariavelAmbiental
        fields = '__all__'
        read_only_fields = ['criado_em']


class VariavelSocioeconomicaSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    
    class Meta:
        model = VariavelSocioeconomica
        fields = '__all__'
        read_only_fields = ['criado_em']


class DadosLimpezaPublicaSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    
    class Meta:
        model = DadosLimpezaPublica
        fields = '__all__'
        read_only_fields = ['criado_em']


class AgregacaoCasosSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    
    class Meta:
        model = AgregacaoCasos
        fields = '__all__'
        read_only_fields = ['criado_em']


class EstatisticasCasosSerializer(serializers.Serializer):
    """Serializer para estatísticas agregadas de casos"""
    municipio = serializers.CharField()
    total_casos = serializers.IntegerField()
    casos_dengue = serializers.IntegerField()
    casos_zika = serializers.IntegerField()
    casos_chikungunya = serializers.IntegerField()
    periodo_inicio = serializers.DateField()
    periodo_fim = serializers.DateField()
    taxa_incidencia = serializers.FloatField()


class PredicaoSerializer(serializers.Serializer):
    """Serializer para predições de casos"""
    municipio = serializers.CharField()
    data_predicao = serializers.DateField()
    casos_previstos = serializers.FloatField()
    intervalo_confianca_min = serializers.FloatField()
    intervalo_confianca_max = serializers.FloatField()
    modelo_usado = serializers.CharField()
    precisao = serializers.FloatField()

