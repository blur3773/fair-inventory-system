from django.db import migrations


def backfill(apps, schema_editor):
    product_model = apps.get_model("products", "Product")
    known = {1: "flower-honey", 2: "ceramic-mug"}
    for product in product_model.objects.filter(slug__isnull=True):
        product.slug = known.get(product.pk, f"product-{product.pk}")
        product.save(update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("products", "0002_product_slug")]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
