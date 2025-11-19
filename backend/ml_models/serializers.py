from rest_framework import serializers
from .models import ModeloML, Predicao


class ModeloMLSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    
    class Meta:
        model = ModeloML
        fields = '__all__'
        read_only_fields = ['data_treinamento', 'data_atualizacao']


class PredicaoSerializer(serializers.ModelSerializer):
    municipio_nome = serializers.CharField(source='municipio.nome', read_only=True)
    modelo_nome = serializers.CharField(source='modelo.nome', read_only=True)
    modelo_tipo = serializers.CharField(source='modelo.tipo_modelo', read_only=True)
    
    class Meta:
        model = Predicao
        fields = '__all__'
        read_only_fields = ['criado_em']

