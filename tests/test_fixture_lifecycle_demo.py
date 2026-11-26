import pytest


@pytest.fixture(scope="session")
def demo_data():
    print("Создаём данные")

    data = {"name": "Julia"}

    yield data

    print("Удаляем данные")


def test_first(demo_data):
    assert demo_data["name"] == "Julia"


def test_second(demo_data):
    assert demo_data["name"] == "Julia"