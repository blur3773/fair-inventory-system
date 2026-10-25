from contextlib import closing

from django.http import Http404
from django.shortcuts import render

from db.database import get_connection


def product_list(request):
    with closing(get_connection()) as connection:
        products = connection.execute("""
            SELECT p.id, p.name, p.stand, p.total_quantity, p.unit_price,
                   s.name AS seller_name,
                   COALESCE(SUM(CASE WHEN sa.is_cancelled = 0
                                     THEN sa.quantity ELSE 0 END), 0) AS sold,
                   p.total_quantity - COALESCE(SUM(CASE
                       WHEN sa.is_cancelled = 0 THEN sa.quantity
                       ELSE 0 END), 0) AS remaining
            FROM products p JOIN sellers s ON s.id = p.seller_id
            LEFT JOIN sales sa ON sa.product_id = p.id
            GROUP BY p.id ORDER BY p.name
        """).fetchall()
    return render(request, "products/list.html", {"products": products})


def product_detail(request, product_id):
    with closing(get_connection()) as connection:
        product = connection.execute("""
            SELECT p.*, s.name AS seller_name, s.contact AS seller_contact,
                   COALESCE(SUM(CASE WHEN sa.is_cancelled = 0
                                     THEN sa.quantity ELSE 0 END), 0) AS sold,
                   p.total_quantity - COALESCE(SUM(CASE
                       WHEN sa.is_cancelled = 0 THEN sa.quantity
                       ELSE 0 END), 0) AS remaining
            FROM products p JOIN sellers s ON s.id = p.seller_id
            LEFT JOIN sales sa ON sa.product_id = p.id
            WHERE p.id = ? GROUP BY p.id
        """, (product_id,)).fetchone()
    if product is None:
        raise Http404("Товар не найден")
    return render(request, "products/detail.html", {"product": product})


def available(request):
    raw = request.GET.get("quantity", "1")
    try:
        quantity = max(1, int(raw))
    except ValueError:
        quantity = 1
    with closing(get_connection()) as connection:
        products = connection.execute("""
            SELECT p.id, p.name, p.stand, p.total_quantity,
                   COALESCE(SUM(CASE WHEN sa.is_cancelled = 0
                                     THEN sa.quantity ELSE 0 END), 0) AS sold
            FROM products p LEFT JOIN sales sa ON sa.product_id = p.id
            GROUP BY p.id
            HAVING p.total_quantity - sold >= ? ORDER BY p.name
        """, (quantity,)).fetchall()
    return render(request, "products/available.html", {
        "products": products, "quantity": quantity,
    })

# Create your views here.
