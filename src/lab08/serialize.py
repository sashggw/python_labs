import argparse
import csv
import json
import sys

from .models import (
    STUDENT_FIELDS,
    student_to_dict,
    student_from_dict,
    format_student,
)


# ---------- JSON ----------

def students_to_json(students: list[dict], path: str) -> None:
    data = [student_to_dict(s) for s in students]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path: str, strict: bool = True) -> list[dict]:
    """
    strict=True  — первая ошибка → ValueError с номером записи и причиной.
    strict=False — skip: битые пропускаются, в конце — сводка в stderr.
    """
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    if type(raw) is not list:
        raise ValueError("students_from_json: ожидался JSON-массив")

    result, skipped = [], []
    for i, item in enumerate(raw):
        try:
            result.append(student_from_dict(item))
        except (TypeError, ValueError) as e:
            if strict:
                raise type(e)(f"запись №{i}: {e}") from None
            skipped.append((i, str(e)))

    if skipped:
        print(f"[skip] пропущено {len(skipped)} из {len(raw)}", file=sys.stderr)
        for i, msg in skipped:
            print(f"  - запись №{i}: {msg}", file=sys.stderr)
    return result


# ---------- ★ CSV ----------

def students_from_csv(path: str) -> list[dict]:
    """CSV (fio,birthdate,group,gpa). gpa приходит строкой —
    приведение к float делает student_from_dict (граница доверия)."""
    result = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            try:
                result.append(student_from_dict(row))
            except (TypeError, ValueError) as e:
                raise type(e)(f"CSV строка {i}: {e}") from None
    return result


# ---------- CLI ----------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lab08", description="Student records")
    sub = p.add_subparsers(dest="cmd", required=True)

    show = sub.add_parser("show", help="прочитать JSON и напечатать записи")
    show.add_argument("path")
    show.add_argument("--strict", action="store_true",
                      help="падать на первой битой записи (по умолчанию — skip)")
    show.add_argument("--fmt", choices=["pretty", "json"], default="pretty")

    conv = sub.add_parser("convert", help="JSON → JSON с нормализацией (gpa → float)")
    conv.add_argument("src"); conv.add_argument("dst")

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)          # None → sys.argv
    try:
        if args.cmd == "show":
            records = students_from_json(args.path, strict=args.strict)
            if args.fmt == "json":
                print(json.dumps(records, ensure_ascii=False, indent=2))
            else:
                for r in records:
                    print(format_student(r))
        elif args.cmd == "convert":
            records = students_from_json(args.src, strict=True)
            students_to_json(records, args.dst)
            print(f"OK: {len(records)} → {args.dst}", file=sys.stderr)
        return 0
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())