"""Перенос базы ПР7 в модели Django без удаления исходных данных."""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fairsite.settings")

import django  # noqa: E402

django.setup()

from django.db import transaction  # noqa: E402

from db.database import get_connection  # noqa: E402
from products.models import Product, Seller  # noqa: E402
from sales_web.models import Sale  # noqa: E402


def main():
    source = get_connection()
    try:
        with transaction.atomic():
            for row in source.execute("SELECT * FROM sellers"):
                Seller.objects.get_or_create(
                    pk=row["id"], defaults={
                        "name": row["name"], "contact": row["contact"],
                    },
                )
            for row in source.execute("SELECT * FROM products"):
                Product.objects.get_or_create(
                    pk=row["id"], defaults={
                        "name": row["name"],
                        "seller_id": row["seller_id"],
                        "stand": row["stand"],
                        "total_quantity": row["total_quantity"],
                        "unit_price": row["unit_price"],
                    },
                )
            for row in source.execute("SELECT * FROM sales"):
                Sale.objects.get_or_create(
                    pk=row["id"], defaults={
                        "product_id": row["product_id"],
                        "quantity": row["quantity"],
                        "sale_date": row["sale_date"],
                        "revenue": row["revenue"],
                        "status": (Sale.Status.CANCELLED if row["is_cancelled"]
                                   else Sale.Status.ACTIVE),
                    },
                )
    finally:
        source.close()


if __name__ == "__main__":
    main()
