import allure

from services.api_client import ApiClient
from services.models import BrandsResponse


class BrandsService:
    def __init__(self, api_client: ApiClient):
        self.api_client = api_client

    @allure.step("Получить список брендов")
    def get_brands(self) -> BrandsResponse:
        response = self.api_client.get("/brandsList")
        assert response.status_code == 200, (
            f"Ожидали HTTP 200, получили {response.status_code}"
        )
        return BrandsResponse.model_validate(response.json())
