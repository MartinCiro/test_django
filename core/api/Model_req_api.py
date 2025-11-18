import uuid
from django.http import Http404 # type: ignore
from core.api import TokenRefreshMixin
from rest_framework import viewsets, status # type: ignore
from rest_framework.response import Response # type: ignore
from rest_framework.exceptions import NotFound # type: ignore
from django.utils.translation import gettext as _ # type: ignore
from rest_framework.views import exception_handler, APIView # type: ignore
from django.utils.translation import gettext_lazy as _ # type: ignore
from rest_framework.permissions import IsAuthenticated, AllowAny # type: ignore
from core.utils.translate_errors import ErrorTranslator
from rest_framework_simplejwt.tokens import RefreshToken # type: ignore
from core.models import Usuarios, RolxPermiso, Estado, Rol
from django.contrib.auth.hashers import check_password, make_password # type: ignore

class BaseAPIView(viewsets.ModelViewSet):
    """
    Clase base para manejar respuestas personalizadas en las API.
    Recibe el ID del objeto en el cuerpo de la petición (body).
    Incluye autenticación JWT y validación de permisos.
    """
    error_translator = ErrorTranslator()
    # permission_classes = [IsAuthenticated]
    model = None
    permisos = ["Lee", "Escribe", "Actualiza", "Elimina"]

    # Si se desea permitir el acceso sin autenticación, descomentar la siguiente línea
    # permission_classes = [AllowAny]

    # =============================
    # 🚀 MÉTODOS DE AUTENTICACIÓN
    # =============================

    def finalize_response(self, request, response, *args, **kwargs):
        """
        Modifica la respuesta para incluir nuevos tokens si fueron renovados.
        """
        response = super().finalize_response(request, response, *args, **kwargs)

        # Si renovamos los tokens, los inyectamos en la respuesta
        if hasattr(self, 'new_tokens') and self.new_tokens:
            if isinstance(response.data, dict):
                response.data['new_tokens'] = self.new_tokens
        
        return response

    def get_tokens_for_user(self, user, permisos):
        """
        Genera tokens JWT para un usuario autenticado.
        """
        refresh = RefreshToken.for_user(user)
        refresh.payload['permisos'] = permisos
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

    def login_user(self, request):
        """
        Autentica un usuario y devuelve su token JWT.
        """
        correo = request.data.get("correo")
        passwd = request.data.get("passwd")

        if not correo or not passwd:
            return self.create_response(status.HTTP_400_BAD_REQUEST, None, "Correo y contraseña son requeridos.")

        # Usamos filter().first() para evitar lanzar una excepción si no se encuentra el usuario
        user = Usuarios.objects.filter(correo=correo).first()
        # Si no se encuentra el usuario, devolver un mensaje de error con un código HTTP 404
        if not user:
            return self.create_response(status.HTTP_404_NOT_FOUND, None, "No se encontró un usuario con ese correo.")

        
        # Verificamos la contraseña
        if not check_password(passwd, user.passwd):
            return self.create_response(status.HTTP_400_BAD_REQUEST, None, "Credenciales inválidas.")

        rol = user.rol
        rolxpermisos = RolxPermiso.objects.filter(rol=rol)
        permisos_nombre = [rolxpermiso.permiso.nombre for rolxpermiso in rolxpermisos]
                
        # Si las credenciales son correctas, generamos el token
        tokens = self.get_tokens_for_user(user, permisos_nombre)

        return self.create_response(
            status.HTTP_200_OK,
            {"correo": user.correo, "tokens": tokens}
        )
    
    # =============================
    # 🚀 MÉTODO DE VALIDACIÓN DE PERMISOS
    # =============================

    def check_permission(self, request, permiso_cod):
        """
        Verifica si un usuario tiene un permiso específico.
        """
        # Primero aseguramos que el token esté válido (o se renueve)
        access_token = TokenRefreshMixin.refresh_tokens_if_needed(request)
        
        permisos = access_token.get('permisos', [])

        if permiso_cod not in permisos:
            return self.create_response(status.HTTP_403_FORBIDDEN, None, "No tienes permisos para esta acción.")
        
        return self.create_response(status.HTTP_200_OK, None, "Permiso concedido.")
    
    def has_permission(self, request, permiso_cod):
        """
        Valida si el usuario tiene el permiso adecuado, basándose en su rol.
        PERMITE acceso público cuando no se requiere autenticación.
        """
        user = request.user
        
        # ✅ PERMITIR acceso si la vista tiene AllowAny
        if self.permission_classes == [AllowAny]:
            return self.create_response(status.HTTP_200_OK, None, "Permiso concedido (AllowAny).")
        
        # ✅ PERMITIR acceso si es una acción pública (como registro)
        if hasattr(self, 'action') and self.action in ['create'] and self.model.__name__ == "Usuarios":
            return self.create_response(status.HTTP_200_OK, None, "Permiso concedido (registro público).")
        
        # Verificamos si el usuario está autenticado
        if not user.is_authenticated:
            return self.create_response(status.HTTP_401_UNAUTHORIZED, None, "Credenciales de autenticación no proporcionadas.")

        # Verificamos el rol del usuario
        rol = user.rol  # Asumiendo que el modelo Usuario tiene una relación con Rol
        
        if not rol:
            return self.create_response(status.HTTP_403_FORBIDDEN, None, "El usuario no tiene un rol asignado.")
        
        # Ahora buscamos los permisos asociados al rol del usuario
        rolxpermisos = RolxPermiso.objects.filter(rol=rol)
        permisos_nombre = [rolxpermiso.permiso.nombre for rolxpermiso in rolxpermisos]
        
        # Verificamos si el permiso está asociado al rol del usuario
        if permiso_cod not in permisos_nombre:
            return self.create_response(status.HTTP_403_FORBIDDEN, None, "No tienes permisos para esta acción.")
        
        # Si todo está bien, concedemos el permiso
        return self.create_response(status.HTTP_200_OK, None, "Permiso concedido.")

    # =============================
    # 🚀 MÉTODOS FUNCIONALIDADES
    # =============================

    def handle_exception(self, exc):
        """
        Intercepta errores genéricos de DRF como NotFound para traducirlos.
        """
        if isinstance(exc, NotFound):
            return self.create_response(
                status.HTTP_404_NOT_FOUND,
                None,
                message=_("No se encontró ningún elemento con los datos proporcionados.")
            )
        
        # Fallback al manejador original
        response = exception_handler(exc, self.get_exception_handler_context())
        if response is not None:
            # Traducción de errores genéricos
            response.data = self.error_translator.translate(response.data)
            response = self.create_response(response.status_code, response.data.get("detail")) if response.data.get("detail") else self.create_response(response.status_code, response.data)
        else: 
            print(exc)
            # Si no se puede traducir, devolvemos el error original
            response = self.create_response(
                status.HTTP_500_INTERNAL_SERVER_ERROR,
                None,
                message=_("Error interno del servidor.")
            )
        # Retornamos la respuesta traducida o el error original
        return response

    # =============================
    # 🚀 MÉTODOS BASE DE CRUD
    # =============================

    def create_response(self, status_cod, data=None, message="No hay datos disponibles"):
        """
        Genera una respuesta JSON con manejo de errores y renovación de tokens si aplica.
        """
        if status_cod in [400, 422] and isinstance(data, dict):
            data = self.error_translator.translate(data)

        response_body = {
            "ok": True if status_cod in [200, 201] else False,
            "status_code": status_cod,
            "result": data if data else message,
        }

        # Si se renovaron tokens, los agregamos
        if getattr(self, 'new_tokens', None):
            response_body["new_tokens"] = self.new_tokens

        return Response(response_body, status=status_cod)


    def get_object_from_url(self, uuid):
        """
        Obtiene el objeto basándose en el UUID pasado en la URL.
        """
        try:
            instance = self.model.objects.get(uuid=uuid)
            return instance, None
        except self.model.DoesNotExist:
            return None, self.create_response(status.HTTP_404_NOT_FOUND, None, "El elemento no fue encontrado.")

    def create(self, request, *args, **kwargs):
        """
        Crea un objeto con una respuesta personalizada.
        Si no se especifica el estado, se asigna el estado 'activo'.
        PERMITE creación sin autenticación cuando es registro de usuarios.
        """
        print("Desde create")
        # ✅ SOLO verificar permisos si NO es para el modelo Usuarios (registro)
        if self.model != Usuarios:
            permission_check = self.has_permission(request, self.permisos[1])
            if permission_check.status_code != 200: 
                return permission_check
        
        # Obtenemos los datos de la solicitud
        data = request.data.copy()

        # Verificamos si el modelo tiene el campo 'estado' y si no se proporcionó en los datos
        if 'estado' not in data and hasattr(self.model, 'estado'):
            # Buscamos el estado "activo"
            estado_activo = Estado.objects.filter(nombre="activo").first()
            
            if estado_activo:
                # Si se encuentra el estado "activo", asignamos su ID
                data['estado'] = estado_activo.uuid
            else:
                # Si no se encuentra el estado "activo", manejamos el error
                return self.create_response(status.HTTP_400_BAD_REQUEST, None, "No se encontró el estado 'activo'.")

        if 'rol' not in data and hasattr(self.model, 'rol'):
            # Buscamos el rol "usuario"
            rol_usuario = Rol.objects.filter(nombre="usuario").first()
            
            if rol_usuario:
                # Si se encuentra el rol "usuario", asignamos su ID
                data['rol'] = rol_usuario.uuid
            else:
                # Si no se encuentra el rol "usuario", manejamos el error
                return self.create_response(status.HTTP_400_BAD_REQUEST, None, "No se encontró el rol 'usuario'.")

        # Si 'passwd' está en los datos, encriptamos la contraseña
        if 'passwd' in data:
            data['passwd'] = make_password(data['passwd'])

        # Creamos el serializer con los datos (ya modificados si es necesario)
        serializer = self.get_serializer(data=data)

        # Verificamos si los datos son válidos
        if serializer.is_valid():
            # Si el serializer es válido, realizamos la creación del objeto
            self.perform_create(serializer)
            return self.create_response(status.HTTP_201_CREATED, None, "Creado correctamente")

        # Si el serializer no es válido, devolvemos los errores
        return self.create_response(status.HTTP_400_BAD_REQUEST, serializer.errors, "Error al crear")
    
    def custom_update(self, request, *args, **kwargs):
        permission_check = self.__checkout_permissions(request, self.permisos[2])
        if permission_check:
            return permission_check
        
        instance, error_response = self.get_object_from_url(kwargs.get('pk'))

        if error_response:
            return error_response

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            self.perform_update(serializer)
            return self.create_response(status.HTTP_200_OK, None, "Actualizado correctamente")
        return self.create_response(status.HTTP_400_BAD_REQUEST, serializer.errors, "Error al actualizar")
    
    def __checkout_permissions(self, request, permiso_cod):
        permission_check = self.has_permission(request, permiso_cod)
        if permission_check.status_code != 200:
            return permission_check

    def delete(self, request, *args, **kwargs):
        """
        Personaliza la respuesta al eliminar un objeto por UUID.
        """
        permission_check = self.__checkout_permissions(request, self.permisos[3])
        if permission_check:
            return permission_check

        uuid_param = kwargs.get('pk')

        if not uuid_param:
            return self.create_response(status.HTTP_400_BAD_REQUEST, None, "El UUID es requerido.")

        try:
            try:
                instance, error_response = self.get_object_from_url(uuid_param)
            except (Http404, NotFound):
                return self.create_response(status.HTTP_404_NOT_FOUND, None, "El elemento no fue encontrado.")

            if error_response:
                return error_response

            self.perform_destroy(instance)
            return self.create_response(status.HTTP_200_OK, None, "Eliminado correctamente")

        except ValueError:
            return self.create_response(status.HTTP_400_BAD_REQUEST, None, "El UUID proporcionado no es válido.")

    def list(self, request, *args, **kwargs):
        """
        Sobrescribe el método GET.
        Si se especifica un `uuid`, retorna un único objeto.
        Si no se especifica `uuid`, retorna la lista completa.
        """
        permission_check = self.__checkout_permissions(request, self.permisos[0])
        if permission_check:
            return permission_check

        uuid_param = kwargs.get('pk')

        if uuid_param:
            # Intentamos convertir el UUID a un objeto UUID válido
            try:
                instance_uuid = uuid.UUID(uuid_param)

                # Aquí convertimos el valor a UUID
                instance = self.get_object_from_url(instance_uuid)

                if not instance:
                    return self.create_response(status.HTTP_404_NOT_FOUND, None, "El elemento no fue encontrado.")
                
                # Si encontramos el objeto, lo serializamos y retornamos
                return self.create_response(status.HTTP_200_OK, self.get_serializer(instance).data)
            except ValueError:
                return self.create_response(status.HTTP_400_BAD_REQUEST, None, "UUID inválido.")
        else:
            # Si no se especifica un UUID, retornamos la lista completa de objetos
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)
            return self.create_response(status.HTTP_200_OK, serializer.data)

    def retrieve(self, request, *args, **kwargs):
        """
        Sobrescribe el método GET /<endpoint>/<uuid> para usar create_response().
        """
        permission_check = self.__checkout_permissions(request, self.permisos[0])
        if permission_check:
            return permission_check
        
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return self.create_response(status.HTTP_200_OK, serializer.data)

    def validate_exists(self, data, field_key, model, lookup_field, table_name):
            """
            Valida si un registro existe y actualiza `data` con su ID.

            :param data: Diccionario con los datos de entrada.
            :param field_key: Clave en `data` que contiene el valor a buscar.
            :param model: Modelo Django donde se hará la búsqueda.
            :param lookup_field: Nombre del campo donde se buscará el valor.
            :param table_name: Nombre de la tabla para el mensaje de error.
            :return: None si encuentra el registro, o una respuesta de error si no.
            """
            if field_key in data and f"id_{field_key}" not in data:
                instance = model.objects.filter(**{lookup_field: data[field_key]}).first()
                if not instance:
                    return self.create_response(400, None, f"El {table_name} con {lookup_field}={data[field_key]} no existe.")
                data[f"id_{field_key}"] = instance.id