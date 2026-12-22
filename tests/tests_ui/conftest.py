import os

import pytest
from selenium import webdriver


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1440,1000")

    browser = webdriver.Chrome(options=options)

    try:
        yield browser
    finally:
        browser.quit()


@pytest.fixture
def base_url():
    return os.getenv(
        "UI_BASE_URL", "https://automationexercise.com"
    ).rstrip("/")