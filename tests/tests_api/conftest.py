import pytest

from services.api_client import ApiClient

from services.products_service import ProductsService
from services.users_service import UserService

@pytest.fixture(scope="session")
def products_service(api_client: ApiClient):
    return ProductsService(api_client)

@pytest.fixture(scope="session")
def users_service(api_client: ApiClient):
    return UserService(api_client)

@pytest.fixture(scope="session")
def api_client():
    client = ApiClient()
    yield client
    client.close()
