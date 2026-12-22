# API Tests

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Запуск тестов

Запускайте команды из корня проекта с активированным виртуальным окружением:

```bash
python -m pytest --alluredir=allure-results --clean-alluredir
```

Тесты обращаются к внешнему API automationexercise.com и требуют доступа к сети.
Параметр `--alluredir` сохраняет результаты в `allure-results/`, а
`--clean-alluredir` очищает предыдущие результаты перед запуском.

Для запуска только smoke-тестов:

```bash
python -m pytest -m smoke
```

## Модели ответов

Для проверки структуры ответа брендов используется Pydantic 2. Метод
`BrandsService.get_brands()` возвращает `BrandsResponse`: поля доступны через
`result.responseCode`, `result.brands` и `result.brands[0].brand`.
Сервис товаров пока возвращает HTTP-объект `Response`.

Проверки моделей без обращения к сети:

```bash
python -m pytest tests/tests_api/test_brand_models.py -v
```

## Просмотр отчёта Allure

`allure-pytest` установлен вместе с Python-зависимостями. Для просмотра HTML-отчёта
дополнительно установите Allure CLI по [официальной инструкции](https://allurereport.org/docs/pytest/).
Проверьте установку командой `allure --version`, затем после запуска тестов выполните:

```bash
allure serve allure-results
```

Команда сформирует отчёт и откроет его в браузере. Чтобы сохранить HTML-отчёт:

```bash
allure generate allure-results --clean -o allure-report
```

Папки `allure-results/` и `allure-report/` исключены из Git.
