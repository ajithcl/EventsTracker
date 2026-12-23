"""Helpers shared by the apps: JSON login guard and safe image upload."""
import os
import uuid
from functools import wraps

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import JsonResponse

MAX_IMAGE_BYTES = 5 * 1024 * 1024

# extension -> allowed leading bytes (checked against the real file content)
_IMAGE_SIGNATURES = {
    '.jpg': (b'\xff\xd8\xff',),
    '.jpeg': (b'\xff\xd8\xff',),
    '.png': (b'\x89PNG\r\n\x1a\n',),
    '.gif': (b'GIF87a', b'GIF89a'),
    '.webp': (b'RIFF',),
}


def api_login_required(view):
    """Like @login_required, but answers JSON 401 instead of redirecting."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'result': 'error', 'comments': 'Please login.'}, status=401)
        return view(request, *args, **kwargs)
    return wrapper


def save_uploaded_image(file_object, subdir, prefix):
    """Validate and store an uploaded image under MEDIA_ROOT/<subdir>/.

    Returns the stored file name. Raises ValidationError if the file is not an
    allowed image type or is too large.
    """
    extension = os.path.splitext(file_object.name)[1].lower()
    signatures = _IMAGE_SIGNATURES.get(extension)
    if signatures is None:
        raise ValidationError('Only JPG, PNG, GIF or WEBP images are allowed.')
    if file_object.size > MAX_IMAGE_BYTES:
        raise ValidationError('Image must be 5 MB or smaller.')
    head = file_object.read(12)
    file_object.seek(0)
    if not head.startswith(signatures) or (extension == '.webp' and head[8:12] != b'WEBP'):
        raise ValidationError('File content does not match an image type.')

    stored_name = f'{prefix}{uuid.uuid4().hex}{extension}'
    target_dir = os.path.join(settings.MEDIA_ROOT, subdir)
    os.makedirs(target_dir, exist_ok=True)
    with open(os.path.join(target_dir, stored_name), 'wb') as destination:
        for chunk in file_object.chunks():
            destination.write(chunk)
    return stored_name
