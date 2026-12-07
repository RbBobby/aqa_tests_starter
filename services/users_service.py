
import allure

from services.api_client import ApiClient


CREATE_ACCOUNT_ENDPOINT = "/createAccount"
GET_USER_ENDPOINT = "/getUserDetailByEmail"
VERIFY_LOGIN_ENDPOINT = "/verifyLogin"
DELETE_ACCOUNT_ENDPOINT = "/deleteAccount"
UPDATE_ACCOUNT_ENDPOINT = "/updateAccount"


class UserService:

    def __init__(self, api_client: ApiClient):
        self.api_client = api_client

    @allure.step("Создать аккаунт пользователя")
    def create_account(self, user_data: dict):
        return self.api_client.post(
            CREATE_ACCOUNT_ENDPOINT,
            data=user_data
        )

    @allure.step("Получить пользователя по email")
    def get_user(self, email: str):
        return self.api_client.get(
            GET_USER_ENDPOINT,
            params={"email": email}
        )

    @allure.step("Проверить вход пользователя")
    def verify_login(self, email: str, password: str):
        return self.api_client.post(
            VERIFY_LOGIN_ENDPOINT,
            data={
                "email": email,
                "password": password
            }
        )

    @allure.step("Проверить вход с переданными параметрами")
    def verify_login_with_params(self, params: dict):
        return self.api_client.post(
            VERIFY_LOGIN_ENDPOINT,
            data=params
        )

    @allure.step("Обновить аккаунт пользователя")
    def update_account(self, user_data: dict):
        return self.api_client.put(
            UPDATE_ACCOUNT_ENDPOINT,
            data=user_data
        )

    @allure.step("Удалить тестовый аккаунт")
    def delete_account(self, email: str, password: str):
        return self.api_client.delete(
            DELETE_ACCOUNT_ENDPOINT,
            data={
                "email": email,
                "password": password
            }
        )
