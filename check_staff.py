#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


JOBS = set("Профессор|Дэд профессор|Ахлах багш|Багш|Туслах багш|Мэргэжилтэн|Ахлах мэргэжилтэн|Нягтлан бодогч|Номын санч|Инженер|Менежер".split("|"))
DEGREES = {"Бакалавр", "Магистр", "Доктор"}
OPTIONAL = {"room", "ext_phone"}


def missing(value):
    return value.strip().lower().replace("v", "ү") in {"", "-", "0", "мэдээлэл байхгүй"}


def check_uniqueness(rows):
    seen, owners, found = set(), {}, []
    for n, r in rows:
        key = tuple(sorted(r.items()))
        sid = r["staff_id"]
        person = r["lastname"], r["firstname"]
        if key in seen:
            found.append((n, "U1"))
        elif not any(map(missing, (sid, *person))) and owners.setdefault(sid, person) != person:
            found.append((n, "U2"))
        seen.add(key)
    return found


def check_completeness(rows):
    return [(n, "C1 " + k) for n, r in rows for k, v in r.items()
            if missing(v) and (k not in OPTIONAL or v.strip())]


def parse_date(value):
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None


def check_validity(rows):
    patterns = {
        "staff_id": ("V1", r"S[0-9]{5}"),
        "email": ("V2", r"[^@\s,;]+@[^@\s.,;]+(?:\.[^@\s.,;]+)+"),
        "ext_phone": ("V3", r"[0-9]{4}"),
        "room": ("V4", r"[0-9]{3}[а-яёөү]?"),
    }
    found = []
    for n, r in rows:
        for field, (code, pattern) in patterns.items():
            if not missing(r[field]) and not re.fullmatch(pattern, r[field]):
                found.append((n, code))
        for field, code in (("hire_date", "V5"), ("updated_at", "V6")):
            if not missing(r[field]):
                day = parse_date(r[field])
                if day is None or (field == "hire_date" and day > AS_OF):
                    found.append((n, code))
    return found


def check_consistency(rows):
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            if not missing(r[field]) and not re.fullmatch(r"[А-Яа-яЁёӨөҮү-]+", r[field]):
                found.append((n, "S1 " + field))
        for field, code, allowed in (("job_title", "S2", JOBS), ("education", "S3", DEGREES)):
            if not missing(r[field]) and r[field] not in allowed:
                found.append((n, code))
    return found


def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if missing(uid):
            continue
        if uid not in units:
            found.append((n, "A1"))
        elif not missing(name) and name != units[uid]:
            found.append((n, "A2"))
    return found


def check_timeliness(rows):
    return [(n, "T1") for n, r in rows
            if (day := parse_date(r["updated_at"])) and day < date(2024, 9, 1)]


def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    keys = [(n, tuple(r[field] for field in qi)) for n, r in rows]
    counts = Counter(key for n, key in keys)
    return [n for n, key in keys if counts[key] == 1]



DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
