from django.db import migrations


def backfill(apps, schema_editor):
    sale_model = apps.get_model("sales_web", "Sale")
    sale_model.objects.filter(is_cancelled=True).update(status="cancelled")
    sale_model.objects.filter(is_cancelled=False).update(status="active")


class Migration(migrations.Migration):
    dependencies = [("sales_web", "0002_sale_status")]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
