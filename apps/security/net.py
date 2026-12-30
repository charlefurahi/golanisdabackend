from rest_framework.throttling import SimpleRateThrottle


def client_ip(request):
    meta = request.META
    forwarded = meta.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip()
    return (meta.get('HTTP_CF_CONNECTING_IP') or forwarded or meta.get('REMOTE_ADDR', ''))[:64]


class PublicPostThrottle(SimpleRateThrottle):
    """Limits POSTs to public forms and login, per visitor address."""
    scope = 'public'
    LIMITS = {
        'login': '10/min', 'register': '5/hour', 'password-reset': '5/hour',
        'contact': '8/hour', 'newsletter': '10/hour', 'donations': '20/hour',
        'events': '20/hour',
    }

    def __init__(self):
        pass  # the rate depends on the path

    def allow_request(self, request, view):
        if request.method != 'POST' or (request.user and request.user.is_authenticated):
            return True
        self.group = next((k for k in self.LIMITS if k in request.path), None)
        if not self.group:
            return True
        self.rate = self.LIMITS[self.group]
        self.num_requests, self.duration = self.parse_rate(self.rate)
        self.ip = client_ip(request)
        return super().allow_request(request, view)

    def get_cache_key(self, request, view):
        return f'throttle:{self.group}:{self.ip}'
