from django.urls import path

from . import views

app_name = "products"
urlpatterns = [
    path("", views.product_list, name="list"),
    path("available/", views.available, name="available"),
    path("<int:product_id>/", views.ProductDetailView.as_view(),
         name="detail"),
    path("<slug:slug>/", views.ProductDetailView.as_view(),
         name="detail_slug"),
]
