from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


# ---------- сообщения: тип → TypeError, значение → ValueError ----------

def _check_str(name: str, value) -> str:
    if type(value) is not str:                              # лекция 10: type, а не isinstance
        raise TypeError(f"{name}: ожидалась строка, получено {value!r}")
    v = value.strip()
    if not v:
        raise ValueError(f"{name}: пустая строка")
    return v


def _check_birthdate(value) -> str:
    if type(value) is not str:
        raise TypeError(f"birthdate: ожидалась строка YYYY-MM-DD, получено {value!r}")
    if len(value) != 10 or value[4] != "-" or value[7] != "-" \
            or not (value[:4].isdigit() and value[5:7].isdigit() and value[8:].isdigit()):
        raise ValueError(
            f"birthdate: ожидался формат YYYY-MM-DD, получено {value!r}")
    try:
        d = date.fromisoformat(value)
    except ValueError as e:
        raise ValueError(f"birthdate: некорректная дата {value!r} ({e})") from None
    if d > date.today():
        raise ValueError(f"birthdate: дата {value!r} в будущем")
    return value


def _check_gpa(value) -> float:
    if type(value) not in (int, float):
        raise TypeError(f"gpa: ожидалось число, получено {value!r}")
    v = float(value)
    if not (0.0 <= v <= 5.0):                               # не not(x<0 or x>5)
        raise ValueError(f"gpa: ожидалось 0..5, получено {value!r}")
    return v


# ---------- конструктор ----------

def make_student(fio, birthdate, group, gpa) -> dict:
    """Собрать запись Student с проверкой каждого поля."""
    return {
        "fio": _check_str("fio", fio),
        "birthdate": _check_birthdate(birthdate),
        "group": _check_str("group", group),
        "gpa": _check_gpa(gpa),
    }


# ---------- валидация готовой записи ----------

def validate_student(rec: dict) -> None:
    """Проверить готовый словарь: набор ключей и значения."""
    if type(rec) is not dict:
        raise TypeError(f"запись: ожидался dict, получено {rec!r}")

    keys, expected = set(rec), set(STUDENT_FIELDS)
    if keys != expected:
        missing, extra = expected - keys, keys - expected
        parts = []
        if missing: parts.append(f"отсутствуют {sorted(missing)}")
        if extra:   parts.append(f"лишние {sorted(extra)}")
        raise ValueError("неверный набор ключей: " + "; ".join(parts))

    _check_str("fio", rec["fio"])
    _check_birthdate(rec["birthdate"])
    _check_str("group", rec["group"])
    _check_gpa(rec["gpa"])


# ---------- возраст ----------

def student_age(rec: dict, today: date | None = None) -> int:
    today = today or date.today()
    b = date.fromisoformat(rec["birthdate"])
    years = today.year - b.year
    if (today.month, today.day) < (b.month, b.day):
        years -= 1
    return years


# ---------- форматирование ----------

def _initials(fio: str) -> str:
    parts = fio.split()
    if len(parts) < 2:
        return fio
    return f"{parts[0]} " + "".join(p[0] + "." for p in parts[1:] if p)


def format_student(rec: dict) -> str:
    validate_student(rec)
    return f"{_initials(rec['fio'])} ({rec['group']}), " \
           f"{student_age(rec)} лет, GPA {rec['gpa']:.2f}"


# ---------- сериализация на уровне записи ----------

def student_to_dict(rec: dict) -> dict:
    """Копия записи (не тот же объект) для сериализации."""
    validate_student(rec)
    return {k: rec[k] for k in STUDENT_FIELDS}



def student_from_dict(d: dict) -> dict:
    """Десериализация: ровно нужные ключи → gpa как float → validate."""
    if type(d) is not dict:
        raise TypeError(f"student_from_dict: ожидался dict, получено {d!r}")

    missing = [k for k in STUDENT_FIELDS if k not in d]
    if missing:
        raise ValueError(f"student_from_dict: отсутствуют ключи {missing}")

    rec = {k: d[k] for k in STUDENT_FIELDS}

    try:
        rec["gpa"] = float(rec["gpa"])
    except (ValueError, TypeError):
        raise ValueError(f"gpa: ожидалось число, получено {rec['gpa']!r}")

    validate_student(rec)
    return rec



# ---------- ★ update_student ----------

def update_student(rec: dict, **fields) -> dict:
    """Новая запись с изменёнными полями. Исходная не меняется."""
    validate_student(rec)
    unknown = [k for k in fields if k not in STUDENT_FIELDS]
    if unknown:
        raise KeyError(f"update_student: неизвестные поля {unknown}")
    new_rec = {k: rec[k] for k in STUDENT_FIELDS}
    new_rec.update(fields)
    validate_student(new_rec)
    new_rec["gpa"] = float(new_rec["gpa"])
    return new_rec