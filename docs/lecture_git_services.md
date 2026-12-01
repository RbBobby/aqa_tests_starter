# Git и сервисы для API-тестов

**Проект:** `aqa_tests_starter` · **Исходная ветка:** `early_tests`

Разберём работу с ветками, вынесем запрос продуктов в сервис и обновим тест. Команды выполняем из папки проекта.

До занятия клонируем репозиторий, настраиваем доступ к GitHub и устанавливаем зависимости. На занятии разбираем продукты; бренды переносим самостоятельно по образцу.

## 1. Основные понятия

- **Git** — система хранения истории изменений.
- **GitHub** — платформа для размещения репозиториев и совместной работы.
- **Репозиторий** — история проекта и служебные данные Git, обычно в `.git`.
- **Ветка** — ссылка на коммит, обозначающая отдельную линию работы.
- **Коммит** — зафиксированное состояние проекта с метаданными и связями с историей.
- **Индекс** — подготовленное содержимое следующего коммита.
- `origin` — принятое имя удалённого репозитория.
- **Pull request, PR** — предложение объединить изменения на GitHub.
- **Review** — проверка изменений другим участником.
- **Merge** — объединение веток.

Сохранить файл, сделать коммит и отправить его на GitHub — три разных действия:

```text
Изменения → git add → Индекс → git commit → Локальная история → git push → GitHub
```

## 2. Получаем нужную ветку

Открываем терминал в корне проекта — папке с `README.md`, тестами и каталогом `services`. Проверяем состояние репозитория и текущую ветку:

```bash
git status
git branch
```

Звёздочка у `early_tests` означает, что сейчас выбрана эта ветка:

```text
* early_tests
  main
```

Если проект уже клонирован, сохраняем незавершённые изменения, затем выполняем:

```bash
git fetch origin
git switch early_tests
git pull --ff-only
```

- `fetch` получает историю и обновляет ссылки на удалённые ветки;
- `switch` переключает ветку;
- `pull --ff-only` подтягивает изменения, если истории не разошлись; иначе останавливается.

Если локальной ветки ещё нет и обычное переключение не сработало:

```bash
git switch --track origin/early_tests
```

**Для новой локальной копии** сначала выполняем из родительской папки:

```bash
git clone git@github.com:RbBobby/aqa_tests_starter.git
cd aqa_tests_starter
```

ZIP содержит файлы без истории Git. `git clone` получает репозиторий с историей. HTTPS и SSH — способы подключения; оба поддерживают клонирование с историей. `git init` в распакованном ZIP создаёт новый репозиторий и не связывает его историю с исходной. [Подробнее о клонировании](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository)

## 3. SSH: настройка один раз

SSH позволяет GitHub узнавать пользователя по ключевой паре. **Приватный ключ** хранится только у вас, **публичный** добавляется в GitHub. Успешный вход не предоставляет автоматически права на чужие репозитории.

Сначала проверяем существующие ключи:

```bash
ls -la ~/.ssh
```

Если подходящего ключа нет, создаём его со своим email:

```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

Принимаем стандартный путь, если он свободен, и задаём парольную фразу. Существующий ключ не перезаписываем.

Для стандартного имени на macOS:

```bash
eval "$(ssh-agent -s)"
/usr/bin/ssh-add --apple-use-keychain ~/.ssh/id_ed25519
pbcopy < ~/.ssh/id_ed25519.pub
```

SSH-агент хранит загруженные ключи для аутентификации. Публичный ключ из буфера вставляем в **GitHub → Settings → SSH and GPG keys → New SSH key**, тип **Authentication Key**. При другом имени файла меняем пути в командах. [Инструкция GitHub](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent)

Проверяем вход:

```bash
ssh -T git@github.com
```

Ожидаем сообщение `Hi USERNAME! You've successfully authenticated...`. При первом подключении сверяем [отпечаток сервера](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints) перед подтверждением доверия.

Если существующий `origin` использует HTTPS, переключаем его на SSH:

```bash
git remote set-url origin git@github.com:RbBobby/aqa_tests_starter.git
```

## 4. Готовим окружение

**Виртуальное окружение** — отдельный набор зависимостей проекта. **pip** устанавливает библиотеки, **pytest** запускает тесты.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requairements.txt
python -m pytest -v
```

В проекте файл называется именно `requairements.txt` — с опечаткой. Готовое окружение повторно создавать не нужно, но в новом терминале его следует активировать.

Команды `python -m pip` и `python -m pytest` используют текущий Python. Его путь можно проверить:

```bash
python -c "import sys; print(sys.executable)"
```

Ожидаем путь внутри `.venv`. В VS Code выбираем тот же интерпретатор.

**`.gitignore`** исключает неотслеживаемые файлы из обычного добавления в Git. В проекте уже исключены `.venv`, кеши и локальные настройки IDE. Игнорирование не прекращает отслеживание ранее добавленного файла. [Документация](https://git-scm.com/docs/gitignore)

## 5. Начинаем задачу в отдельной ветке

При чистой рабочей папке создаём ветку от актуальной `early_tests`:

```bash
git switch early_tests
git pull --ff-only
git switch -c products_service
```

Если ветка задачи уже существует, используем `git switch products_service` после проверки, что это нужная ветка.

В этом занятии PR направляем **из `products_service` в `early_tests`**. Такой процесс позволяет проверить работу до её принятия в общую ветку. Обязательное review обеспечивается настройками репозитория, а не именем ветки.

## 6. Выносим запросы в сервисы

Сейчас тесты продуктов вызывают `requests.get` напрямую, а файл `services/products_service.py` пуст. Перенесём отправку запроса в отдельный класс.

**API** — интерфейс взаимодействия программ. **Endpoint** — точка обращения к API; для операции важны путь и HTTP-метод. **Сервисный класс** объединяет вызовы API одной области. Его наличие не означает, что на сервере существует отдельный микросервис.

```text
Тест → Сервис → Requests → API
```

Полное содержимое `services/products_service.py`:

```python
import requests


BASE_URL = "https://automationexercise.com/api"


class ProductsService:
    def __init__(self):
        self.base_url = BASE_URL

    def get_products(self):
        url = self.base_url + "/productsList"
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            raise AssertionError(
                f"GET {url}: ожидали HTTP 200, "
                f"получили {response.status_code}; "
                f"body={response.text[:500]}"
            )
        return response
```

Здесь:

- `ProductsService` — класс, `ProductsService()` создаёт его экземпляр;
- `__init__` инициализирует объект, `self` указывает на текущий экземпляр;
- `self.base_url` — атрибут с общим адресом API;
- `get_products()` отправляет запрос и возвращает объект ответа;
- `timeout` ограничивает ожидание соединения и чтения, но не задаёт точный предел общей длительности;
- при неверном HTTP-статусе `AssertionError` прерывает выполнение и делает тест упавшим.

Полное содержимое `services/brands_service.py`:

```python
import requests


BASE_URL = "https://automationexercise.com/api"


class BrandsService:
    def __init__(self):
        self.base_url = BASE_URL

    def get_brands(self):
        url = self.base_url + "/brandsList"
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            raise AssertionError(
                f"GET {url}: ожидали HTTP 200, "
                f"получили {response.status_code}; "
                f"body={response.text[:500]}"
            )
        return response
```

Удаляем прежний импорт `BASE_URL` из `test_get_products`. **Сервис не должен зависеть от теста.** Общий URL пока повторяется; его вынесем при добавлении `ApiClient`.

### Почему статус проверяется в сервисе

В этом занятии методы представляют именно успешное получение каталога, поэтому сами требуют HTTP 200. Отдельные тесты только на статус можно убрать: проверка выполняется при каждом вызове этих методов.

Это соглашение не распространяем на универсальный HTTP-клиент: негативным тестам может понадобиться ответ с HTTP 400 или 404. Обязательное ожидание 200 помешает его исследовать.

## 7. Обновляем тесты

**Assertion** — проверка результата. **JSON** — формат данных; `response.json()` разбирает тело ответа в объекты Python.

Полное содержимое `test_get_products.py`:

```python
import pytest

from services.products_service import ProductsService


@pytest.mark.products
@pytest.mark.smoke
@pytest.mark.api
class TestGetProducts:
    def test_get_products_returns_non_empty_list(self):
        products_service = ProductsService()

        response = products_service.get_products()

        body = response.json()
        assert body["responseCode"] == 200, body
        assert isinstance(body["products"], list), body
        assert body["products"], "Список продуктов пуст"
```

Полное содержимое `test_get_brands.py`:

```python
import pytest

from services.brands_service import BrandsService


@pytest.mark.brands
@pytest.mark.smoke
@pytest.mark.api
class TestGetBrands:
    def test_get_brands_returns_non_empty_list(self):
        brands_service = BrandsService()

        response = brands_service.get_brands()

        body = response.json()
        assert body["responseCode"] == 200, body
        assert isinstance(body["brands"], list), body
        assert body["brands"], "Список брендов пуст"
```

Схема теста: **подготовка → действие → проверка**. Сервис проверяет HTTP-статус, тест — результат операции и содержимое.

`responseCode` в JSON и HTTP-статус — разные значения. На исследованном Automation Exercise неподдерживаемый POST возвращал HTTP 200 с `responseCode: 405`. Поэтому одного HTTP-статуса недостаточно. [Описание API](https://automationexercise.com/api_list)

Проверяем тип списка и его непустоту. Прежнее условие `len(products) > 33` имеет смысл только при требовании минимум 34 продуктов. Замена его на непустой список меняет цель теста: теперь это smoke-проверка основного успешного сценария.

**Рефакторинг** сохраняет поведение, поэтому при выполнении по шагам сначала переносим запрос с прежними проверками, убеждаемся в работоспособности и только затем меняем ожидание количества.

## 8. Регистрируем маркировки и запускаем

**Маркировка** группирует тесты. Например, `products` — тесты продуктов, `smoke` — основные сценарии.

Создаём `pytest.ini`:

```ini
[pytest]
addopts = --strict-markers
markers =
    api: тесты API
    smoke: основные успешные сценарии
    products: операции с продуктами
    brands: операции с брендами
```

`--strict-markers` помогает находить опечатки в метках.

```bash
python -m pytest --collect-only -q
python -m pytest -v
python -m pytest -v -m products
```

После выполнения всех примеров, включая домашнюю работу с брендами, ожидаем **два теста**. На занятии запускаем только продукты через `python -m pytest -v -m products`. `--collect-only` проверяет их обнаружение и импорты без выполнения тел.

Для проверки диагностики временно заменяем ожидаемый статус продуктов на 201, запускаем тест и находим место падения в сервисе. Затем возвращаем 200. **Traceback** показывает цепочку вызовов, приведших к ошибке.

## 9. Коммит, push и PR

Проверяем изменения и подготавливаем только файлы задания:

```bash
git status
git diff
git add services/products_service.py services/brands_service.py test_get_products.py test_get_brands.py pytest.ini
git diff --cached
git commit -m "Вынесены запросы каталога в сервисы"
git push -u origin products_service
```

`git diff` показывает не добавленные в индекс изменения отслеживаемых файлов; новые файлы просматриваем отдельно. `git diff --cached` показывает содержимое будущего коммита. Если после `git add` изменили файл ещё раз, добавляем его повторно.

`push -u` отправляет ветку и связывает её с удалённой. Для следующих коммитов обычно достаточно `git push`.

На GitHub создаём PR: **base — `early_tests`, compare — `products_service`**. Описываем изменения и фактический результат запуска. После review исправления отправляем в ту же ветку — PR обновится. [Как устроен PR](https://docs.github.com/en/pull-requests/reference/pull-requests)

## 10. Частые ошибки

- `not a git repository` — папку через `pwd`; наличие репозитория вместо ZIP-копии.
- `Permission denied (publickey)` — ключ в агенте, публичную часть в нужном аккаунте GitHub.
- `entirely different commit histories` — не был ли создан отдельный репозиторий через `git init`; способ HTTPS/SSH здесь ни при чём.
- `pathspec ... did not match any files` — текущую папку, точное имя и путь файла.
- `There is no merge in progress` — возможно, merge уже завершён; посмотреть `git status`.
- `No module named pytest` — активацию `.venv` и установку зависимостей.
- `command not found: code` — доступность команды VS Code в PATH; можно открыть через `open -a "Visual Studio Code" .`.
- **Ошибка JSON или `KeyError`** — HTTP-статус и текст ответа: могло прийти сообщение об ошибке или HTML.

Если Git открыл **Vim** для сообщения коммита: `Esc` → набрать `:wq` → Enter. Это сохранит сообщение и закроет редактор.

Если истории независимы, понятный способ восстановления — сохранить старую ветку, создать новую от правильной базы и перенести свои файлы с проверкой diff. Принудительное объединение историй — отдельная операция, а не обычный этап работы с PR.

## Практика и домашнее задание

1. Завершить начатый на занятии пример продуктов и самостоятельно перенести бренды в сервис по образцу.
2. Добавить тест структуры продукта: обязательные поля `id`, `name`, `price`, `brand`, `category` и их типы.
3. Добавить тест структуры бренда: целочисленный `id` и непустой строковый `brand`.
4. Обновить README командами установки и запуска.
5. Проверить тесты и создать PR в `early_tests`.

После двух новых тестов структуры ожидаем четыре случая. Перед обращением к элементам списка проверяем, что он непустой.

**Вопросы для самопроверки:** чем коммит отличается от push? Почему сервис не импортирует тест? Где проверяется HTTP-статус? Чем он отличается от `responseCode`? Что перейдёт в общий `ApiClient` при дальнейшем развитии проекта?

Следующая тема — `ApiClient`, фикстуры и негативные сценарии; она разобрана в `lecture_api_client.md`.

## Шпаргалка по Git

Команды выполняем из папки проекта. Имена веток и файлов в примерах заменяем своими.

### Проверить состояние

```bash
git status                       # Ветка и изменённые файлы
git branch                       # Локальные ветки; * — текущая
git branch -r                    # Известные удалённые ветки
git remote -v                    # Адреса удалённого репозитория
git log --oneline -5              # Последние пять коммитов
```

### Получить проект или обновления

```bash
# Скачать проект в новую папку
git clone git@github.com:RbBobby/aqa_tests_starter.git

# В существующем проекте получить историю с GitHub
git fetch origin

# Обновить текущую ветку с настроенным upstream
git pull --ff-only
```

`fetch` не меняет рабочие файлы. `pull --ff-only` обновляет текущую ветку, если истории не разошлись. Для продолжения существующего проекта используем `clone`, а не `init` в скачанном ZIP.

### Работать с ветками

```bash
git switch early_tests                       # Переключиться на ветку
git switch -c products_service                # Создать ветку от текущей
git switch --track origin/early_tests         # Создать локальную по удалённой
```

Последняя команда нужна только при отсутствии локальной `early_tests`. Перед переключением сохраняем незавершённую работу.

### Посмотреть и сохранить изменения

```bash
git diff                                     # Изменения вне индекса
git add services/products_service.py         # Подготовить файл к коммиту
git diff --cached                            # Посмотреть будущий коммит
git commit -m "Добавлен сервис продуктов"    # Создать локальный коммит
```

Новые неотслеживаемые файлы видны в `git status`, но их содержимое нужно открыть отдельно. После новых правок повторяем `git add`.

### Отправить на GitHub

```bash
git push -u origin products_service          # Первая отправка ветки
git push                                     # Следующие отправки
```

Затем открываем PR: **base — `early_tests`, compare — `products_service`**.

### Убрать файл из будущего коммита

```bash
git restore --staged services/products_service.py
```

Команда убирает подготовленные изменения файла из индекса относительно текущего коммита. Правки в рабочей папке сохраняются.

### Разобраться со слиянием

```bash
git status                                   # Проверить состояние слияния
```

При конфликтах исправляем содержимое указанных файлов, удаляем маркеры конфликта и завершаем:

```bash
git add services/products_service.py         # Указать исправленные файлы
git merge --continue
```

Для отмены незавершённого слияния:

```bash
git merge --abort
```

Если слияние уже завершилось, `--continue` и `--abort` не нужны. Если открылся Vim с сообщением коммита: **Esc → `:wq` → Enter**.

### Обычный порядок работы

**Обновить базовую ветку → создать ветку задачи → изменить код → проверить тесты → посмотреть diff → add → commit → push → PR → review.**
