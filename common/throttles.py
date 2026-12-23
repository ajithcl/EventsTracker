from rest_framework.throttling import AnonRateThrottle


class AuthRateThrottle(AnonRateThrottle):
    """Limits login / sign-up attempts per client IP."""
    scope = 'auth'
