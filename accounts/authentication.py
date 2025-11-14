from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from accounts.models import AuthToken


class TokenAuthentication(BaseAuthentication):
    keyword = "Token"

    def authenticate(self, request):
        header = request.headers.get("Authorization")
        if not header:
            raise AuthenticationFailed("Authentication credentials were not provided.")
        parts = header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            raise AuthenticationFailed("Invalid authorization header")
        key = parts[1]
        token = (
            AuthToken.objects.select_related("user")
            .filter(key=key)
            .order_by("-created_at")
            .first()
        )
        if not token:
            raise AuthenticationFailed("Token not found")
        if not token.user.is_active or not token.is_active:
            raise AuthenticationFailed("Token inactive")
        request.auth = token
        return token.user, token

    def authenticate_header(self, request):
        return self.keyword

