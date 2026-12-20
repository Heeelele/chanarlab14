"""Check a synthetic user export. Header is line one."""
import csv
import re
import sys


def invalid_age(age: int) -> bool:
    return not (0 < age < 120)


def check(path):
    seen = {}
    issues = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != 20:
        issues.append(f"Мөрийн тоо {len(rows)}, хүлээлт 20")
    for n, row in enumerate(rows, 2):
        for key in ("name", "email", "age", "country", "role"):
            if not (row.get(key) or "").strip():
                issues.append(f"Мөр {n}: {key} хоосон")
        email = (row.get("email") or "").strip()
        if email:
            if not re.fullmatch(r"[^@\s,;]+@[^@\s.,;]+(?:\.[^@\s.,;]+)+", email):
                issues.append(f"Мөр {n}: email формат {email}")
            if email in seen:
                issues.append(f"Мөр {seen[email]}, {n}: {email} давхардсан")
            seen.setdefault(email, n)
        age = (row.get("age") or "").strip()
        if age and (not age.isdecimal() or invalid_age(int(age))):
            issues.append(f"Мөр {n}: age={age} буруу")
    for issue in issues:
        print(issue)
    print(f"Нийт {len(rows)} мөр, {len(issues)} асуудал")
    return issues


if __name__ == "__main__":
    sys.exit(bool(check(sys.argv[1])))
