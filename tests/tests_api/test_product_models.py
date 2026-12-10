
import pytest
from pydantic import ValidationError

from services.models import ProductsResponse


def valid_payload():
    return {
        "responseCode": 200,
        "products": [
            {
                "id": 1,
                "name": "Blue Top",
                "price": "Rs. 500",
                "brand": "Polo",
                "category": {
                    "usertype": {"usertype": "Women"},
                    "category": "Tops",
                },
            }
        ],
    }


def test_valid_products_response():
    result = ProductsResponse.model_validate(valid_payload())

    assert result.responseCode == 200
    assert result.products[0].id == 1
    assert result.products[0].category.usertype.usertype == "Women"
    assert result.products[0].category.category == "Tops"


def test_product_missing_required_field():
    payload = valid_payload()
    del payload["products"][0]["brand"]

    with pytest.raises(ValidationError) as error:
        ProductsResponse.model_validate(payload)

    assert error.value.errors()[0]["loc"] == ("products", 0, "brand")


def test_product_id_string_is_rejected():
    payload = valid_payload()
    payload["products"][0]["id"] = "1"

    with pytest.raises(ValidationError) as error:
        ProductsResponse.model_validate(payload)

    assert error.value.errors()[0]["loc"] == ("products", 0, "id")


@pytest.mark.parametrize("invalid_id", [0, -1])
def test_product_id_must_be_positive(invalid_id):
    payload = valid_payload()
    payload["products"][0]["id"] = invalid_id

    with pytest.raises(ValidationError) as error:
        ProductsResponse.model_validate(payload)

    assert error.value.errors()[0]["loc"] == ("products", 0, "id")


def test_products_must_be_list():
    payload = valid_payload()
    payload["products"] = {"id": 1}

    with pytest.raises(ValidationError) as error:
        ProductsResponse.model_validate(payload)

    assert error.value.errors()[0]["loc"] == ("products",)


def test_category_usertype_must_be_object():
    payload = valid_payload()
    payload["products"][0]["category"]["usertype"] = "Women"

    with pytest.raises(ValidationError) as error:
        ProductsResponse.model_validate(payload)

    assert error.value.errors()[0]["loc"] == (
        "products", 0, "category", "usertype"
    )


def test_extra_field_is_rejected():
    payload = valid_payload()
    payload["products"][0]["unexpected"] = "value"

    with pytest.raises(ValidationError) as error:
        ProductsResponse.model_validate(payload)

    assert error.value.errors()[0]["loc"] == (
        "products", 0, "unexpected"
    )
