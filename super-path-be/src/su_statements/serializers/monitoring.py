from typing import Any

from django.utils.translation import gettext as _
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from su_statements.entities.monitoring import ExtractionSummary
from su_statements.models import StatementImport, StatementImportEvent

from .imports import FailureSerializer, ImportEventSerializer, ImportSummarySerializer


class FailureCountSerializer(FailureSerializer):
    count = serializers.IntegerField()


class OverviewSerializer(serializers.Serializer[Any]):
    counts = serializers.DictField(child=serializers.IntegerField(), help_text='By status.')
    failures = FailureCountSerializer(many=True)
    waiting_since = serializers.DateTimeField(allow_null=True)
    worker_delayed = serializers.BooleanField()


class OpenIssuesSerializer(serializers.Serializer[Any]):
    errors = serializers.IntegerField()  # type: ignore[assignment]
    warnings = serializers.IntegerField()


class AdminImportSerializer(ImportSummarySerializer):
    """Leaves out the file name, because members often put their name in it."""

    member_reference = serializers.UUIDField(source='account.uuid')

    class Meta(ImportSummarySerializer.Meta):
        fields: tuple[str, ...] = (
            'uuid', 'member_reference', 'status', 'failure', 'attempts',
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

    import_id = serializers.UUIDField(source='statement_import.uuid')

    class Meta(AuditEventSerializer.Meta):
        fields: tuple[str, ...] = ('import_id', *AuditEventSerializer.Meta.fields)
        read_only_fields = fields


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

    def get_extraction(self, item: StatementImport) -> ExtractionSummary | None:
        summary: ExtractionSummary | None = self.context['extraction']
        return summary

    @extend_schema_field(OpenIssuesSerializer)
    def get_open_issues(self, item: StatementImport) -> Any:
        return self.context['open_issues']

    @extend_schema_field(AuditEventSerializer(many=True, allow_null=True))
    def get_events(self, item: StatementImport) -> Any:
        events = self.context['events']
        return None if events is None else AuditEventSerializer(events, many=True).data
