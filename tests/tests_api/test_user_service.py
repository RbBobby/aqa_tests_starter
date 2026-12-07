
import allure
import pytest

from services.users_service import UserService


@pytest.mark.api
@pytest.mark.regress
class TestCreateUser:

    @allure.title("Создание пользователя и проверка данных аккаунта")
    def test_create_and_get_user(
        self,
        users_service: UserService,
        user_data
    ):
        created = False

        try:
            with allure.step("Создать аккаунт"):
                create_response = users_service.create_account(user_data)
                create_body = create_response.json()

                created = create_body.get("responseCode") == 201

                assert create_response.status_code in (200, 201), (
                    f"Unexpected HTTP status: {create_response.status_code}"
                )
                assert created, f"User was not created: {create_body}"
                assert create_body["message"] == "User created!"

            with allure.step("Получить пользователя по email"):
                get_response = users_service.get_user(user_data["email"])

                assert get_response.status_code == 200

                get_body = get_response.json()
                assert get_body["responseCode"] == 200, get_body
                assert "user" in get_body, get_body

                user = get_body["user"]

            with allure.step("Проверить сохранённые данные"):
                assert user["email"] == user_data["email"]
                assert user["name"] == user_data["name"]
                assert user["first_name"] == user_data["firstname"]
                assert user["last_name"] == user_data["lastname"]
                assert user["city"] == user_data["city"]
                assert user["country"] == user_data["country"]

        finally:
            if created:
                delete_response = users_service.delete_account(
                    user_data["email"],
                    user_data["password"]
                )

                assert delete_response.status_code == 200
                assert delete_response.json()["responseCode"] == 200

    @allure.title("Успешный вход пользователя")
    def test_verify_login(
        self,
        users_service: UserService,
        user_data
    ):
        created = False

        try:
            with allure.step("Создать пользователя"):
                create_response = users_service.create_account(user_data)
                create_body = create_response.json()

                created = create_body.get("responseCode") == 201

                assert create_response.status_code in (200, 201)
                assert created, create_body

            with allure.step("Войти с правильными данными"):
                login_response = users_service.verify_login(
                    user_data["email"],
                    user_data["password"]
                )

                assert login_response.status_code == 200

                login_body = login_response.json()
                assert login_body["responseCode"] == 200
                assert login_body["message"] == "User exists!"

        finally:
            if created:
                delete_response = users_service.delete_account(
                    user_data["email"],
                    user_data["password"]
                )

                assert delete_response.status_code == 200
                assert delete_response.json()["responseCode"] == 200

    @allure.title("Вход с неправильным паролем")
    def test_verify_login_invalid_password(
        self,
        users_service: UserService,
        user_data
    ):
        created = False

        try:
            with allure.step("Создать пользователя"):
                create_response = users_service.create_account(user_data)
                create_body = create_response.json()

                created = create_body.get("responseCode") == 201

                assert create_response.status_code in (200, 201)
                assert created, create_body

            with allure.step("Попробовать войти с неправильным паролем"):
                login_response = users_service.verify_login(
                    user_data["email"],
                    "WrongPassword123!"
                )

                assert login_response.status_code == 200

                login_body = login_response.json()
                assert login_body["responseCode"] == 404
                assert login_body["message"] == "User not found!"

        finally:
            if created:
                delete_response = users_service.delete_account(
                    user_data["email"],
                    user_data["password"]
                )

                assert delete_response.status_code == 200
                assert delete_response.json()["responseCode"] == 200

    @allure.title("Вход без обязательного параметра email")
    def test_verify_login_without_email(
        self,
        users_service: UserService,
        user_data
    ):
        with allure.step("Отправить запрос без email"):
            login_response = users_service.verify_login_with_params(
                {
                    "password": user_data["password"]
                }
            )

            assert login_response.status_code == 200

            login_body = login_response.json()

        with allure.step("Проверить ошибку отсутствующего параметра"):
            assert login_body["responseCode"] == 400
            assert login_body["message"] == (
                "Bad request, email or password parameter is missing in POST request."
            )

    @allure.title("Обновление данных аккаунта пользователя")
    def test_update_user_account(
        self,
        users_service: UserService,
        user_data
    ):
        created = False

        updated_user_data = user_data.copy()
        updated_user_data["city"] = "Vancouver"

        try:
            with allure.step("Создать пользователя"):
                create_response = users_service.create_account(user_data)
                create_body = create_response.json()

                created = create_body.get("responseCode") == 201

                assert create_response.status_code in (200, 201)
                assert created, create_body

            with allure.step("Обновить город пользователя"):
                update_response = users_service.update_account(
                    updated_user_data
                )

                assert update_response.status_code == 200

                update_body = update_response.json()
                assert update_body["responseCode"] == 200
                assert update_body["message"] == "User updated!"

            with allure.step("Получить обновлённые данные пользователя"):
                get_response = users_service.get_user(user_data["email"])

                assert get_response.status_code == 200

                get_body = get_response.json()
                assert get_body["responseCode"] == 200, get_body

                user = get_body["user"]

            with allure.step("Проверить, что город обновился"):
                assert user["city"] == "Vancouver"

        finally:
            if created:
                delete_response = users_service.delete_account(
                    user_data["email"],
                    user_data["password"]
                )

                assert delete_response.status_code == 200
                assert delete_response.json()["responseCode"] == 200
