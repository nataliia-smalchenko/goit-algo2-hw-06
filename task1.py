import hashlib


class BloomFilter:
    """
    Реалізація фільтра Блума для ефективної перевірки наявності елементів.
    """
    
    def __init__(self, size: int, num_hashes: int):
        """
        Ініціалізація фільтра Блума.
        
        Args:
            size: Розмір бітового масиву
            num_hashes: Кількість хеш-функцій
        """
        self.size = size
        self.num_hashes = num_hashes
        self.bit_array = [False] * size
    
    def _hash(self, item: str, seed: int) -> int:
        """
        Генерує хеш-значення для елемента з використанням seed.
        Використовується внутрішньо фільтром для розміщення у бітовому масиві.
        
        Args:
            item: Рядок для обробки (пароль як є, без попереднього хешування)
            seed: Seed для створення різних хеш-функцій
            
        Returns:
            Індекс у бітовому масиві
        """
        # Використовуємо SHA256 для внутрішньої роботи фільтра
        # Пароль передається як є, без попереднього хешування користувачем
        hash_obj = hashlib.sha256(f"{item}{seed}".encode('utf-8'))
        return int(hash_obj.hexdigest(), 16) % self.size
    
    def add(self, item: str) -> None:
        """
        Додає елемент до фільтра Блума.
        
        Args:
            item: Рядок для додавання (пароль у вигляді звичайного рядка)
        """
        # Перевірка на коректність вхідних даних
        if not isinstance(item, str):
            raise TypeError("Елемент має бути рядком")
        
        if not item:
            raise ValueError("Елемент не може бути порожнім рядком")
        
        # Встановлюємо біти для всіх хеш-функцій
        for i in range(self.num_hashes):
            index = self._hash(item, i)
            self.bit_array[index] = True
    
    def contains(self, item: str) -> bool:
        """
        Перевіряє, чи міститься елемент у фільтрі.
        
        Args:
            item: Рядок для перевірки (пароль у вигляді звичайного рядка)
            
        Returns:
            True, якщо елемент можливо є у фільтрі (може бути хибнопозитивним)
            False, якщо елемент точно відсутній у фільтрі
        """
        # Перевірка на коректність вхідних даних
        if not isinstance(item, str):
            raise TypeError("Елемент має бути рядком")
        
        if not item:
            raise ValueError("Елемент не може бути порожнім рядком")
        
        # Перевіряємо всі біти для всіх хеш-функцій
        for i in range(self.num_hashes):
            index = self._hash(item, i)
            if not self.bit_array[index]:
                return False
        
        return True


def check_password_uniqueness(bloom_filter: BloomFilter, passwords: list) -> dict:
    """
    Перевіряє список паролів на унікальність за допомогою фільтра Блума.
    
    Args:
        bloom_filter: Екземпляр BloomFilter з існуючими паролями
        passwords: Список паролів для перевірки (звичайні рядки)
        
    Returns:
        Словник з паролями та їх статусами
    """
    results = {}
    
    for password in passwords:
        # Обробка некоректних типів даних
        if not isinstance(password, str):
            results[str(password)] = "некоректний тип даних"
            continue
        
        # Обробка порожніх значень
        if not password:
            results[password] = "порожній пароль"
            continue
        
        # Перевірка наявності пароля у фільтрі
        # Пароль передається як звичайний рядок
        if bloom_filter.contains(password):
            results[password] = "вже використаний"
        else:
            results[password] = "унікальний"
    
    return results


if __name__ == "__main__":
    # Ініціалізація фільтра Блума
    bloom = BloomFilter(size=1000, num_hashes=3)

    # Додавання існуючих паролів (як звичайні рядки, без хешування)
    existing_passwords = ["password123", "admin123", "qwerty123"]
    for password in existing_passwords:
        bloom.add(password)

    # Перевірка нових паролів (як звичайні рядки)
    new_passwords_to_check = ["password123", "newpassword", "admin123", "guest"]
    results = check_password_uniqueness(bloom, new_passwords_to_check)

    # Виведення результатів
    for password, status in results.items():
        print(f"Пароль '{password}' — {status}.")
    
    print("\n--- Додаткові тести ---")
    
    # Тест з великим набором даних (перевірка ефективності пам'яті)
    print("\nТест масштабованості (після створення 1000 паролів):")
    large_bloom = BloomFilter(size=10000, num_hashes=5)
    
    # Додаємо 1000 паролів
    for i in range(1000):
        large_bloom.add(f"user_password_{i}")
    
    # Перевіряємо деякі паролі
    test_passwords = ["user_password_500", "user_password_1500", "new_unique_pass"]
    test_results = check_password_uniqueness(large_bloom, test_passwords)
    
    for password, status in test_results.items():
        print(f"Пароль '{password}' — {status}.")
    
    # Тест обробки некоректних даних
    print("\nТест обробки некоректних даних:")
    invalid_passwords = ["", None, 123, "valid_password"]
    
    error_bloom = BloomFilter(size=100, num_hashes=2)
    error_bloom.add("existing_pass")
    
    invalid_results = check_password_uniqueness(error_bloom, invalid_passwords)
    for password, status in invalid_results.items():
        print(f"Пароль '{password}' — {status}.")
    