from django.utils.translation import gettext_lazy as _ # type: ignore
from rest_framework.exceptions import AuthenticationFailed # type: ignore
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken # type: ignore
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken # type: ignore

class TokenRefreshMixin:
    """
    Mixin para manejar la renovación automática de tokens de acceso usando refresh tokens.
    """

    @staticmethod
    def refresh_tokens_if_needed(self, request):
        """
        Intenta renovar el access token si ha expirado, usando el refresh token enviado en el body.
        Retorna el nuevo AccessToken válido.
        """
        token = self._get_access_token_from_request(request)

        if not token:
            raise AuthenticationFailed(_('No se proporcionó token de autenticación.'))

        try:
            # Si el token de acceso es válido, simplemente lo devolvemos
            return AccessToken(token)
        except TokenError:
            # Si falla, intentamos renovar usando refresh
            return self._refresh_access_token(request)

    @staticmethod
    def _get_access_token_from_request(self, request):
        """
        Extrae el access token del header Authorization.
        """
        auth_header = request.headers.get('Authorization', '')
        return auth_header.replace('Bearer ', '')

    @staticmethod
    def _refresh_access_token(self, request):
        """
        Usa el refresh token del body para generar nuevos tokens de acceso y refresco.
        """
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            raise AuthenticationFailed(_('Sesión expirada. Por favor, vuelve a iniciar sesión.'))

        try:
            refresh = RefreshToken(refresh_token)
            user_id = refresh['user_id']

            new_access_token = str(refresh.access_token)
            new_refresh_token = str(refresh)

            # Guardamos para poder devolverlo luego en la respuesta
            self.new_tokens = {
                'access': new_access_token,
                'refresh': new_refresh_token,
            }

            # Actualizar el header Authorization en la request
            request.headers['Authorization'] = f'Bearer {new_access_token}'

            return AccessToken(new_access_token)
        except (TokenError, InvalidToken):
            raise AuthenticationFailed(_('Refresh token inválido o expirado. Por favor, vuelve a iniciar sesión.'))
