import sqlite3
from contextlib import closing


def print_students(connection):
    students = connection.execute(
        "SELECT id, full_name FROM students ORDER BY id"
    ).fetchall()

    for student_id, full_name in students:
        print(f"{student_id} — {full_name}")


def main():
    with closing(sqlite3.connect("lab7_sqlite.db")) as connection:
        with connection:
            # Среднее задание 1. Создание БД и таблицы.
            connection.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY,
                    full_name TEXT NOT NULL
                )
            """)

            # Данные для демонстрации выборки и удаления.
            connection.executemany(
                "INSERT OR IGNORE INTO students (id, full_name) VALUES (?, ?)",
                [
                    (101, "Анна Иванова"),
                    (102, "Павел Петров"),
                ],
            )

            # Среднее задание 3. Выборка записей.
            print("До удаления:")
            print_students(connection)

            # Среднее задание 5. Удаление записи по первичному ключу.
            deleted_student_id = 102
            result = connection.execute(
                "DELETE FROM students WHERE id = ?",
                (deleted_student_id,),
            )
            print(f"\nУдалено записей: {result.rowcount}")

            print("\nПосле удаления:")
            print_students(connection)


if __name__ == "__main__":
    main()
