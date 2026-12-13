from products.models import Product
from products.views import with_stock


def test_product_relations_slug_and_stock(product, sale):
    assert str(product) == "Товар"
    assert product.seller.products.get() == product
    assert product.slug
    assert product.get_absolute_url().startswith("/products/")
    assert with_stock(Product.objects.all()).get().remaining == 7
    sale.cancel()
    assert with_stock(Product.objects.all()).get().remaining == 10
