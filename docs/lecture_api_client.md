# Лекция: от первых API-тестов к ApiClient и расширяемому проекту

Продолжение занятия по проекту `aqa_tests_starter`.

Мы уже умеем отправлять GET-запросы и проверять ответы через pytest. Теперь будем развивать этот же проект: вынесем общий HTTP-код в `ApiClient`, подключим сервисы, научимся готовить зависимости через фикстуры и добавим позитивные и негативные сценарии Automation Exercise.

Материал рассчитан на два занятия по 90–120 минут. На первом проходим шаги 0–6, на втором — 7–11. После каждого шага запускаем указанные тесты и обсуждаем результат. Код ниже добавляем последовательно; если предлагается полное содержимое файла, заменяем его целиком.

Цель — понимать, зачем появляется каждый новый слой, и уметь самостоятельно добавить следующий endpoint.

## 0. От чего отталкиваемся

В текущем проекте:

- `test_get_products.py` отправляет запросы через `requests.get` прямо из тестов;
- `services/brands_service.py` уже содержит `BrandsService`, но импортирует `BASE_URL` из тестового файла, а затем определяет его повторно;
- `services/products_service.py` пуст;
- в каждом тесте брендов создаётся свой экземпляр сервиса;
- зависимости записаны в `requairements.txt` — с опечаткой;
- тесты привязаны к количеству товаров и брендов;
- есть предыдущая лекция `lecture.md`. Это занятие продолжает её.

**Вопрос группе:** если нам понадобятся timeout, общие заголовки и другой адрес стенда, сколько мест придётся менять?

Сейчас сетевой код разбросан между тестами и сервисами. Сначала уменьшим число таких мест, затем будем расширять покрытие.

Работаем в учебной ветке `early_tests`, как в предыдущем занятии. Перед переключением проверяем `git status`: незавершённые изменения сохраняем осознанно, чужие правки не затираем. Эта лекция не требует мержа или отправки изменений в удалённый репозиторий.

### Подготовка окружения

Из корня репозитория:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requairements.txt
python -m pytest -q
```

Если окружение уже есть, достаточно активировать его. На старте ожидаем четыре существующих теста. Записываем результат до рефакторинга: иначе не поймём, сломали ли мы поведение своими изменениями.

Убираем опечатку в имени файла зависимостей:

```bash
mv requairements.txt requirements.txt
```

Содержимое `requirements.txt` на этом занятии:

```text
pytest
requests
```

В `README.md` исправляем команду установки на `python -m pip install -r requirements.txt`. Фиксацию версий обсудим отдельно: сейчас не добавляем новые библиотеки.

## 1. Читаем контракт и смотрим реальный ответ

Источник сценариев — [официальное описание Automation Exercise API](https://automationexercise.com/api_list). Перед написанием теста открываем соответствующий сценарий: смотрим метод, путь, параметры и ожидаемый результат.

На занятии будем использовать список продуктов, список брендов, поиск и проверку входа. Создание, обновление и удаление аккаунта оставим для следующей практики с управлением тестовыми данными.

### HTTP-статус и код в теле — разные поля

При проверке сервиса 5 ноября 2026 года запрос `POST /productsList` вернул HTTP 200, а в JSON — `responseCode: 405`. Аналогично ошибки поиска и проверки входа передавались через `responseCode` при HTTP 200.

Это наблюдение о текущем сервисе. Документация называет поле «Response Code», поэтому сначала исследуем ответ, а затем решаем, какое именно поле проверять.

```python
import requests

response = requests.post(
    "https://automationexercise.com/api/productsList",
    timeout=10,
)

print(response.status_code)
print(response.json())
```

На проверенном стенде результат:

```text
200
{'responseCode': 405, 'message': 'This request method is not supported.'}
```

Значит, проверка ошибки этого API выглядит так:

```python
assert response.status_code == 200
assert response.json()["responseCode"] == 405
```

Не переносим эту особенность автоматически на другие API. Если реальный ответ изменится, сверяемся с актуальным контрактом и исследуем изменение, а не подгоняем ожидание под любой полученный статус.

В предыдущем занятии формулировка «проверить 405» могла восприниматься как HTTP-статус. Теперь уточняем её: для проверенных сценариев этого стенда 405 находится в теле.

### Что считаем контрактом, а что — нашим ожиданием

Документация описывает сценарии, но не содержит подробной JSON Schema. Названия полей и типы в примерах ниже взяты из фактических ответов. Это проверки наблюдаемой структуры, которую стоит согласовать как контракт в рабочем проекте.

Сейчас каталог содержит 34 продукта, но количество — изменяемые данные. Проверка `len(products) > 33` сломается при обычном удалении товара. Для общего smoke-сценария проверим непустой список. Точное количество проверяем только при контролируемом наборе данных или явном требовании.

**Мини-задание:** объяснить, почему успешный HTTP-статус ещё не означает успешную операцию в этом сервисе.

## 2. Создаём минимальный ApiClient

Первое изменение решает одну задачу: собирает общий код отправки HTTP-запросов в одном месте.

Создаём каталог `clients` с пустым `__init__.py` и файл `clients/api_client.py`.

Начальная версия `clients/api_client.py`:

```python
import requests


class ApiClient:
    def __init__(self, base_url, timeout=10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)
        return requests.request(method, url, **kwargs)
```

Разбираем по строкам:

- `base_url` передаётся снаружи: клиент не выбирает стенд сам;
- `rstrip` и `lstrip` убирают лишние слеши на границе адреса и пути;
- `request` принимает HTTP-метод, относительный путь и параметры запроса;
- `**kwargs` позволяет передавать `params`, `data`, `json`, `headers` и другие аргументы Requests;
- `setdefault` задаёт общий timeout, сохраняя возможность переопределить его для отдельного вызова;
- возвращаем `requests.Response`, чтобы тест имел доступ и к HTTP-статусу, и к телу.

`timeout=10` ограничивает ожидание соединения и чтения ответа в терминах Requests. Это не гарантия, что весь запрос завершится ровно за десять секунд.

Пока не добавляем наследование, логирование и собственные классы ошибок. У каждой дополнительной возможности должна появиться конкретная задача.

**Проверка понимания:** что произойдёт с timeout, если вызвать `client.request("GET", "/productsList", timeout=3)`?

## 3. Подключаем сервисы к клиенту

Сервис знает, какой endpoint относится к его предметной области. Клиент знает, как отправить запрос. Тест знает, какой результат считать правильным.

```text
Тест → ProductsService → ApiClient → Automation Exercise
```

Сервис получает готовый клиент через конструктор. Для передачи зависимости в Python достаточно обычного аргумента — отдельный фреймворк не нужен.

Полное содержимое `services/products_service.py` на этом шаге:

```python
class ProductsService:
    def __init__(self, api_client):
        self.api_client = api_client

    def get_products(self):
        return self.api_client.request("GET", "/productsList")
```

Полностью заменяем `services/brands_service.py`:

```python
class BrandsService:
    def __init__(self, api_client):
        self.api_client = api_client

    def get_brands(self):
        return self.api_client.request("GET", "/brandsList")
```

Импорт `from test_get_products import BASE_URL` удаляем. В сервисах больше нет `requests` и собственного адреса стенда.

Направление зависимостей теперь однозначное: тесты используют сервисы, а сервисы используют клиент. Импортировать тесты из рабочего кода не нужно.

До миграции тестов старые вызовы `BrandsService()` перестанут работать: конструктору нужен клиент. Завершаем следующий шаг и только затем запускаем весь набор.

## 4. Добавляем конфигурацию и фикстуры

Создаём `config.py`:

```python
import os


BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://automationexercise.com/api",
)
REQUEST_TIMEOUT = 10
```

Создаём корневой `conftest.py`:

```python
import pytest

from clients.api_client import ApiClient
from config import BASE_URL, REQUEST_TIMEOUT
from services.brands_service import BrandsService
from services.products_service import ProductsService


@pytest.fixture
def api_client():
    return ApiClient(BASE_URL, timeout=REQUEST_TIMEOUT)


@pytest.fixture
def products_service(api_client):
    return ProductsService(api_client)


@pytest.fixture
def brands_service(api_client):
    return BrandsService(api_client)
```

Фикстура — функция подготовки зависимости. Pytest видит аргумент `products_service` в тесте, находит одноимённую фикстуру и передаёт результат её вызова.

Файл `conftest.py` pytest обнаруживает сам. Импортировать из него фикстуры в тесты не нужно.

По умолчанию фикстуры имеют область действия `function`: для каждого теста создаются новые объекты. Начинаем с этого варианта, чтобы состояния разных тестов не смешивались.

### Переводим существующие тесты

Полностью заменяем `test_get_products.py`:

```python
import pytest


@pytest.mark.api
@pytest.mark.products
class TestGetProducts:
    @pytest.mark.smoke
    def test_get_products_success(self, products_service):
        response = products_service.get_products()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 200, body
        assert isinstance(body["products"], list), body
        assert body["products"], "Каталог продуктов пуст"

    def test_products_have_required_fields(self, products_service):
        response = products_service.get_products()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 200, body
        products = body["products"]
        assert isinstance(products, list), body
        assert products, "Нет продуктов для проверки структуры"

        for product in products:
            assert isinstance(product, dict), product
            assert {"id", "name", "price", "brand", "category"} <= product.keys()
            assert type(product["id"]) is int, product
            assert isinstance(product["name"], str) and product["name"].strip(), product
            assert isinstance(product["price"], str), product
            assert isinstance(product["brand"], str) and product["brand"].strip(), product
            assert isinstance(product["category"], dict), product
```

Условие `required_keys <= product.keys()` проверяет наличие обязательных полей и допускает дополнительные. Здесь добавление нового поля не должно ломать тест.

`type(id) is int` намеренно исключает `bool`: в Python `isinstance(True, int)` возвращает `True`. Поле цены пока проверяем как строку: в ответе приходит значение вида `Rs. 500`, а не число.

Полностью заменяем `test_get_brands.py`:

```python
import pytest


@pytest.mark.api
@pytest.mark.brands
class TestGetBrands:
    @pytest.mark.smoke
    def test_get_brands_success(self, brands_service):
        response = brands_service.get_brands()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 200, body
        assert isinstance(body["brands"], list), body
        assert body["brands"], "Список брендов пуст"

    def test_brands_have_required_fields(self, brands_service):
        response = brands_service.get_brands()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 200, body
        brands = body["brands"]
        assert isinstance(brands, list), body
        assert brands, "Нет брендов для проверки структуры"

        for brand in brands:
            assert isinstance(brand, dict), brand
            assert {"id", "brand"} <= brand.keys()
            assert type(brand["id"]) is int, brand
            assert isinstance(brand["brand"], str) and brand["brand"].strip(), brand
```

Не проверяем уникальность названий брендов: в текущем ответе названия повторяются. Название бренда и идентификатор записи — разные вещи.

### Регистрируем маркировки

Создаём `pytest.ini`:

```ini
[pytest]
addopts = --strict-markers
testpaths = .
markers =
    api: проверки API
    smoke: основные проверки доступности и работоспособности
    products: продукты и поиск
    brands: бренды
    auth: проверка входа
    negative: ошибочные запросы и неподдерживаемые методы
```

С `--strict-markers` опечатка в имени маркировки станет ошибкой. Меткой `smoke` отмечаем основные успешные сценарии; подробные проверки структуры остаются в общем наборе API-тестов.

Контрольная точка:

```bash
python -m pytest -q test_get_products.py test_get_brands.py
python -m pytest -q -m smoke
```

Ожидаем четыре теста в первом запуске и два во втором. Тесты больше не импортируют `requests`, URL или классы сервисов.

## 5. Развиваем клиент: Session и освобождение ресурсов

Теперь общая точка HTTP-запросов уже работает. Улучшим её: используем `requests.Session`, чтобы переиспользовать соединения внутри одного теста и иметь место для общих настроек запросов.

**Полностью заменяем** `clients/api_client.py` итоговой версией:

```python
import requests


class ApiClient:
    def __init__(self, base_url, timeout=10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)
        return self.session.request(method, url, **kwargs)

    def close(self):
        self.session.close()
```

В `conftest.py` заменяем **только фикстуру `api_client`**:

```python
@pytest.fixture
def api_client():
    client = ApiClient(BASE_URL, timeout=REQUEST_TIMEOUT)
    try:
        yield client
    finally:
        client.close()
```

Остальные импорты и фикстуры сохраняем.

До `yield` pytest подготавливает объект, после завершения теста выполняется освобождение ресурсов. `finally` закрывает сессию и при падении проверки.

Сохраняем область `function`: Session хранит cookies и изменяемые настройки, поэтому общая сессия на весь набор может связать независимые тесты. Для одного запроса выигрыш от переиспользования соединений невелик, зато в многошаговом сценарии он становится полезным.

### Почему не вызываем raise_for_status автоматически

Универсальный клиент возвращает ответ и не решает за тест, является ли HTTP-ошибка ожидаемой. При тестировании негативных сценариев нам может понадобиться изучить ответ с HTTP 400 или 500.

В этом сервисе есть дополнительная причина: HTTP 200 с `responseCode: 405` не вызовет ошибку `raise_for_status()` и не проверит бизнес-результат.

Транспортные ошибки Requests не прячем: если произошёл timeout или ошибка соединения, тест должен завершиться с исходной диагностикой. Не превращаем исключение в `None` или пустой словарь.

Контрольная точка: повторяем четыре теста предыдущего шага. После замены транспорта их смысл и ожидания должны сохраниться.

## 6. Добавляем негативные сценарии методов

Теперь используем тот же клиент для POST и PUT. Новая HTTP-операция не требует менять `ApiClient`: метод уже передаётся аргументом.

Внутрь `ProductsService` добавляем:

```python
    def post_products(self):
        return self.api_client.request("POST", "/productsList")
```

Внутрь `BrandsService` добавляем:

```python
    def put_brands(self):
        return self.api_client.request("PUT", "/brandsList")
```

Эти методы нужны именно для проверки неподдерживаемых операций. Не называем их `create_product` или `update_brand`: API не обещает такие действия.

В класс `TestGetProducts` добавляем:

```python
    @pytest.mark.negative
    def test_post_products_is_not_supported(self, products_service):
        response = products_service.post_products()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 405, body
        assert body["message"] == "This request method is not supported.", body
```

В класс `TestGetBrands` добавляем:

```python
    @pytest.mark.negative
    def test_put_brands_is_not_supported(self, brands_service):
        response = brands_service.put_brands()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 405, body
        assert body["message"] == "This request method is not supported.", body
```

Контрольная точка:

```bash
python -m pytest -q -m negative
```

На этом этапе ожидаем два негативных теста. Всего в проекте — шесть тестов.

**Вопрос группе:** почему тест с ожидаемой ошибкой 405 считается успешно пройденным?

## 7. Добавляем поиск: передаём данные в POST

[Сценарий поиска в документации](https://automationexercise.com/api_list) использует `POST /searchProduct` и параметр `search_product`.

Внутрь `ProductsService` добавляем:

```python
    def search_products(self, payload):
        return self.api_client.request(
            "POST",
            "/searchProduct",
            data=payload,
        )
```

Здесь используем `data`: передаём поля формы. `json=payload` отправил бы JSON-тело — это другой формат. Мы проверили работу формы на стенде; похожий Python-словарь ещё не означает одинаковый HTTP-запрос.

Почему принимаем весь `payload`, а не обязательную строку поиска? Для негативного теста нам нужно отправить запрос без поля. Сервис должен позволять сформировать такой запрос и не останавливать его локальной валидацией.

Создаём `test_search_products.py`:

```python
import pytest


@pytest.mark.api
@pytest.mark.products
class TestSearchProducts:
    @pytest.mark.parametrize("search_term", ["top", "tshirt", "jean"])
    def test_search_returns_products(self, products_service, search_term):
        response = products_service.search_products(
            {"search_product": search_term}
        )

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 200, body
        assert isinstance(body["products"], list), body
        assert body["products"], f"По запросу {search_term!r} ничего не найдено"

        for product in body["products"]:
            assert isinstance(product, dict), product
            assert {"id", "name", "category"} <= product.keys(), product

    @pytest.mark.negative
    def test_search_without_required_parameter(self, products_service):
        response = products_service.search_products({})

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 400, body
        assert body["message"] == (
            "Bad request, search_product parameter is missing in POST request."
        ), body
```

Параметризация создаёт три самостоятельных случая из одной функции. В отчёте видно, какое значение привело к падению, остальные случаи запускаются независимо.

Успешный поиск содержит непустой список для трёх примеров документации. Это проверенная предпосылка текущего каталога, а не гарантия для всех будущих наборов товаров.

### Не придумываем алгоритм поиска

Проверка `search_term in product["name"].lower()` выглядит естественно, но без уточнения требований она может оказаться неверной: сервис может учитывать категорию и другие поля.

Пока проверяем документированный успешный сценарий и наличие результатов. Это ещё не полная проверка релевантности. Чтобы её добавить, нужно уточнить поля поиска и правила совпадения, подготовить известные данные и проверить конкретные ожидаемые идентификаторы.

### Исследовательский сценарий: ничего не найдено

На проверенном стенде неизвестная строка дала `responseCode: 200` и пустой список. В описании API этот случай явно не закреплён. Поэтому следующий тест фиксирует наблюдаемое поведение и должен быть согласован, если проект станет рабочим.

Добавляем в `TestSearchProducts`:

```python
    def test_search_without_matches(self, products_service):
        response = products_service.search_products(
            {"search_product": "aqa_missing_9af713"}
        )

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 200, body
        assert body["products"] == [], body
```

Контрольная точка:

```bash
python -m pytest -q test_search_products.py
```

Ожидаем пять случаев: три успешных поиска, отсутствие параметра и отсутствие совпадений. Во всём наборе теперь 11 тестов.

## 8. Добавляем ещё одну область: проверку входа

Сейчас проверим только сценарии, которым не нужен заранее созданный аккаунт. Позитивный вход нельзя надёжно тестировать случайными «рабочими» email и паролем из чужого аккаунта.

Создаём `services/auth_service.py`:

```python
class AuthService:
    def __init__(self, api_client):
        self.api_client = api_client

    def verify_login(self, payload):
        return self.api_client.request("POST", "/verifyLogin", data=payload)

    def delete_verify_login(self):
        return self.api_client.request("DELETE", "/verifyLogin")
```

В `conftest.py` добавляем импорт:

```python
from services.auth_service import AuthService
```

И ещё одну фикстуру:

```python
@pytest.fixture
def auth_service(api_client):
    return AuthService(api_client)
```

Создаём `test_verify_login.py`:

```python
from uuid import uuid4

import pytest


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.negative
class TestVerifyLogin:
    def test_login_without_email(self, auth_service):
        response = auth_service.verify_login({"password": "invalid-password"})

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 400, body
        assert body["message"] == (
            "Bad request, email or password parameter is missing in POST request."
        ), body

    def test_login_with_unknown_user(self, auth_service):
        payload = {
            "email": f"aqa-{uuid4().hex}@example.com",
            "password": "invalid-password",
        }
        response = auth_service.verify_login(payload)

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 404, body
        assert body["message"] == "User not found!", body

    def test_delete_verify_login_is_not_supported(self, auth_service):
        response = auth_service.delete_verify_login()

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["responseCode"] == 405, body
        assert body["message"] == "This request method is not supported.", body
```

UUID делает случайное совпадение с существующим аккаунтом крайне маловероятным. Это удобный приём для публичного учебного стенда; в управляемой среде лучше явно контролировать тестовые данные.

`DELETE /verifyLogin` проверяет неподдерживаемый метод проверки входа. Это не удаление пользователя: у удаления аккаунта другой endpoint.

Контрольная точка:

```bash
python -m pytest -q test_verify_login.py
python -m pytest -q
```

Ожидаем три теста входа и 14 тестов в общем наборе.

## 9. Итоговая структура и запуск

После всех шагов структура выглядит так:

```text
aqa_tests_starter/
├── clients/
│   ├── __init__.py
│   └── api_client.py
├── services/
│   ├── __init__.py
│   ├── auth_service.py
│   ├── brands_service.py
│   └── products_service.py
├── config.py
├── conftest.py
├── pytest.ini
├── requirements.txt
├── test_get_brands.py
├── test_get_products.py
├── test_search_products.py
├── test_verify_login.py
├── products.json
├── README.md
├── lecture.md
└── lecture_api_client.md
```

`products.json` сохраняем как существующий материал. Наши интеграционные тесты получают данные с API; файл не становится актуальным снимком стенда сам по себе.

Итоговые обязанности:

| Часть проекта | За что отвечает |
| --- | --- |
| `config.py` | Адрес API и общий timeout |
| `ApiClient` | URL, Session и отправка HTTP-запроса |
| Сервисы | Пути и методы конкретной области API |
| `conftest.py` | Создание и закрытие зависимостей |
| Тесты | Сценарии, входные данные и проверки результата |
| `pytest.ini` | Настройки запуска и список маркировок |

Проверяем сборку тестов без запросов к сервису:

```bash
python -m pytest --collect-only -q
```

Ожидаем 14 случаев. Затем запускаем нужные группы:

```bash
python -m pytest -q -m smoke
python -m pytest -q -m products
python -m pytest -q -m negative
python -m pytest -q -m "api and not negative"
python -m pytest -q
```

Количество случаев по группам:

| Выборка | Количество |
| --- | ---: |
| `smoke` | 2 |
| `products` | 8 |
| `brands` | 3 |
| `auth` | 3 |
| `negative` | 6 |
| `api and not negative` | 8 |
| Весь набор | 14 |

Переключение адреса API без изменения кода:

```bash
API_BASE_URL=https://automationexercise.com/api python -m pytest -q -m smoke
```

Все команды запускаем из корня проекта. Для Windows синтаксис активации окружения и задания переменной отличается.

## 10. Как разбирать падения

Держим порядок расследования: отправленный запрос → HTTP-ответ → JSON → конкретная проверка.

| Симптом | Что проверить |
| --- | --- |
| `ConnectionError` или `Timeout` | Доступность стенда, сеть, адрес, ограничения времени |
| HTTP 200, но неверный `responseCode` | Метод, endpoint и параметры запроса |
| Ошибка разбора JSON | `response.text`, HTTP-статус: вместо API мог прийти HTML |
| `KeyError: products` | Всё тело ответа: возможно, сервис вернул сообщение об ошибке |
| `Unknown pytest.mark...` | Регистрацию метки в `pytest.ini` и её написание |
| `fixture ... not found` | Имя аргумента теста и расположение `conftest.py` |
| Неожиданно пустой поиск | Формат `data`, ключ `search_product`, изменения каталога |

В примерах добавлены сообщения `response.text` и `body`, чтобы быстрее увидеть причину падения. Для будущих сценариев с персональными данными и паролями нужно выводить только разрешённые поля с маскированием чувствительных значений.

Не добавляем автоматические повторы только ради зелёного отчёта. Сначала выясняем, временная ли это недоступность стенда, дефект API или ошибка теста. Повтор операции, которая изменяет данные, требует отдельного решения.

### Почему пока есть похожие assert

На учебном этапе явные проверки помогают увидеть, что именно проверяет тест. Когда повторений станет больше, можно вынести небольшую проверку общей оболочки ответа в helper. Но helper не должен скрывать весь сценарий за названием вроде `check_everything`.

При дальнейшем росте проекта подробную проверку вложенных структур удобно описывать схемами. Сейчас мы сознательно обходимся двумя существующими зависимостями и сначала осваиваем разделение ответственности.

## 11. Практика и домашнее задание

### Обязательная часть

1. Пройти шаги 0–8 и получить 14 собранных тестов.
2. Проверить, что только `clients/api_client.py` использует `requests`; в тестах и сервисах нет низкоуровневых HTTP-вызовов.
3. Убедиться, что сервисы не импортируют тестовые файлы и не определяют адрес стенда.
4. Добавить проверку уникальности `id` в списке продуктов. Сначала проверить, что список непустой и у каждого элемента есть идентификатор.
5. Расширить проверку структуры продукта: проверить строку `category["category"]` и вложенный `category["usertype"]["usertype"]`. Перед обращением к вложенным значениям проверить типы и ключи соответствующих объектов.
6. Исследовать отсутствие `password` при переданном `email` в `verifyLogin`. Сравнить документацию и фактический ответ, затем добавить отдельный тест с понятным ожиданием.
7. Обновить README: установка, запуск всего набора, запуск smoke, переменная `API_BASE_URL`.

После пунктов 4–6 число тестов может измениться: явно указать, какие новые сценарии добавлены. Не нужно сохранять число 14 ценой объединения несвязанных проверок.

### Дополнительная часть: жизненный цикл аккаунта

Следующий этап развития — `AccountsService` и тестовые данные для позитивного входа. Методы и поля брать из [актуальной документации сервиса](https://automationexercise.com/api_list), а форму ответа сначала исследовать.

План реализации:

1. Подготовить отдельные синтетические данные с уникальным email.
2. Добавить сервисные методы создания аккаунта, получения его по email, обновления и удаления.
3. Использовать `data` для полей формы; для GET по email — `params`.
4. Сделать фикстуру, которая создаёт аккаунт, регистрирует его очистку после подтверждения создания и передаёт данные тесту. Освобождение ресурсов организовать так, чтобы падение теста не пропускало удаление; также продумать сбой подготовки после создания аккаунта.
5. Проверить позитивный вход на созданном пользователе.
6. Проверить обновление через повторное чтение пользователя: одного сообщения об успехе недостаточно.
7. Для теста удаления создать отдельного пользователя. Очистка должна учитывать, что тест уже мог удалить его, и не скрывать неожиданные ошибки удаления.

Каждый тест получает собственные данные и может запускаться отдельно. Не строим цепочку, где один тест создаёт аккаунт, второй обновляет, а третий удаляет: выборочный запуск и изменение порядка разрушат такую связь.

Для аккаунтов отдельно исследуем HTTP-статусы и `responseCode`. Из наблюдений по каталогу нельзя вывести поведение всех операций сервиса.

### Вопросы для обсуждения

- Чем `ApiClient` отличается от `ProductsService`?
- Зачем передавать клиент в конструктор сервиса?
- Почему фикстура с `yield` подходит для Session?
- Когда использовать `params`, `data` и `json`?
- Почему неверные входные данные должны доходить до API?
- Чем проверка структуры отличается от проверки бизнес-результата?
- Какие проверки основаны на документации, а какие — на наблюдении за стендом?
- Что потребуется изменить, чтобы тестировать другой стенд?

### Критерии готовности

Учащийся может объяснить путь запроса через три слоя, добавить новый сервисный метод без изменения клиента, написать самостоятельный тест и различить транспортный статус и код операции в JSON. Набор собирается без ошибок маркировок, Session закрывается после теста, а причины падений можно увидеть в отчёте.

---

Примечание к материалу: исходный проект и реальные ответы перечисленных сценариев исследованы 5 ноября 2026 года. В лекции приведён план изменений для выполнения учащимся; наличие этого файла само по себе не означает, что рефакторинг уже выполнен в репозитории.
