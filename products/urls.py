from django.urls import path

from . import views

app_name = "products"
urlpatterns = [
    path("", views.product_list, name="list"),
    path("available/", views.available, name="available"),
    path("<int:product_id>/", views.product_detail, name="detail"),
    path("<slug:slug>/", views.product_detail_by_slug, name="detail_slug"),
]
