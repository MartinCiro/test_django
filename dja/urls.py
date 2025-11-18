from django.urls import path, include # type: ignore
from rest_framework.routers import SimpleRouter # type: ignore
from core.views import (UsuarioAPIView, RolAPIView, PermisoAPIView, EstadoAPIView)

router = SimpleRouter()

router.register(r'rol', RolAPIView, basename='rol')
router.register(r'estado', EstadoAPIView, basename='estado')
router.register(r'permiso', PermisoAPIView, basename='permiso')
router.register(r'usuarios', UsuarioAPIView, basename='usuarios')
urlpatterns = [
    path('', include(router.urls)),
]
