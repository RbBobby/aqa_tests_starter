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