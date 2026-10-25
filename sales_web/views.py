from contextlib import closing

from django.http import Http404
from django.shortcuts import render

from db.database import get_connection


def sale_list(request):
    with closing(get_connection()) as connection:
        sales = connection.execute("""
            SELECT sa.*, p.name AS product_name, s.name AS seller_name
            FROM sales sa JOIN products p ON p.id = sa.product_id
            JOIN sellers s ON s.id = p.seller_id
            ORDER BY sa.sale_date DESC, sa.id DESC
        """).fetchall()
    return render(request, "sales_web/list.html", {"sales": sales})


def sale_detail(request, sale_id):
    with closing(get_connection()) as connection:
        sale = connection.execute("""
            SELECT sa.*, p.name AS product_name, s.name AS seller_name
            FROM sales sa JOIN products p ON p.id = sa.product_id
            JOIN sellers s ON s.id = p.seller_id WHERE sa.id = ?
        """, (sale_id,)).fetchone()
    if sale is None:
        raise Http404("Продажа не найдена")
    return render(request, "sales_web/detail.html", {"sale": sale})


def statistics(request):
    with closing(get_connection()) as connection:
        summary = connection.execute("""
            SELECT COUNT(*) AS sales_count,
                   COALESCE(SUM(quantity), 0) AS sold,
                   COALESCE(SUM(revenue), 0) AS revenue
            FROM sales WHERE is_cancelled = 0
        """).fetchone()
        by_seller = connection.execute("""
            SELECT s.name, COALESCE(SUM(CASE WHEN sa.is_cancelled = 0
                       THEN sa.revenue ELSE 0 END), 0) AS revenue
            FROM sellers s LEFT JOIN products p ON p.seller_id = s.id
            LEFT JOIN sales sa ON sa.product_id = p.id
            GROUP BY s.id ORDER BY revenue DESC
        """).fetchall()
    return render(request, "sales_web/statistics.html", {
        "summary": summary, "by_seller": by_seller,
    })

# Create your views here.
