"""Store uploaded files on Cloudinary; the database keeps only the file's path."""
import os
import posixpath
import uuid
from urllib.request import urlopen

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
