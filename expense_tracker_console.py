import json
import os
from datetime import datetime
from collections import deque
from typing import List, Optional

# ------------------ Модель данных Expense ------------------
class Expense:
    """Модель расхода"""

    def __init__(self, amount: float, category: str, date: str):
        self._amount = amount
        self._category = category
        self._date = date
        self._id = None

    @property
    def amount(self) -> float:
        return self._amount

    @amount.setter
    def amount(self, value: float):
        if value <= 0:
            raise ValueError("Сумма должна быть положительной")
        self._amount = value

    @property
    def category(self) -> str:
        return self._category

    @category.setter
    def category(self, value: str):
        if not value or not value.strip():
            raise ValueError("Категория не может быть пустой")
        self._category = value.strip()

    @property
    def date(self) -> str:
        return self._date

    @date.setter
    def date(self, value: str):
        # Валидация формата даты
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Неверный формат даты. Используйте ГГГГ-ММ-ДД")
        self._date = value

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int):
        self._id = value

    def to_dict(self) -> dict:
        """Конвертация в словарь для JSON"""
        return {
            'id': self._id,
            'amount': self._amount,
            'category': self._category,
            'date': self._date
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Создание объекта из словаря"""
        expense = cls(data['amount'], data['category'], data['date'])
        expense.id = data.get('id')
        return expense

    def __str__(self) -> str:
        return f"#{self._id:3} | {self._date} | {self._category:12} | {self._amount:8.2f} ₽"


# ------------------ Управление расходами ------------------
class ExpenseTracker:
    """Трекер расходов с использованием структур данных"""

    def __init__(self):
        # Основное хранилище - список
        self.expenses: List[Expense] = []

        # Очередь для последних операций (максимум 10)
        self.recent_operations: deque = deque(maxlen=10)

        # Файл для данных
        self.data_file = "expenses.json"

        # Категории расходов
        self.categories = ['Еда', 'Транспорт', 'Развлечения', 'Жилье',
                          'Здоровье', 'Одежда', 'Образование', 'Другое']

        # Загрузка данных
        self.load_data()

        # Добавление операции в очередь
        self.add_operation("Приложение запущено")

    def add_operation(self, operation: str):
        """Добавление операции в очередь"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.recent_operations.append(f"[{timestamp}] {operation}")

    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.expenses = [Expense.from_dict(item) for item in data]
                    self.add_operation(f"Загружено {len(self.expenses)} записей")
            except Exception as e:
                print(f"⚠️ Ошибка загрузки данных: {e}")
                self.expenses = []

    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            data = [expense.to_dict() for expense in self.expenses]
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.add_operation(f"Сохранено {len(self.expenses)} записей")
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False

    def validate_amount(self, amount_str: str) -> Optional[float]:
        """Валидация суммы"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                print("❌ Ошибка: Сумма должна быть положительной!")
                return None
            return amount
        except ValueError:
            print("❌ Ошибка: Введите корректное число!")
            return None

    def validate_date(self, date_str: str) -> Optional[str]:
        """Валидация даты"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("❌ Ошибка: Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return None

    def add_expense(self, amount: float, category: str, date: str):
        """Добавление расхода"""
        try:
            expense = Expense(amount, category, date)

            # Генерация ID
            if self.expenses:
                expense.id = max(e.id for e in self.expenses) + 1
            else:
                expense.id = 1

            self.expenses.append(expense)
            self.save_data()
            self.add_operation(f"Добавлен расход: {amount} ₽ ({category})")
            print(f"✅ Расход успешно добавлен! (ID: {expense.id})")
            return True
        except ValueError as e:
            print(f"❌ Ошибка: {e}")
            return False

    def view_all_expenses(self):
        """Просмотр всех расходов"""
        if not self.expenses:
            print("\n📭 Список расходов пуст!")
            return

        print("\n" + "="*70)
        print(f"{'ID':3} | {'Дата':10} | {'Категория':12} | {'Сумма':10}")
        print("="*70)

        for expense in self.expenses:
            print(expense)

        print("="*70)
        total = sum(e.amount for e in self.expenses)
        print(f"💰 ИТОГО: {total:.2f} ₽")

    def delete_expense(self, expense_id: int):
        """Удаление расхода по ID"""
        for i, expense in enumerate(self.expenses):
            if expense.id == expense_id:
                deleted = self.expenses.pop(i)
                self.save_data()
                self.add_operation(f"Удален расход: {deleted.amount} ₽ ({deleted.category})")
                print(f"✅ Расход #{expense_id} удален!")
                return True

        print(f"❌ Расход с ID {expense_id} не найден!")
        return False

    def filter_by_category(self, category: str) -> List[Expense]:
        """Фильтрация по категории"""
        filtered = [e for e in self.expenses if e.category.lower() == category.lower()]
        return filtered

    def filter_by_date_range(self, start_date: str, end_date: str) -> List[Expense]:
        """Фильтрация по диапазону дат"""
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")

            filtered = []
            for expense in self.expenses:
                expense_date = datetime.strptime(expense.date, "%Y-%m-%d")
                if start <= expense_date <= end:
                    filtered.append(expense)
            return filtered
        except ValueError:
            print("❌ Ошибка: Неверный формат даты!")
            return []

    def calculate_sum_for_period(self, start_date: str, end_date: str) -> float:
        """Подсчёт суммы расходов за период"""
        filtered = self.filter_by_date_range(start_date, end_date)
        total = sum(e.amount for e in filtered)
        return total

    def show_filtered_expenses(self, expenses: List[Expense], title: str = "Отфильтрованные расходы"):
        """Отображение отфильтрованных расходов"""
        if not expenses:
            print(f"\n📭 {title}: нет записей")
            return

        print(f"\n📊 {title}:")
        print("="*70)
        print(f"{'ID':3} | {'Дата':10} | {'Категория':12} | {'Сумма':10}")
        print("="*70)

        for expense in expenses:
            print(expense)

        print("="*70)
        total = sum(e.amount for e in expenses)
        print(f"💰 Сумма за период: {total:.2f} ₽")

    def get_statistics(self):
        """Получение статистики"""
        if not self.expenses:
            print("\n📭 Нет данных для статистики")
            return

        # Статистика по категориям
        stats = {}
        for expense in self.expenses:
            stats[expense.category] = stats.get(expense.category, 0) + expense.amount

        print("\n" + "="*50)
        print("📊 СТАТИСТИКА РАСХОДОВ")
        print("="*50)

        for category, total in sorted(stats.items(), key=lambda x: x[1], reverse=True):
            percentage = (total / sum(stats.values())) * 100
            print(f"{category:12}: {total:8.2f} ₽ ({percentage:5.1f}%)")

        print("="*50)
        print(f"💰 Общая сумма: {sum(stats.values()):.2f} ₽")
        print(f"📝 Всего записей: {len(self.expenses)}")

        # Средний расход в день
        if len(self.expenses) > 0:
            avg = sum(e.amount for e in self.expenses) / len(self.expenses)
            print(f"📊 Средний расход: {avg:.2f} ₽")

    def show_recent_operations(self):
        """Показать последние операции"""
        if not self.recent_operations:
            print("\n📭 Нет операций в истории")
            return

        print("\n📝 ПОСЛЕДНИЕ ОПЕРАЦИИ:")
        print("-"*40)
        for op in self.recent_operations:
            print(f"  {op}")

    def get_categories_list(self):
        """Получение списка категорий"""
        return self.categories


# ------------------ Консольный интерфейс ------------------
def print_header():
    """Печать заголовка"""
    print("\n" + "="*60)
    print("      💰 EXPENSE TRACKER - Трекер расходов 💰")
    print("="*60)


def print_menu():
    """Печать меню"""
    print("\n📋 ГЛАВНОЕ МЕНЮ:")
    print("  ┌─────────────────────────────────────────┐")
    print("  │ 1. ➕ Добавить расход                    │")
    print("  │ 2. 📋 Просмотреть все расходы            │")
    print("  │ 3. 🗑️ Удалить расход                     │")
    print("  │ 4. 🔍 Фильтрация по категории            │")
    print("  │ 5. 📅 Фильтрация по периоду              │")
    print("  │ 6. 💰 Подсчёт суммы за период            │")
    print("  │ 7. 📊 Статистика                         │")
    print("  │ 8. 📝 История операций                   │")
    print("  │ 9. 💾 Сохранить данные                   │")
    print("  │ 0. 🚪 Выход                              │")
    print("  └─────────────────────────────────────────┘")


def add_expense_menu(tracker: ExpenseTracker):
    """Меню добавления расхода"""
    print("\n➕ ДОБАВЛЕНИЕ РАСХОДА")
    print("-"*40)

    # Ввод суммы
    while True:
        amount_str = input("💰 Сумма (₽): ").strip()
        amount = tracker.validate_amount(amount_str)
        if amount is not None:
            break

    # Выбор категории
    categories = tracker.get_categories_list()
    print("\n📂 Доступные категории:")
    for i, cat in enumerate(categories, 1):
        print(f"  {i}. {cat}")
    print("  0. Другое (ввести вручную)")

    while True:
        try:
            cat_choice = input("\nВыберите категорию (1-{}): ".format(len(categories))).strip()
            if cat_choice == '0':
                category = input("Введите название категории: ").strip()
                if category:
                    break
                else:
                    print("❌ Категория не может быть пустой!")
            else:
                idx = int(cat_choice) - 1
                if 0 <= idx < len(categories):
                    category = categories[idx]
                    break
                else:
                    print("❌ Неверный выбор!")
        except ValueError:
            print("❌ Введите число!")

    # Ввод даты
    while True:
        date_str = input("📅 Дата (ГГГГ-ММ-ДД) [Enter - сегодня]: ").strip()
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
            break
        date = tracker.validate_date(date_str)
        if date is not None:
            date_str = date
            break

    tracker.add_expense(amount, category, date_str)


def view_expenses_menu(tracker: ExpenseTracker):
    """Меню просмотра всех расходов"""
    tracker.view_all_expenses()


def delete_expense_menu(tracker: ExpenseTracker):
    """Меню удаления расхода"""
    print("\n🗑️ УДАЛЕНИЕ РАСХОДА")
    print("-"*40)

    if not tracker.expenses:
        print("📭 Нет расходов для удаления!")
        return

    tracker.view_all_expenses()

    try:
        expense_id = int(input("\nВведите ID расхода для удаления: ").strip())
        tracker.delete_expense(expense_id)
    except ValueError:
        print("❌ Ошибка: Введите корректный ID!")


def filter_by_category_menu(tracker: ExpenseTracker):
    """Меню фильтрации по категории"""
    print("\n🔍 ФИЛЬТРАЦИЯ ПО КАТЕГОРИИ")
    print("-"*40)

    categories = tracker.get_categories_list()
    print("Доступные категории:")
    for i, cat in enumerate(categories, 1):
        print(f"  {i}. {cat}")

    category = input("\nВведите название категории: ").strip()
    if not category:
        print("❌ Категория не может быть пустой!")
        return

    filtered = tracker.filter_by_category(category)
    tracker.show_filtered_expenses(filtered, f"Расходы по категории '{category}'")


def filter_by_period_menu(tracker: ExpenseTracker):
    """Меню фильтрации по периоду"""
    print("\n📅 ФИЛЬТРАЦИЯ ПО ПЕРИОДУ")
    print("-"*40)

    # Начальная дата
    while True:
        start_date = input("📅 Начальная дата (ГГГГ-ММ-ДД): ").strip()
        if not start_date:
            print("❌ Начальная дата обязательна!")
            continue
        start = tracker.validate_date(start_date)
        if start is not None:
            start_date = start
            break

    # Конечная дата
    while True:
        end_date = input("📅 Конечная дата (ГГГГ-ММ-ДД): ").strip()
        if not end_date:
            print("❌ Конечная дата обязательна!")
            continue
        end = tracker.validate_date(end_date)
        if end is not None:
            end_date = end
            break

    filtered = tracker.filter_by_date_range(start_date, end_date)
    tracker.show_filtered_expenses(filtered, f"Расходы за период {start_date} - {end_date}")


def calculate_sum_menu(tracker: ExpenseTracker):
    """Меню подсчёта суммы за период"""
    print("\n💰 ПОДСЧЁТ СУММЫ ЗА ПЕРИОД")
    print("-"*40)

    # Начальная дата
    while True:
        start_date = input("📅 Начальная дата (ГГГГ-ММ-ДД): ").strip()
        if not start_date:
            print("❌ Начальная дата обязательна!")
            continue
        start = tracker.validate_date(start_date)
        if start is not None:
            start_date = start
            break

    # Конечная дата
    while True:
        end_date = input("📅 Конечная дата (ГГГГ-ММ-ДД): ").strip()
        if not end_date:
            print("❌ Конечная дата обязательна!")
            continue
        end = tracker.validate_date(end_date)
        if end is not None:
            end_date = end
            break

    total = tracker.calculate_sum_for_period(start_date, end_date)
    print(f"\n💰 Сумма расходов за период {start_date} - {end_date}: {total:.2f} ₽")


def statistics_menu(tracker: ExpenseTracker):
    """Меню статистики"""
    tracker.get_statistics()


def history_menu(tracker: ExpenseTracker):
    """Меню истории операций"""
    tracker.show_recent_operations()


def save_data_menu(tracker: ExpenseTracker):
    """Меню сохранения данных"""
    if tracker.save_data():
        print("✅ Данные успешно сохранены!")


# ------------------ Главная функция ------------------
def main():
    """Главная функция приложения"""
    tracker = ExpenseTracker()

    while True:
        print_header()
        print_menu()

        choice = input("\n👉 Ваш выбор: ").strip()

        if choice == '1':
            add_expense_menu(tracker)
        elif choice == '2':
            view_expenses_menu(tracker)
        elif choice == '3':
            delete_expense_menu(tracker)
        elif choice == '4':
            filter_by_category_menu(tracker)
        elif choice == '5':
            filter_by_period_menu(tracker)
        elif choice == '6':
            calculate_sum_menu(tracker)
        elif choice == '7':
            statistics_menu(tracker)
        elif choice == '8':
            history_menu(tracker)
        elif choice == '9':
            save_data_menu(tracker)
        elif choice == '0':
            print("\n👋 До свидания! Хорошего дня!")
            tracker.save_data()  # Автосохранение перед выходом
            break
        else:
            print("❌ Неверный выбор! Попробуйте снова.")

        input("\n🔹 Нажмите Enter для продолжения...")


# ------------------ Запуск приложения ------------------
if __name__ == "__main__":
    main()
