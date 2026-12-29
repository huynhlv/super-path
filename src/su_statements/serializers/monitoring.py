from typing import Any

from django.utils.translation import gettext as _
from rest_framework import serializers

from su_statements.models import StatementImport, StatementImportEvent
from sucore.hashids import encode_id

from .imports import ImportEventSerializer, ImportSummarySerializer


class AdminImportSerializer(ImportSummarySerializer):
    """Leaves out the file name, because members often put their name in it."""

    member_reference = serializers.UUIDField(source='account.uuid')

    class Meta(ImportSummarySerializer.Meta):
        fields: tuple[str, ...] = (
            'public_id', 'member_reference', 'status', 'failure', 'attempts',
            'created_at', 'updated_at',
        )
        read_only_fields = fields


class AuditEventSerializer(ImportEventSerializer):
    note = serializers.SerializerMethodField()

    class Meta(ImportEventSerializer.Meta):
        fields: tuple[str, ...] = (*ImportEventSerializer.Meta.fields, 'note')
        read_only_fields = fields

    def get_note(self, event: StatementImportEvent) -> str:
        details = event.details
        if 'attempt' in details:
            return _('Attempt %(number)s') % {'number': details['attempt']}
        if 'code' in details:
            return str(StatementImport.FailureCode(details['code']).label)
        if 'changed_fields' in details:
            return _('Values changed: %(count)s') % {'count': len(details['changed_fields'])}
        if details.get('acknowledged_warnings'):
            return _('Warnings accepted: %(count)s') % {
                'count': len(details['acknowledged_warnings'])}
        return ''


class AuditTrailSerializer(AuditEventSerializer):
    """An event in the list for all imports, so it names its import."""

    import_id = serializers.SerializerMethodField()

    class Meta(AuditEventSerializer.Meta):
        fields: tuple[str, ...] = ('import_id', *AuditEventSerializer.Meta.fields)
        read_only_fields = fields

    def get_import_id(self, event: StatementImportEvent) -> str:
        return encode_id(event.statement_import_id)


class AdminImportDetailSerializer(AdminImportSerializer):
    file_stored = serializers.SerializerMethodField()
    extraction = serializers.SerializerMethodField()
    open_issues = serializers.SerializerMethodField()
    events = serializers.SerializerMethodField()

    class Meta(AdminImportSerializer.Meta):
        fields: tuple[str, ...] = (
            *AdminImportSerializer.Meta.fields, 'size_bytes', 'processing_started_at',
            'file_stored', 'extraction', 'open_issues', 'events',
        )
        read_only_fields = fields

    def get_file_stored(self, item: StatementImport) -> bool:
        return bool(item.file)

    def get_extraction(self, item: StatementImport) -> Any:
        return self.context['extraction']

    def get_open_issues(self, item: StatementImport) -> Any:
        return self.context['open_issues']

    def get_events(self, item: StatementImport) -> Any:
        events = self.context['events']
        return None if events is None else AuditEventSerializer(events, many=True).data
