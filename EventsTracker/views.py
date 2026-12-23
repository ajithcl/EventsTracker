"""Serves the built React app (frontend/dist) for every non-API URL."""
from django.conf import settings
from django.http import FileResponse, HttpResponse


def spa(request, *args, **kwargs):
    index = settings.FRONTEND_DIST / 'index.html'
    if not index.exists():
        return HttpResponse(
            'Frontend not built yet. Run: cd frontend && npm install && npm run build '
            '(or use scripts/dev.sh for the live-reload dev server).',
            status=503, content_type='text/plain')
    response = FileResponse(open(index, 'rb'), content_type='text/html')
    response['Cache-Control'] = 'no-cache'
    return response
