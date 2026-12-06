from datetime import date
from src.lab08.models import make_student, student_age, format_student, update_student
from src.lab08.serialize import students_from_json

def run(label, fn):
    try:
        print(f"{label}: {fn()!r}")
    except Exception as e:
        print(f"{label}: {type(e).__name__}: {e}")

print("=== 1. Создание и вывод ===")
s = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4.3)
print("format:", format_student(s))

print("\n=== 2. Возраст (день рождения завтра/сегодня) ===")
print("на 2026-05-14:", student_age(s, date(2026, 5, 14)))
print("на 2026-05-13:", student_age(s, date(2026, 5, 13)))

print("\n=== 3. Ошибки валидации ===")
run("неверная дата",  lambda: make_student("X", "2003-02-30", "G", 4))
run("gpa = 7",        lambda: make_student("X", "2007-01-01", "G", 7))
run("gpa = True",     lambda: make_student("X", "2007-01-01", "G", True))

print("\n=== 4. Обновление (update_student) ===")
s2 = update_student(s, gpa=4.8)
print(f"старый gpa: {s['gpa']}, новый gpa: {s2['gpa']}")

print("\n=== 5. Чтение битого JSON (strict и skip) ===")
print("--- strict (должен упасть) ---")
run("strict", lambda: students_from_json("data/lab08/students_bad.json"))

print("--- skip (должен пропустить битые) ---")
kept = students_from_json("data/lab08/students_bad.json", strict=False)
print(f"Успешно прочитано записей: {len(kept)}")