from rest_framework.authentication import SessionAuthentication


def enforce_csrf(request):
    """DRF only checks CSRF for logged-in users; call this on login/sign-up too."""
    SessionAuthentication().enforce_csrf(request)
