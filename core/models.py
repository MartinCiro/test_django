import uuid
from django.db import models # type: ignore
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager # type: ignore

class Rol(models.Model):
    uuid = models.UUIDField(default = uuid.uuid4, primary_key = True, editable = False, unique = True) 
    nombre = models.CharField(max_length = 50, unique = True)
    descripcion = models.CharField(max_length =300, null = True, blank = True)

    class Meta:
        db_table = 'rol'

    def __str__(self):
        return self.nombre

class Permiso(models.Model):
    uuid = models.UUIDField(default = uuid.uuid4, primary_key = True, editable = False, unique = True)
    nombre = models.CharField(max_length = 50, unique = True)
    descripcion = models.CharField(max_length =300, null = True, blank = True)

    class Meta:
        db_table = 'permiso'

    def __str__(self):
        return self.nombre

class RolxPermiso(models.Model):
    rol = models.ForeignKey(Rol, on_delete = models.CASCADE)
    permiso = models.ForeignKey(Permiso, on_delete = models.CASCADE)

    class Meta:
        db_table = 'rol_x_permiso'

    def __str__(self):
        return f"{self.rol} - {self.permiso}"
    
class Estado(models.Model):
    uuid = models.UUIDField(default = uuid.uuid4, primary_key = True, editable = False, unique = True)
    nombre = models.CharField(max_length = 50, unique = True)
    descripcion = models.CharField(max_length =300, null = True, blank = True)

    class Meta:
        db_table = 'estado'

    def __str__(self):
        return self.nombre

class UsuariosManager(BaseUserManager):
    def create_user(self, correo, passwd, rol = None, estado = None):
        if not correo:
            raise ValueError('El correo debe ser proporcionado')
        correo = self.normalize_email(correo)
        user = self.model(correo, passwd, rol, estado)
        user.set_password(passwd)
        user.save(using=self._db)
        return user

    def create_superuser(self, correo, passwd, username = None, rol = None, estado = None):
        user = self.create_user(correo, passwd, username, rol, estado)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user
    
class Usuarios(models.Model):
    uuid = models.UUIDField(default = uuid.uuid4, primary_key = True, editable = False, unique = True)  
    correo = models.CharField(max_length = 50, unique = True)
    passwd = models.CharField(max_length = 255)
    rol = models.ForeignKey(Rol, on_delete = models.CASCADE)
    estado = models.ForeignKey(Estado, on_delete = models.CASCADE)

    # Campos necesarios para autenticación
    is_active = models.BooleanField(default = True)
    is_staff = models.BooleanField(default = False)
    is_superuser = models.BooleanField(default = False)

    USERNAME_FIELD = 'correo'  # Campo para la autenticación (login)
    REQUIRED_FIELDS = ['passwd', 'rol', 'estado']  # Campos necesarios al crear un superusuario
    objects = UsuariosManager()

    # Métodos necesarios para la integración con el sistema de autenticación de Django
    def get_full_name(self):
        return self.correo

    def get_short_name(self):
        return self.correo

    @property
    def is_authenticated(self):
        # Este es ahora un atributo en lugar de un método
        return True

    @property
    def is_anonymous(self):
        # Este es ahora un atributo en lugar de un método
        return False

    class Meta:
        db_table = 'usuarios'