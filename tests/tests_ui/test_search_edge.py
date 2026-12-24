
from pages.products import ProductPage


def test_search_blue_top_edge(driver_edge, base_url):
    page = ProductPage(driver_edge, base_url)

    page.open()
    page.search("Blue Top")

    assert page.title_text() == "SEARCHED PRODUCTS"
    assert "Blue Top" in page.product_names()
