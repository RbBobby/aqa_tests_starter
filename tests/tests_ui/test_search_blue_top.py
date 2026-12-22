from pages.products import ProductPage


def test_search_blue_top(driver, base_url):
    page = ProductPage(driver, base_url)

    page.open()
    page.search("Blue Top")

    assert page.title_text() == "SEARCHED PRODUCTS"
    assert "Blue Top" in page.product_names()