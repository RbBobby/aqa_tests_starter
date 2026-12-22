"""Модели ответов API на Pydantic 2."""

from pydantic import BaseModel, ConfigDict, Field


class UserType(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    usertype: str = Field(min_length=1)


class Category(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    usertype: UserType
    category: str = Field(min_length=1)


class Product(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    price: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    category: Category


class ProductsResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    responseCode: int
    products: list[Product]


class Brand(BaseModel):
    model_config = ConfigDict(strict=True)

    id: int
    brand: str


class BrandsResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    responseCode: int
    brands: list[Brand]
