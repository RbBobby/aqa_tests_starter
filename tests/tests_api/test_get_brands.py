import allure
import pytest


@allure.epic("API магазина")
@allure.feature("Бренды")
@allure.story("Получение списка брендов")
@pytest.mark.brands
@pytest.mark.smoke
@pytest.mark.api
@pytest.mark.regress
class TestGetBrands:
    @allure.title("Список содержит больше 10 брендов")
    def test_brands_is_more_than_10(self, brands_service):
        result = brands_service.get_brands()
        assert result.responseCode == 200
        assert len(result.brands) > 10, (
            f"Ожидали больше 10 брендов, получили {len(result.brands)}"
        )
