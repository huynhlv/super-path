import uuid

from django.contrib.postgres.functions import RandomUUID
from django.db import migrations, models
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.migrations.state import StateApps

MODELS = ('statementimport', 'statementimportevent')


def fill_uuids(apps: StateApps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """A default is worked out once per migration, so existing rows would share
    it. The database gives each row its own."""
    for name in MODELS:
        apps.get_model('statements', name).objects.update(uuid=RandomUUID())


class Migration(migrations.Migration):

    dependencies = [
        ('statements', '0004_event_created_at_index'),
    ]

    operations = [
        *(
            migrations.AddField(name, 'uuid', models.UUIDField(null=True, editable=False))
            for name in MODELS
        ),
        migrations.RunPython(fill_uuids, migrations.RunPython.noop),
        *(
            migrations.AlterField(
                name, 'uuid', models.UUIDField(default=uuid.uuid4, editable=False, unique=True))
            for name in MODELS
        ),
    ]
