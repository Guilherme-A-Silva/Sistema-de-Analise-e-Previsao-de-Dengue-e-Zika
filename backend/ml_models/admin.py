from django.contrib import admin
from .models import ModeloML, Predicao


@admin.register(ModeloML)
class ModeloMLAdmin(admin.ModelAdmin):
    list_display = ['nome', 'tipo_modelo', 'municipio', 'precisao', 'ativo', 'data_treinamento']
    list_filter = ['tipo_modelo', 'ativo', 'data_treinamento']
    search_fields = ['nome', 'municipio__nome']
    date_hierarchy = 'data_treinamento'


@admin.register(Predicao)
class PredicaoAdmin(admin.ModelAdmin):
    list_display = ['modelo', 'municipio', 'data_predicao', 'casos_previstos', 'casos_reais', 'erro']
    list_filter = ['modelo', 'municipio', 'data_predicao']
    search_fields = ['municipio__nome', 'modelo__nome']
    date_hierarchy = 'data_predicao'

