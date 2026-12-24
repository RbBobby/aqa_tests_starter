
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
def driver_edge():
    options = webdriver.EdgeOptions()
    options.add_argument("--window-size=1440,1000")

    browser = webdriver.Edge(options=options)

    try:
        yield browser
    finally:
        browser.quit()


@pytest.fixture(scope="session")
def base_url():
    default_url = "https://automationexercise.com"
    url = os.getenv("UI_BASE_URL", default_url)

    return url.rstrip("/")
