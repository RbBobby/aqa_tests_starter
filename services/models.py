"""Модели ответов API на Pydantic 2."""

from pydantic import BaseModel, ConfigDict


class Brand(BaseModel):
    model_config = ConfigDict(strict=True)

    id: int
    brand: str


class BrandsResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    responseCode: int
    brands: list[Brand]
