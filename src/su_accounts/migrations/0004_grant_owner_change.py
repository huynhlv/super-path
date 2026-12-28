from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.migrations.state import StateApps


def grant_owner_change(apps: StateApps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Let existing members import statements into their own account."""
    MemberAccount = apps.get_model('accounts', 'MemberAccount')
    accounts = MemberAccount.objects.all()
    if not accounts.exists():
        return
    content_type, _ = apps.get_model('contenttypes', 'ContentType').objects.get_or_create(
        app_label='accounts', model='memberaccount',
    )
    permission, _ = apps.get_model('auth', 'Permission').objects.get_or_create(
        content_type=content_type,
        codename='change_memberaccount',
        defaults={'name': 'Can change member account'},
    )
    UserObjectPermission = apps.get_model('guardian', 'UserObjectPermission')
    for account in accounts.iterator():
        UserObjectPermission.objects.get_or_create(
            user_id=account.user_id,
            permission=permission,
            object_pk=str(account.pk),
            defaults={'content_type': content_type},
        )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0003_statement_transaction_statement'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
        ('guardian', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(grant_owner_change, migrations.RunPython.noop),
    ]
