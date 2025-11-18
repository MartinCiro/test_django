from rest_framework import status # type: ignore
from .api.Model_req_api import BaseAPIView
from rest_framework.decorators import action # type: ignore
from rest_framework.permissions import AllowAny

from .models import (Usuarios, Rol, Permiso, RolxPermiso, Estado)
from .serializers import (UsuarioSerializer, RolSerializer, PermisoSerializer, RolxPermisoSerializer, EstadoSerializer)

class UsuarioAPIView(BaseAPIView):
    model = Usuarios
    serializer_class = UsuarioSerializer
    queryset = Usuarios.objects.all()

    # Tus acciones personalizadas
    @action(detail=False, methods=['post'], url_path='login', permission_classes=[AllowAny])
    def login(self, request):
        return self.login_user(request)

    @action(detail=False, methods=['post'], url_path='register', permission_classes=[AllowAny])
    def register(self, request):
        return self.create(request)
    
class RolAPIView(BaseAPIView):
    """Vista para manejar productos con ID en el body"""
    print("RolAPIView")
    model = Rol
    serializer_class = RolSerializer
    queryset = Rol.objects.all()

class PermisoAPIView(BaseAPIView):
    """Vista para manejar productos con ID en el body"""
    model = Permiso
    serializer_class = PermisoSerializer
    queryset = Permiso.objects.all()

class RolxPermisoAPIView(BaseAPIView):
    """Vista para manejar productos con ID en el body"""
    model = RolxPermiso
    serializer_class = RolxPermisoSerializer
    queryset = RolxPermiso.objects.all()

    def create(self, request, *args, **kwargs):
        # Copiamos los datos del request
        data = request.data.copy()
        
        # Verificamos si se ha proporcionado una lista de permisos
        permisos = data.get('permisos', []) 
        
        # Si la lista de permisos está vacía, asignamos el permiso 'leer' por defecto
        if not permisos:
            permiso_leer = Permiso.objects.filter(nombre="Lee").first()
            
            if permiso_leer:
                # Si encontramos el permiso "leer", lo asignamos
                permisos = [permiso_leer.uuid]
            else:
                # Si no se encuentra el permiso 'leer', devolvemos un error
                return self.create_response(status.HTTP_400_BAD_REQUEST, None, "No se encontró el permiso 'leer' en la base de datos.")
        
        # Aseguramos que los permisos sean únicos en la lista
        permisos = list(set(permisos))
        
        # Si se está creando para un rol específico, obtenemos su UUID o ID
        rol_uuid = data.get('rol')  # Debe ser proporcionado en el request
        
        if not rol_uuid:
            return self.create_response(status.HTTP_400_BAD_REQUEST, None, "El rol es requerido.")

        # Eliminamos los permisos previos para este rol (si existen)
        self.model.objects.filter(rol__uuid=rol_uuid).delete()
        
        # Creamos los nuevos permisos para el rol
        for permiso_uuid in permisos:
            # Verificamos que el permiso realmente exista
            permiso = Permiso.objects.filter(uuid=permiso_uuid).first()
            if permiso:
                # Si el permiso existe, lo agregamos al modelo RolxPermiso
                RolxPermiso.objects.create(rol_id=rol_uuid, permiso=permiso)
            else:
                # Si el permiso no existe, devolvemos un error
                return self.create_response(status.HTTP_400_BAD_REQUEST, None, f"El permiso con UUID {permiso_uuid} no existe.")
        
        return self.create_response(status.HTTP_201_CREATED, None, "Permisos asignados correctamente al rol")
    
    def list(self, request, *args, **kwargs):
        # Obtener el parámetro 'uuid' de la consulta
        uuid_param = request.query_params.get('uuid', None)

        if uuid_param:
            try:
                # Buscamos el rol específico usando su UUID
                rol = Rol.objects.get(uuid=uuid_param)

                # Obtenemos los permisos asociados al rol utilizando el modelo RolxPermiso
                rolxpermisos = RolxPermiso.objects.filter(rol=rol)
                
                # Agrupamos los permisos por nombre de permiso
                permisos_nombre = [rolxpermiso.permiso.nombre for rolxpermiso in rolxpermisos]

                # Devolvemos el rol con sus permisos agrupados por nombre
                return self.create_response(
                    status.HTTP_200_OK, 
                    {"rol": rol.nombre, "permisos": permisos_nombre}
                )
            
            except Rol.DoesNotExist:
                return self.create_response(status.HTTP_404_NOT_FOUND, None, "Rol no encontrado.")
        
        else:
            # Si no se pasa el parámetro uuid, devolvemos todos los roles agrupados
            roles = Rol.objects.all()
            result = []

            for rol in roles:
                # Obtenemos los permisos para cada rol utilizando el modelo RolxPermiso
                rolxpermisos = RolxPermiso.objects.filter(rol=rol)
                
                # Agrupamos los permisos por nombre de permiso
                permisos_nombre = [rolxpermiso.permiso.nombre for rolxpermiso in rolxpermisos]

                # Añadimos al resultado el rol con sus permisos
                result.append({"rol": rol.nombre, "permisos": permisos_nombre})

            return self.create_response(status.HTTP_200_OK, result)

class EstadoAPIView(BaseAPIView):
    """Vista para manejar productos con ID en el body"""
    model = Estado
    serializer_class = EstadoSerializer
    queryset = Estado.objects.all()