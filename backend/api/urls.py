from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MunicipioViewSet, CasoDengueViewSet, VariavelAmbientalViewSet,
    VariavelSocioeconomicaViewSet, DadosLimpezaPublicaViewSet,
    AgregacaoCasosViewSet
)

router = DefaultRouter()
router.register(r'municipios', MunicipioViewSet, basename='municipio')
router.register(r'casos', CasoDengueViewSet, basename='caso')
router.register(r'variaveis-ambientais', VariavelAmbientalViewSet, basename='variavel-ambiental')
router.register(r'variaveis-socioeconomicas', VariavelSocioeconomicaViewSet, basename='variavel-socioeconomica')
router.register(r'limpeza-publica', DadosLimpezaPublicaViewSet, basename='limpeza-publica')
router.register(r'agregacoes', AgregacaoCasosViewSet, basename='agregacao')

urlpatterns = [
    path('', include(router.urls)),
]

