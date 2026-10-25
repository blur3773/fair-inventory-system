"""Повторяемый перенос данных ПР3 из JSON в SQLite."""

import json

from db.database import ROOT, get_connection


def read_records(name):
    with (ROOT / "data" / name).open(encoding="utf-8") as source:
        return json.load(source)


def main():
    connection = get_connection()
    try:
        with connection:
            connection.executescript(
                (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
            )
            connection.executemany(
                "INSERT OR REPLACE INTO sellers VALUES (?, ?, ?)",
                [(row["id"], row["name"], row["contact"])
                 for row in read_records("sellers.json")],
            )
            connection.executemany(
                "INSERT OR REPLACE INTO products VALUES (?, ?, ?, ?, ?, ?)",
                [(row["id"], row["name"], row["seller_id"], row["stand"],
                  row["total_quantity"], row["unit_price"])
                 for row in read_records("products.json")],
            )
            connection.executemany(
                "INSERT OR REPLACE INTO sales VALUES (?, ?, ?, ?, ?, ?)",
                [(row["id"], row["product_id"], row["quantity"],
                  row["sale_date"], row["revenue"], int(row["is_cancelled"]))
                 for row in read_records("sales.json")],
            )
    finally:
        connection.close()


if __name__ == "__main__":
    main()
