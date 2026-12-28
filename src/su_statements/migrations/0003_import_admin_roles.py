from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.migrations.state import StateApps

ROLES = {
    'Import support': ('monitor_imports',),
    'Import administrator': ('monitor_imports', 'view_import_audit'),
}
NAMES = {
    'monitor_imports': 'Can see the status of every import, without member data',
    'view_import_audit': 'Can see the audit history of every import',
}


def create_roles(apps: StateApps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    ContentType = apps.get_model('contenttypes', 'ContentType')
    Permission = apps.get_model('auth', 'Permission')
    Group = apps.get_model('auth', 'Group')
    # Django only creates these after all migrations have run.
    content_type, _ = ContentType.objects.get_or_create(
        app_label='statements', model='statementimport')
    permissions = {
        codename: Permission.objects.get_or_create(
            content_type=content_type, codename=codename, defaults={'name': name})[0]
        for codename, name in NAMES.items()
    }
    for role, codenames in ROLES.items():
        group, _ = Group.objects.get_or_create(name=role)
        group.permissions.add(*(permissions[codename] for codename in codenames))


def delete_roles(apps: StateApps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    apps.get_model('auth', 'Group').objects.filter(name__in=ROLES).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('statements', '0002_import_admin_permissions'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [migrations.RunPython(create_roles, delete_roles)]
