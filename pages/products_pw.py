from playwright.sync_api import Locator, Page


class ProductPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.url = f"{base_url}/products"

        self.field: Locator = page.locator("#search_product")
        self.submit: Locator = page.locator("#submit_search")
        self.title = page.locator(".features_items h2.title")
        self.names = page.locator(".features_items .productinfo p")

    def open(self):
        self.page.goto(self.url, wait_until="domcontentloaded")

    def search(self, query: str):
        self.field.fill(query)
        self.submit.click()