from django.urls import path # type: ignore
from .views import  NitAPIView, RazonSocialAPIView, ResponsabilidadesFiscalesAPIView, ResponsabilidadXNITAPIView, ProductosAPIView, FechaAPIView, RolAPIView, PermisoAPIView, RolxPermisoAPIView, FacturaAPIView, EstadoAPIView
from .api.upload_xml import UploadXMLView
from .api.causacion import FacturaCausacionView
from .api.maestro import LlavesRetencionView
from rest_framework_simplejwt.views import TokenRefreshView # type: ignore

# Definir acciones para los ViewSets
viewset_actions = {
    'get': 'list',
    'post': 'create',
    'put': 'update',
    'patch': 'partial_update',
    'delete': 'destroy'
}

urlpatterns = [
    path('rol-x-permiso/', RolxPermisoAPIView.as_view(viewset_actions), name='rol-x-permiso'),
]