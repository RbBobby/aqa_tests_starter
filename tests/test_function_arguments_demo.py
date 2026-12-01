def has_duplicates(numbers):
    return len(numbers) != len(set(numbers))


first_result = has_duplicates([1, 2, 2])
second_result = has_duplicates([1, 2, 3])
third_result = has_duplicates([5, 5, 5, 5])

print(third_result)
print(first_result)
print(second_result)