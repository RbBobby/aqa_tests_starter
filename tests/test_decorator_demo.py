from functools import wraps


# Создаём декоратор
def log_call(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Запускается функция: {func.__name__}")

        result = func(*args, **kwargs)

        print("Функция успешно завершена")

        return result

    return wrapper


# Применяем декоратор
@log_call
def add_numbers(a, b):
    return a + b


# Вызываем функцию
result = add_numbers(2, 3)

print(f"Результат: {result}")