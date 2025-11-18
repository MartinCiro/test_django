from django.urls import path # type: ignore
from .views import  RolxPermisoAPIView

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