"""Store uploaded files on Cloudinary; the database keeps only the file's path."""
import mimetypes
import os
import posixpath
import uuid
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from rest_framework.exceptions import ValidationError

import cloudinary
import cloudinary.uploader
import cloudinary.utils
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

# Credentials are read automatically from the CLOUDINARY_URL environment variable.
cloudinary.config(secure=True)

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.avif', '.heic'}
# Cloudinary handles audio under its "video" type.
VIDEO_EXTENSIONS = {'.mp3', '.wav', '.m4a', '.aac', '.ogg', '.mp4', '.mov', '.webm'}


def _describe(name):
    """Return (resource_type, public_id, format) for a stored file name."""
    stem, ext = os.path.splitext(name)
    if ext.lower() in IMAGE_EXTENSIONS:
        return 'image', stem, ext[1:].lower()
    if ext.lower() in VIDEO_EXTENSIONS:
        return 'video', stem, ext[1:].lower()
    return 'raw', name, None  # PDFs etc. keep the extension in their id


@deconstructible
class CloudinaryStorage(Storage):
    def _save(self, name, content):
        folder = posixpath.dirname(name.replace('\\', '/'))
        ext = os.path.splitext(name)[1].lower()
        new_name = posixpath.join(folder, uuid.uuid4().hex + ext)
        resource_type, public_id, _ = _describe(new_name)

        content.seek(0)
        large = content.size > 20 * 1024 * 1024
        upload = cloudinary.uploader.upload_large if large else cloudinary.uploader.upload
        upload(content, public_id=public_id, resource_type=resource_type, overwrite=False)
        return new_name

    def url(self, name):
        resource_type, public_id, file_format = _describe(name)
        url, _ = cloudinary.utils.cloudinary_url(
            public_id, resource_type=resource_type, format=file_format, secure=True
        )
        return url

    def exists(self, name):
        return False  # every upload gets a unique name

    def delete(self, name):
        resource_type, public_id, _ = _describe(name)
        cloudinary.uploader.destroy(public_id, resource_type=resource_type, invalidate=True)

    def _open(self, name, mode='rb'):
        with urlopen(self.url(name)) as response:
            return ContentFile(response.read(), name=name)


ALLOWED_UPLOADS = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.mp3', '.m4a', '.wav', '.ogg', '.pdf'}
MAX_UPLOAD = 25 * 1024 * 1024


@deconstructible
class SupabaseStorage(Storage):
    """Store uploads in a public Supabase Storage bucket (REST API)."""

    def __init__(self):
        self.base = os.environ.get('SUPABASE_URL', '').rstrip('/')
        self.key = os.environ.get('SUPABASE_SECRET_KEY', '')
        self.bucket = os.environ.get('SUPABASE_BUCKET', 'media')

    def _request(self, method, path, data=None, content_type=None):
        headers = {
            'apikey': self.key,
            'Authorization': f'Bearer {self.key}',
            'User-Agent': 'golanisda-backend',  # secret keys reject browser agents
        }
        if content_type:
            headers['Content-Type'] = content_type
        url = f'{self.base}/storage/v1/object/{self.bucket}/{quote(path)}'
        try:
            with urlopen(Request(url, data=data, headers=headers, method=method), timeout=60) as res:
                return res.read()
        except HTTPError as error:
            detail = error.read().decode(errors='replace')
            raise OSError(f'Supabase Storage {method} failed ({error.code}): {detail}') from error

    def _save(self, name, content):
        if os.path.splitext(name)[1].lower() not in ALLOWED_UPLOADS:
            raise ValidationError({'file': 'Only images, MP3/M4A/WAV audio and PDF files are allowed.'})
        if content.size > MAX_UPLOAD:
            raise ValidationError({'file': 'The file is larger than 25 MB.'})
        folder = posixpath.dirname(name.replace('\\', '/'))
        ext = os.path.splitext(name)[1].lower()
        new_name = posixpath.join(folder, uuid.uuid4().hex + ext)
        content.seek(0)
        mime = mimetypes.guess_type(new_name)[0] or 'application/octet-stream'
        self._request('POST', new_name, content.read(), mime)
        return new_name

    def url(self, name):
        return f'{self.base}/storage/v1/object/public/{self.bucket}/{quote(name)}'

    def exists(self, name):
        return False  # every upload gets a unique name

    def delete(self, name):
        self._request('DELETE', name)

    def _open(self, name, mode='rb'):
        with urlopen(self.url(name), timeout=60) as response:
            return ContentFile(response.read(), name=name)
