# ЛР8 — Модель данных без классов: запись Student

## 1. Структура записи

`STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")`

| Поле      | Тип   | Ограничения                                       |
|-----------|-------|---------------------------------------------------|
| fio       | str   | непустая после strip()                            |
| birthdate | str   | YYYY-MM-DD, реально существующая, не в будущем    |
| group     | str   | непустая после strip()                            |
| gpa       | float | 0 ≤ gpa ≤ 5; int приводится к float               |

## 2. Логика функций (`models.py`)

- `make_student(...)` — конструктор: проверяет каждое поле и возвращает словарь.
- `validate_student(rec)` — проверяет **набор ключей** (ровно `STUDENT_FIELDS`) и значения. Ошибки типа — `TypeError`, ошибки значения — `ValueError`.
- `student_age(rec, today=None)` — полных лет на дату. Учитывает, наступил ли день рождения в этом году.
- `format_student(rec)` — выводит `Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30`.
- `student_to_dict(rec)` — возвращает **копию** записи.
- `student_from_dict(d)` — берёт нужные ключи, приводит `gpa` к float, валидирует.
- `update_student(rec, **fields)` — возвращает новую запись (исходная не меняется). Неизвестный ключ → `KeyError`.

## 3. Приведение типов и ловушки

- `bool` — подкласс `int`, поэтому `True` может пройти как `1`. Для `gpa` используем `type(value) in (int, float)`.
- `float("nan")` отсекается прямым сравнением `0.0 <= v <= 5.0`.
- `date.fromisoformat` принимает `"20261109"`, поэтому проверяем строгую форму `YYYY-MM-DD` до вызова.
- Из CSV всё приходит строками, `gpa` приводится к float в `student_from_dict`.

## 4. Сериализация и CLI (`serialize.py`)

- `students_to_json(students, path)` — сохраняет в JSON-массив.
- `students_from_json(path, strict=True)` — читает и валидирует записи. 
- `students_from_csv(path)` — читает CSV.
- **CLI:** подкоманды `show`, `convert`, `from-csv` через `argparse`.

---

## 5. Примеры работы и скриншоты

### Скриншот 1. Работа функций модели (скрипт `check.py`)
Демонстрация создания записи, расчета возраста, обновления без мутации и отлова ошибок (`gpa=True`, неверная дата).

![Пример работы](https://github.com/sashggw/python_labs/blob/main/image/lab08/lab08_5.png)

