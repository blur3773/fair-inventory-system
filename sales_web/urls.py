from django.urls import path

from . import views

app_name = "sales_web"
urlpatterns = [
    path("", views.sale_list, name="list"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:sale_id>/", views.sale_detail, name="detail"),
]
