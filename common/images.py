"""Image validation and thumbnail generation shared by the API."""
import io
import os
import uuid

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_IMAGE_BYTES = 5 * 1024 * 1024
THUMB_SIZE = (480, 480)

_SIGNATURES = {
    '.jpg': (b'\xff\xd8\xff',),
    '.jpeg': (b'\xff\xd8\xff',),
    '.png': (b'\x89PNG\r\n\x1a\n',),
    '.gif': (b'GIF87a', b'GIF89a'),
    '.webp': (b'RIFF',),
}


def validate_image(file_object):
    """Raise ValidationError unless the upload is a real, small-enough image."""
    extension = os.path.splitext(file_object.name)[1].lower()
    signatures = _SIGNATURES.get(extension)
    if signatures is None:
        raise ValidationError('Only JPG, PNG, GIF or WEBP images are allowed.')
    if file_object.size > MAX_IMAGE_BYTES:
        raise ValidationError('Image must be 5 MB or smaller.')
    head = file_object.read(12)
    file_object.seek(0)
    if not head.startswith(signatures) or (extension == '.webp' and head[8:12] != b'WEBP'):
        raise ValidationError('File content does not match an image type.')
    try:
        Image.open(file_object).verify()
    except (UnidentifiedImageError, OSError, SyntaxError):
        raise ValidationError('The file is not a valid image.')
    finally:
        file_object.seek(0)
    return extension


def random_name(extension):
    return f'{uuid.uuid4().hex}{extension}'


def make_thumbnail(source):
    """Return a ContentFile with a JPEG thumbnail of the given image file."""
    source.seek(0)
    with Image.open(source) as img:
        img = ImageOps.exif_transpose(img)
        img.thumbnail(THUMB_SIZE)
        if img.mode not in ('RGB', 'L'):
            img = img.convert('RGB')
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=82, optimize=True)
    source.seek(0)
    return ContentFile(buffer.getvalue(), name=random_name('.jpg'))
