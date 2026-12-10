import allure
import pytest


@allure.epic("API магазина")
@allure.feature("Товары")
@allure.story("Получение списка товаров")
@pytest.mark.products
@pytest.mark.smoke
@pytest.mark.api
@pytest.mark.regress
class TestGetProducts:

    @allure.title("Список товаров содержит поле products со списком")
    def test_products_is_list(self, products_service):
        with allure.step("Получить список товаров"):
            result = products_service.get_products()

        with allure.step("Проверить код операции и тип products"):
            assert result.responseCode == 200
            assert isinstance(result.products, list)

    @allure.title("Список содержит больше 33 товаров")
    def test_count_of_products(self, products_service):
        with allure.step("Получить список товаров"):
            result = products_service.get_products()

        with allure.step("Проверить количество товаров"):
            assert len(result.products) > 33

    @allure.title("ID всех товаров уникальны")
    def test_products_ids_are_unique(self, products_service):
        with allure.step("Получить список товаров"):
            result = products_service.get_products()

        with allure.step("Проверить уникальность ID"):
            products_ids = [product.id for product in result.products]

            assert len(products_ids) == len(set(products_ids)), (
                "В списке товаров есть повторяющиеся ID"
            )

    @allure.title("Названия товаров не состоят из пробелов")
    def test_product_names_are_not_blank(self, products_service):
        with allure.step("Получить список товаров"):
            result = products_service.get_products()

        with allure.step("Проверить названия товаров"):
            for product in result.products:
                assert product.name.strip(), (
                    f"Название товара с id={product.id} пустое "
                    "или состоит из пробелов"
                )