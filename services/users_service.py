
import allure
from urllib3 import response

from services.api_client import ApiClient

ENDPOINT = "/verifyLogin"

class UserService:

    def __init__(self, api_client: ApiClient):
        self.api_client = api_client

    def verify_login(self, email: str, password: str):

        data = {"email": email, "password": password}

        response = self.api_client.post(ENDPOINT, data)

        assert response.status_code == 200

        assert response.text == "User exists"

        return response
    
    def get_user(self, email:str):
        params={"email": email}
        response = self.api_client.get(ENDPOINT, params=params)
        return response


"""
Request Method: POST
Request Parameters: email, password
Response Code: 200
Response Message: User exists!
"""