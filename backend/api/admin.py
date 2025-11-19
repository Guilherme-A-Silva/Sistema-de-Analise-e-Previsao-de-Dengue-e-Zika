from django.contrib import admin
from .models import (
    Municipio, CasoDengue, VariavelAmbiental,
    VariavelSocioeconomica, DadosLimpezaPublica, AgregacaoCasos
)


@admin.register(Municipio)
class MunicipioAdmin(admin.ModelAdmin):
    list_display = ['nome', 'estado', 'codigo_ibge', 'populacao']
    search_fields = ['nome', 'codigo_ibge']
    list_filter = ['estado']


@admin.register(CasoDengue)
class CasoDengueAdmin(admin.ModelAdmin):
    list_display = ['tipo_doenca', 'municipio', 'data_notificacao', 'status', 'bairro']
    list_filter = ['tipo_doenca', 'status', 'data_notificacao', 'municipio']
    search_fields = ['municipio__nome', 'bairro']
    date_hierarchy = 'data_notificacao'


@admin.register(VariavelAmbiental)
class VariavelAmbientalAdmin(admin.ModelAdmin):
    list_display = ['tipo_variavel', 'municipio', 'data', 'valor', 'unidade']
    list_filter = ['tipo_variavel', 'municipio', 'data']
    date_hierarchy = 'data'


@admin.register(VariavelSocioeconomica)
class VariavelSocioeconomicaAdmin(admin.ModelAdmin):
    list_display = ['tipo_variavel', 'municipio', 'ano', 'valor']
    list_filter = ['tipo_variavel', 'municipio', 'ano']


@admin.register(DadosLimpezaPublica)
class DadosLimpezaPublicaAdmin(admin.ModelAdmin):
    list_display = ['municipio', 'data', 'quantidade_locais_limpos', 'quantidade_imoveis_abandonados']
    list_filter = ['municipio', 'data']
    date_hierarchy = 'data'


@admin.register(AgregacaoCasos)
class AgregacaoCasosAdmin(admin.ModelAdmin):
    list_display = ['municipio', 'data', 'periodo', 'total_casos', 'casos_dengue', 'casos_zika']
    list_filter = ['municipio', 'periodo', 'data']
    date_hierarchy = 'data'

