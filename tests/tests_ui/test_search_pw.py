from playwright.sync_api import expect

from pages.products_pw import ProductPage


def test_search_blue_top(page, base_url):
    catalog = ProductPage(page, base_url)

    catalog.open()

    expect(catalog.title).to_have_text(
        "All Products",
        ignore_case=True
    )

    catalog.search("Blue Top")

    expect(catalog.title).to_have_text(
        "Searched Products",
        ignore_case=True
    )

    expect(catalog.names).to_have_text(["Blue Top"])
    expect(catalog.names).to_be_visible()