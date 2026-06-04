import os.path
from typing import Optional, Iterator, Dict, List, Any

change = 3

class Person:
    """Базовый класс для наследования"""

    def __init__(self, name: str, email: str):
        self._name = name
        self._email = email

    def __repr__(self) -> str:
        return f"Person(name='{self._name}', email='{self._email}')"

    def get_contact_info(self) -> str:
        """Метод для получения контактной информации"""
        return f"{self._name}: {self._email}"


class Student(Person):
    """Класс, описывающий студента (наследуется от Person)"""

    def __init__(self, number: int, name: str, email: str, group: str):
        Person.__init__(self, name, email)
        self._number = number
        self._group = group

    def __setattr__(self, name: str, value: Any) -> None:
        """Перегрузка __setattr__ для контроля записи значений в свойства"""
        if name == '_number' and not isinstance(value, int):
            raise ValueError("Номер должен быть целым числом")
        elif name == '_name' and (not isinstance(value, str) or not value.strip()):
            raise ValueError("Имя не может быть пустым")
        elif name == '_email' and (not isinstance(value, str) or '@' not in value):
            raise ValueError("Email должен содержать @")
        elif name == '_group' and not isinstance(value, str):
            raise ValueError("Группа должна быть строкой")
        super().__setattr__(name, value)

    def __repr__(self) -> str:
        """Перегрузка repr для удобного отображения"""
        return f"Student(number={self._number}, name='{self._name}', email='{self._email}', group='{self._group}')"

    def __str__(self) -> str:
        """Строковое представление студента"""
        return f"{self._number}\t{self._name}\t{self._email}\t{self._group}"

    @property
    def number(self) -> int:
        return self._number

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @property
    def group(self) -> str:
        return self._group

    def get_contact_info(self) -> str:
        """Переопределение метода базового класса"""
        return f"Студент {self._name}: {self._email}, группа {self._group}"

    @staticmethod
    def from_csv_line(line: str) -> Optional['Student']:
        """Статический метод для создания студента из строки CSV"""
        parts = line.strip().split(',')
        if len(parts) >= 4:
            try:
                number = int(parts[0].strip())
                name = parts[1].strip()
                email = parts[2].strip()
                group = parts[3].strip()
                return Student(number, name, email, group)
            except ValueError:
                return None
        return None

    @staticmethod
    def validate_email(email: str) -> bool:
        """Статический метод для валидации email"""
        return '@' in email and len(email) > 3


class StudentGroup:
    """Класс для работы с коллекцией студентов, реализующий итератор"""

    def __init__(self):
        self._students: Dict[int, Student] = {}
        self._last_index = 0

    def __setattr__(self, name: str, value: Any) -> None:
        """Контроль записи в свойства"""
        if name == '_students' and not isinstance(value, dict):
            raise ValueError("_students должен быть словарем")
        super().__setattr__(name, value)

    def __getitem__(self, index: int) -> Student:
        """Доступ к элементам коллекции по индексу"""
        if index < 0 or index >= len(self._students):
            raise IndexError("Индекс вне диапазона")
        return list(self._students.values())[index]

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        """Итератор для перебора студентов"""
        self._last_index = 0
        return self

    def __next__(self) -> Student:
        """Реализация итератора"""
        if self._last_index >= len(self._students):
            raise StopIteration
        result = self[self._last_index]
        self._last_index += 1
        return result

    def __repr__(self) -> str:
        return f"StudentGroup(students={list(self._students.values())})"

    def add_student(self, student: Student) -> None:
        """Добавление студента в коллекцию"""
        self._students[student.number] = student

    def get_student(self, number: int) -> Optional[Student]:
        """Получение студента по номеру"""
        return self._students.get(number)

    def sort_by_number(self) -> List[Student]:
        """Сортировка по номеру"""
        return sorted(self._students.values(), key=lambda s: s.number)

    def sort_by_name(self) -> List[Student]:
        """Сортировка по имени"""
        return sorted(self._students.values(), key=lambda s: s.name)

    def get_students_by_group(self, group_name: str) -> List[Student]:
        """Получить студентов только одной конкретной группы"""
        return [s for s in self._students.values() if s.group == group_name]

    def get_all_groups(self) -> set:
        """Получение всех уникальных групп"""
        return set(s.group for s in self._students.values())

    def generate_students_from_csv(self, filepath: str) -> Iterator[Student]:
        """Генератор для чтения студентов из CSV файла"""
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                for line in file:
                    student = Student.from_csv_line(line)
                    if student:
                        yield student
        except FileNotFoundError:
            print(f"Файл {filepath} не найден")

    def save_to_csv(self, filepath: str) -> None:
        """Сохранение студентов в CSV файл (перезапись)"""
        with open(filepath, 'w', encoding='utf-8') as file:
            for student in self._students.values():
                file.write(f"{student.number},{student.name},{student.email},{student.group}\n")

    def add_student_to_csv(self, filepath: str, student: Student) -> None:
        """Добавление нового студента в CSV файл (дозапись)"""
        try:
            with open(filepath, 'a', encoding='utf-8') as file:
                file.write(f"{student.number},{student.name},{student.email},{student.group}\n")
            print(f"✓ Студент {student.name} добавлен в файл {filepath}")
        except Exception as e:
            print(f"Ошибка при добавлении студента: {e}")

    @staticmethod
    def get_directory_file_count(path: str) -> int:
        """Статический метод для подсчета файлов в директории"""
        count = 0
        try:
            if os.path.exists(path):
                for item in os.listdir(path):
                    if os.path.isfile(os.path.join(path, item)):
                        count += 1
            else:
                print(f"Директория {path} не найдена, создаю новую...")
                os.makedirs(path, exist_ok=True)
        except Exception as e:
            print(f"Ошибка при доступе к директории {path}: {e}")
        return count


def print_students_table(students: List[Student], title: str = ""):
    """Функция для вывода таблицы студентов"""
    if title:
        print(f"\n{title}")
        print("=" * 80)

    if not students:
        print("Нет студентов для отображения")
        return

    print("№\tФИО\t\t\t\tEmail\t\t\t\tГруппа")
    print("-" * 80)
    for student in students:
        print(student)
    print("-" * 80)


def add_new_student_interactive(student_group: StudentGroup, csv_file: str):
    """Интерактивное добавление нового студента"""
    print("\n" + "=" * 80)
    print("ДОБАВЛЕНИЕ НОВОГО СТУДЕНТА")
    print("=" * 80)

    try:
        number = int(input("Введите номер студента: "))

        # Проверка на существующий номер
        if student_group.get_student(number):
            print(f"Ошибка: Студент с номером {number} уже существует!")
            return

        name = input("Введите ФИО студента: ")
        email = input("Введите Email студента: ")
        group = input("Введите группу студента: ")

        # Создание нового студента
        new_student = Student(number, name, email, group)

        # Добавление в коллекцию
        student_group.add_student(new_student)

        # Добавление в CSV файл
        student_group.add_student_to_csv(csv_file, new_student)

        print(f"\n✓ Студент успешно добавлен!")

    except ValueError as e:
        print(f"Ошибка ввода: {e}")
    except Exception as e:
        print(f"Ошибка: {e}")


def show_group_by_choice(student_group: StudentGroup):
    """Вывод студентов выбранной группы"""
    print("\n" + "=" * 80)
    print("ПРОСМОТР СТУДЕНТОВ ПО ГРУППЕ")
    print("=" * 80)

    # Получаем все группы
    all_groups = student_group.get_all_groups()

    if not all_groups:
        print("Нет доступных групп")
        return

    # Выводим список доступных групп
    print("\nДоступные группы:")
    for i, group in enumerate(sorted(all_groups), 1):
        print(f"  {i}. {group}")

    # Запрашиваем выбор группы
    print("\nВведите номер группы из списка")
    choice = input("\nВаш выбор: ").strip()
    selected_group = None

    # Проверяем, является ли выбор номером
    if choice.isdigit():
        idx = int(choice) - 1
        groups_list = sorted(all_groups)
        if 0 <= idx < len(groups_list):
            selected_group = groups_list[idx]
    else:
        # Ищем группу по названию
        for group in all_groups:
            if group.lower() == choice.lower():
                selected_group = group
                break

    if selected_group:
        students_in_group = student_group.get_students_by_group(selected_group)
        print_students_table(students_in_group, f"СТУДЕНТЫ ГРУППЫ: {selected_group}")
    else:
        print(f"Группа '{choice}' не найдена!")


def main():
    """Основная функция программы"""

    # Подсчёт файлов в директории
    dir_path = 'lab3dir'
    file_count = StudentGroup.get_directory_file_count(dir_path)
    print(f'Количество файлов в папке {dir_path}: {file_count}')

    # Работа с файлом data.csv
    student_group = StudentGroup()
    csv_file = "data.csv"

    # Загрузка студентов из CSV
    print("\nЗагрузка данных из файла data.csv...")
    for student in student_group.generate_students_from_csv(csv_file):
        student_group.add_student(student)

    # Вывод исходных данных
    all_students = list(student_group._students.values())
    print_students_table(all_students, "ИСХОДНЫЕ ДАННЫЕ ИЗ ФАЙЛА data.csv")

    # Сортировка по номеру
    sorted_by_number = student_group.sort_by_number()
    print_students_table(sorted_by_number, "СОРТИРОВКА ПО НОМЕРУ")

    # Сортировка по имени
    sorted_by_name = student_group.sort_by_name()
    print_students_table(sorted_by_name, "СОРТИРОВКА ПО ФИО")

    # Вывод студентов по выбранной группе
    show_group_by_choice(student_group)

    # Добавление новых студентов
    while True:
        print("\n" + "=" * 80)
        choice = input("Хотите добавить нового студента? (да/нет): ").lower()

        if choice == 'да' or choice == 'д' or choice == 'yes' or choice == 'y':
            add_new_student_interactive(student_group, csv_file)

            # Обновление вывода после добавления
            print_students_table(student_group.sort_by_number(), "ОБНОВЛЕННЫЙ СПИСОК СТУДЕНТОВ (СОРТИРОВКА ПО НОМЕРУ)")

            # Предлагаем посмотреть студентов другой группы
            show_again = input("\nХотите посмотреть студентов другой группы? (да/нет): ").lower()
            if show_again == 'да' or show_again == 'д' or show_again == 'yes' or show_again == 'y':
                show_group_by_choice(student_group)
        else:
            break



if __name__ == "__main__":
    main()