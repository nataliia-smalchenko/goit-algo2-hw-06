import json
import time
from hyperloglog import HyperLogLog
import pandas as pd

def load_ip_addresses(filename):
    """
    Завантажує IP-адреси з лог-файлу.
    
    Args:
        filename: шлях до файлу логів
        
    Returns:
        list: список IP-адрес
    """
    ip_addresses = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Пропускаємо порожні рядки
                if not line:
                    continue
                
                try:
                    # Парсимо JSON
                    log_entry = json.loads(line)
                    
                    # Витягуємо IP-адресу з поля remote_addr
                    if 'remote_addr' in log_entry and log_entry['remote_addr']:
                        ip_addresses.append(log_entry['remote_addr'])
                        
                except json.JSONDecodeError:
                    # Ігноруємо некоректні JSON рядки
                    print(f"Помилка парсингу JSON на рядку {line_num}")
                    continue
                except Exception as e:
                    # Ігноруємо інші помилки
                    print(f"Помилка обробки рядка {line_num}: {e}")
                    continue
                    
    except FileNotFoundError:
        print(f"Файл {filename} не знайдено")
        return []
    except Exception as e:
        print(f"Помилка читання файлу: {e}")
        return []
    
    return ip_addresses


def exact_count(ip_addresses):
    """
    Точний підрахунок унікальних IP-адрес за допомогою set.
    
    Args:
        ip_addresses: список або генератор IP-адрес
        
    Returns:
        tuple: (кількість унікальних, час виконання)
    """
    start_time = time.time()
    unique_ips = set(ip_addresses)
    count = len(unique_ips)
    elapsed_time = time.time() - start_time
    
    return count, elapsed_time


def hyperloglog_count(ip_addresses):
    """
    Наближений підрахунок унікальних IP-адрес за допомогою HyperLogLog.
    
    Args:
        ip_addresses: список або генератор IP-адрес
        
    Returns:
        tuple: (приблизна кількість унікальних, час виконання)
    """
    start_time = time.time()
    
    # Створюємо HyperLogLog з точністю 0.01 (чим менше, тим точніше)
    hll = HyperLogLog(0.01)
    
    # Додаємо всі IP-адреси
    hll.add_bulk(ip_addresses)
    
    count = len(hll)
    elapsed_time = time.time() - start_time
    
    return count, elapsed_time


def ip_generator(filename):
    """
    Генератор для потокової обробки IP-адрес з файлу.
    Ефективний для великих файлів - не завантажує все в пам'ять.
    
    Args:
        filename: шлях до файлу логів
        
    Yields:
        str: IP-адреса
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                if not line:
                    continue
                
                try:
                    log_entry = json.loads(line)
                    
                    if 'remote_addr' in log_entry and log_entry['remote_addr']:
                        yield log_entry['remote_addr']
                        
                except json.JSONDecodeError:
                    continue
                except Exception:
                    continue
                    
    except FileNotFoundError:
        print(f"Файл {filename} не знайдено")
        return
    except Exception as e:
        print(f"Помилка читання файлу: {e}")
        return


def compare_methods(filename):
    """
    Порівнює методи точного підрахунку та HyperLogLog.
    Для великих файлів використовує потокову обробку.
    
    Args:
        filename: шлях до файлу логів
    """
    print(f"Обробка файлу {filename}...\n")
    
    # Для малих файлів - завантажуємо в пам'ять для підрахунку загальної кількості
    # Для великих - можна використовувати лише генератор
    ip_list = load_ip_addresses(filename)
    total_records = len(ip_list) if ip_list else 0
    
    if total_records == 0:
        print("Не вдалося завантажити IP-адреси")
        return
    
    print(f"Знайдено {total_records} записів IP-адрес\n")
    
    # Точний підрахунок
    print("Виконання точного підрахунку...")
    exact_unique, exact_time = exact_count(ip_list)
    
    # HyperLogLog підрахунок - використовуємо генератор для економії пам'яті
    print("Виконання HyperLogLog підрахунку...")
    hll_unique, hll_time = hyperloglog_count(ip_generator(filename))
    
    # Розрахунок похибки
    error = abs(exact_unique - hll_unique) / exact_unique * 100
    
    # Створення таблиці результатів
    results = pd.DataFrame({
        'Точний підрахунок': [float(exact_unique), exact_time],
        'HyperLogLog': [float(hll_unique), hll_time]
    }, index=['Унікальні елементи', 'Час виконання (сек.)'])
    
    print("\nРезультати порівняння:")
    print(results.to_string())
    print(f"\nПохибка HyperLogLog: {error:.2f}%")
    print(f"Прискорення: {exact_time/hll_time:.2f}x" if hll_time > 0 else "Прискорення: N/A")


def main():
    """Основна функція для запуску порівняння."""
    filename = 'lms-stage-access.log'
    compare_methods(filename)


if __name__ == "__main__":
    main()