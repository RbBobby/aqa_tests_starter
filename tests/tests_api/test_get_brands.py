import allure
import pytest
# from services.brands_service import BrandsService
# from services.api_client import ApiClient



@allure.epic("API магазина")
@allure.feature("Товары")
@allure.story("Получение списка товаров")
@pytest.mark.brands
@pytest.mark.smoke
@pytest.mark.api
@pytest.mark.regress

class TestGetBrands:
    @allure.title("Список содержит больше 10 брендов")
    def test_brands_is_more_than_10(self, brands_service):
        # api_client = ApiClient()
        # brands_service = BrandsService(api_client)
        response = brands_service.get_brands()
        data = response.json()
        assert len (data["brands"]) >10, f"Ожидали больше 10 брендов, получили {len(data['brands'])}"
