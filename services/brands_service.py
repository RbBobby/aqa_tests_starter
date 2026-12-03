# API URL: https://automationexercise.com/api/brandsList
# Request Method: GET
# Response Code: 200
# Response JSON: All brands list


# API URL: https://automationexercise.com/api/brandsList
# Request Method: PUT
# Response Code: 405
# Response Message: This request method is not supported.

import allure

from services.api_client import ApiClient


class BrandsService:
    def __init__(self, api_client: ApiClient):
        self.api_client = api_client

    def get_brands (self):
        response = self.api_client.get("/brandsList")
        assert response.status_code == 200, f"Ожидали HTTP 200, получили {response.status_code}"
        return response