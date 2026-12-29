from pathlib import PurePath
from typing import Any

from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
from django.utils.translation import gettext as _
from rest_framework.exceptions import ValidationError


def read_upload(upload: 'UploadedFile[Any] | None') -> tuple[str, bytes]:
    """The file's name and content, if it may be imported."""
    if upload is None:
        raise ValidationError({'detail': _('Choose a PDF file.')})
    if (upload.size or 0) > settings.STATEMENT_MAX_UPLOAD_BYTES:
        raise ValidationError({'detail': _('The file is larger than %(size)s MB.') % {
            'size': settings.STATEMENT_MAX_UPLOAD_BYTES // (1024 * 1024)}})
    name = ''.join(c for c in PurePath(upload.name or '').name if c.isprintable())
    content: bytes = upload.read()
    # The browser's content type is only a claim, so look at the file itself.
    if not name.lower().endswith('.pdf') or not content.startswith(b'%PDF-'):
        raise ValidationError({'detail': _('Only PDF files can be imported.')})
    return name[-200:], content
