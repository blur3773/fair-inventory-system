from django.urls import path

from . import views

app_name = "sales_web"
urlpatterns = [
    path("", views.sale_list, name="list"),
    path("new/", views.sale_create, name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:sale_id>/edit/", views.sale_update, name="edit"),
    path("<int:sale_id>/cancel/", views.sale_cancel, name="cancel"),
    path("<int:sale_id>/", views.sale_detail, name="detail"),
]
