from django.urls import path

from . import views

app_name = "sales_web"
urlpatterns = [
    path("", views.SaleListView.as_view(), name="list"),
    path("new/", views.SaleCreateView.as_view(), name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:sale_id>/edit/", views.SaleUpdateView.as_view(), name="edit"),
    path("<int:sale_id>/cancel/", views.sale_cancel, name="cancel"),
    path("<int:sale_id>/", views.SaleDetailView.as_view(), name="detail"),
]
