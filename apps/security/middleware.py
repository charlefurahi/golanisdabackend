"""Intrusion detection: rule and behaviour scoring per address (not machine learning)."""
import logging
import re
from urllib.parse import unquote_plus

from django.core.cache import cache
from django.http import JsonResponse

from .net import client_ip

log = logging.getLogger('security')
ATTACK = re.compile(
    r"(\.\./|/\.env|/\.git|wp-login|wp-admin|phpmyadmin|\.php\b|<script|union\s+(all\s+)?select|"
    r"'\s*or\s+'?1'?\s*=\s*'?1|sleep\(\d+\)|/etc/passwd)", re.I)
WINDOW, BLOCK, LIMIT = 600, 1800, 30


def record(ip, kind, detail=''):
    from .models import SecurityEvent
    log.warning('%s ip=%s %s', kind, ip, detail)
    try:
        SecurityEvent.objects.create(ip=ip, kind=kind, detail=detail[:300])
    except Exception:  # logging must never break the site
        log.exception('could not store security event')


def add_score(ip, points, kind, detail):
    key = f'ids:score:{ip}'
    score = cache.get(key, 0) + points
    cache.set(key, score, WINDOW)
    record(ip, kind, detail)
    if score >= LIMIT:
        cache.set(f'ids:block:{ip}', True, BLOCK)
        record(ip, 'blocked', f'score {score}')


class IntrusionDetectionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = client_ip(request)
        if cache.get(f'ids:block:{ip}'):
            return JsonResponse({'detail': 'Too many suspicious requests. Try again later.'}, status=429)
        target = unquote_plus(request.get_full_path())
        if ATTACK.search(target):
            add_score(ip, 15, 'attack-pattern', target)
            return JsonResponse({'detail': 'Request rejected.'}, status=403)
        response = self.get_response(request)
        path = request.path
        if request.method == 'POST' and response.status_code == 400 and ('/auth/login' in path or '/admin/login' in path):
            add_score(ip, 3, 'failed-login', path)
        elif request.method == 'POST' and response.status_code == 200 and '/admin/login' in path:
            add_score(ip, 3, 'failed-login', path)  # Django admin returns 200 on a wrong password
        elif response.status_code in (401, 403) and path.startswith('/api/') and request.method != 'GET':
            add_score(ip, 3, 'forbidden', path)
        return response
