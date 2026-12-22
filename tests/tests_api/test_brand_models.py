"""Проверки контракта модели на локальных данных, без HTTP-запросов."""

import pytest
from pydantic import ValidationError

from services.models import Brand, BrandsResponse


@pytest.mark.brands
class TestBrandModels:
    def test_nested_brands_are_models(self):
        result = BrandsResponse.model_validate({
            "responseCode": 200,
            "brands": [{"id": 1, "brand": "Polo"}],
        })
        assert isinstance(result.brands[0], Brand)
        assert result.brands[0].brand == "Polo"

    @pytest.mark.parametrize("payload, location, error_type", [
        ({"responseCode": 200}, ("brands",), "missing"),
        ({"responseCode": 200, "brands": {}}, ("brands",), "list_type"),
        ({"responseCode": 200, "brands": [{"id": "1", "brand": "Polo"}]},
         ("brands", 0, "id"), "int_type"),
        ({"responseCode": 200, "brands": [{"id": 1}]},
         ("brands", 0, "brand"), "missing"),
        ({"responseCode": 200, "brands": [{"id": 1, "brand": 123}]},
         ("brands", 0, "brand"), "string_type"),
        ({"responseCode": "200", "brands": []}, ("responseCode",), "int_type"),
    ])
    def test_invalid_contract_is_rejected(self, payload, location, error_type):
        with pytest.raises(ValidationError) as caught:
            BrandsResponse.model_validate(payload)
        errors = caught.value.errors()
        assert any(error["loc"] == location and error["type"] == error_type
                   for error in errors), errors
