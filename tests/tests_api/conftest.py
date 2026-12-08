
import pytest
from uuid import uuid4

from services.api_client import ApiClient
from services.brands_service import BrandsService
from services.products_service import ProductsService
from services.users_service import UserService


@pytest.fixture(scope="session")
def api_client():
    client = ApiClient()
    yield client
    client.close()


@pytest.fixture(scope="session")
def products_service(api_client: ApiClient):
    return ProductsService(api_client)


@pytest.fixture(scope="session")
def users_service(api_client: ApiClient):
    return UserService(api_client)


@pytest.fixture
def brands_service(api_client: ApiClient):
    return BrandsService(api_client)


@pytest.fixture
def user_data():
    return {
        "name": "Test User",
        "email": f"aqa_{uuid4().hex}@example.com",
        "password": "TestPassword123!",
        "title": "Mr",
        "birth_date": "15",
        "birth_month": "6",
        "birth_year": "1995",
        "firstname": "Test",
        "lastname": "User",
        "company": "Training",
        "address1": "Test Street 1",
        "address2": "Office 2",
        "country": "Canada",
        "zipcode": "12345",
        "state": "Ontario",
        "city": "Toronto",
        "mobile_number": "1234567890"
    }
