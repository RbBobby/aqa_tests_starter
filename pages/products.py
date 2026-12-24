
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class ProductPage:
    TITLE = (By.CSS_SELECTOR, ".features_items h2.title")
    FIELD = (By.ID, "search_product")
    SUBMIT = (By.ID, "submit_search")
    NAMES = (By.CSS_SELECTOR, ".productinfo p")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.url = f"{base_url.rstrip('/')}/products"
        self.wait = WebDriverWait(driver, 10)

    def open(self):
        self.driver.get(self.url)

        self.wait.until(
            EC.visibility_of_element_located(self.TITLE)
        )

    def search(self, query: str):
        search_field = self.wait.until(
            EC.element_to_be_clickable(self.FIELD)
        )
        search_field.clear()
        search_field.send_keys(query)

        search_button = self.wait.until(
            EC.element_to_be_clickable(self.SUBMIT)
        )
        search_button.click()

        self.wait.until(
            EC.text_to_be_present_in_element(
                self.TITLE, "SEARCHED PRODUCTS"
            )
        )

    def title_text(self):
        heading = self.wait.until(
            EC.visibility_of_element_located(self.TITLE)
        )
        return heading.text

    def product_names(self):
        elements = self.wait.until(
            EC.visibility_of_all_elements_located(self.NAMES)
        )
        return [element.text for element in elements]
