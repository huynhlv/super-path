from typing import Any
from urllib.parse import parse_qs, urlsplit

from django.core.exceptions import ValidationError as InvalidValue
from django.db.models import QuerySet
from django.utils.translation import gettext as _
from drf_spectacular.utils import OpenApiParameter, extend_schema_serializer, inline_serializer
from rest_framework import serializers
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.pagination import Cursor, CursorPagination
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer


CURSOR_PARAMETER = OpenApiParameter('cursor', str, description='`next` or `previous` of another page.')


class SuCursorPagination(CursorPagination):
    """Pages through a queryset in its own order, which should end in a unique field.

    The client can read the value of the first field of that order in the cursor,
    so it must be a field the client may see, and never the primary key.
    """

    page_size = 10

    def get_ordering(self, request: Request, queryset: QuerySet[Any], view: Any) -> tuple[str, ...]:
        ordering = tuple(queryset.query.order_by or queryset.model._meta.ordering)
        if not ordering or ordering[0].lstrip('-') in ('pk', 'id'):
            raise ValueError('A paged queryset must be ordered by a public field first.')
        return ordering

    def encode_cursor(self, cursor: Cursor) -> str:
        """Only the cursor, not a link: the web app's server reaches the API at an
        address that browsers do not use."""
        link = super().encode_cursor(cursor)
        return parse_qs(urlsplit(link).query)[self.cursor_query_param][0]


def paged_response(
    request: Request, rows: QuerySet[Any], serializer: type[BaseSerializer[Any]],
) -> Response:
    """The page that `?cursor=` asks for, with the cursors of the pages around it."""
    paginator = SuCursorPagination()
    try:
        page = paginator.paginate_queryset(rows, request)
    except (NotFound, InvalidValue) as exc:
        # It cannot be decoded, or its position is not a date.
        raise ValidationError({'detail': _('Invalid cursor.')}) from exc
    return paginator.get_paginated_response(serializer(page, many=True).data)


def page_schema(serializer: type[BaseSerializer[Any]]) -> serializers.Serializer[Any]:
    """What `paged_response` returns, for the API schema."""
    page = inline_serializer(
        name=f"{serializer.__name__.removesuffix('Serializer')}Page",
        fields={
            'next': serializers.CharField(allow_null=True),
            'previous': serializers.CharField(allow_null=True),
            'results': serializer(many=True),
        },
    )
    # Otherwise an action called `list` is described as returning a list of pages.
    extend_schema_serializer(many=False)(type(page))
    return page
