from rest_framework import serializers # type: ignore
from .models import (Usuarios, Rol, Permiso, RolxPermiso, Estado)

class UsuarioSerializer(serializers.ModelSerializer):
    passwd = serializers.CharField(write_only=True, required=False)
    class Meta:
        model = Usuarios
        #fields = ['uuid', 'correo', 'passwd', 'rol', 'estado']
        fields = '__all__'

    def validate(self, data):
        """
        - `POST`: `passwd` es obligatorio.
        - `PUT/PATCH`: `passwd` es opcional.
        """
        request_method = self.context['request'].method

        if request_method == 'POST' and 'passwd' not in data:
            raise serializers.ValidationError({"passwd": "Este campo es obligatorio al crear un usuario."})
        
        return data

class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = '__all__'

class PermisoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permiso
        fields = '__all__'

class RolxPermisoSerializer(serializers.ModelSerializer):
    class Meta:
        model = RolxPermiso
        fields = '__all__'

class EstadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estado
        fields = '__all__'


