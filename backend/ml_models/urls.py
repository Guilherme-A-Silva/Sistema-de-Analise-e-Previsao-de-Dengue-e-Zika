from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ModeloMLViewSet, PredicaoViewSet

router = DefaultRouter()
router.register(r'modelos', ModeloMLViewSet, basename='modelo')
router.register(r'predicoes', PredicaoViewSet, basename='predicao')

urlpatterns = [
    path('', include(router.urls)),
]

