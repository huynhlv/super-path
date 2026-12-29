from rest_framework import serializers

from su_accounts.models import Transaction


class TransactionSerializer(serializers.ModelSerializer[Transaction]):
    class Meta:
        model = Transaction
        fields = ('uuid', 'date', 'category', 'description', 'amount_cents')
        read_only_fields = fields
