import allure
import pytest

from services.users_service import UserService
# @allure.epic("API магазина")
# @allure.feature("Товары")
# @allure.story("Получение списка товаров")
# @pytest.mark.products
@pytest.mark.smoke
@pytest.mark.api
@pytest.mark.regress
class TestGetUser:

    @allure.title("Список товаров содержит поле products со списком")
    def test_get_user_after_verify(self, users_service: UserService):
        email = "emailqwfnwk@asfsd.afdsaf"
        response = users_service.get_user(email)
        assert response.status_code == 200