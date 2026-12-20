"""Recheck lab outcomes using separate oracles. Run from the repository root."""
import csv
import itertools
import re
import sqlite3
import tempfile
from pathlib import Path

import check_data
import check_staff
import validators


def check_emails():
    count = 0
    for length in range(8):
        for chars in itertools.product("a@.", repeat=length):
            email = "".join(chars)
            expected = bool(re.fullmatch(r"[^@]+@(?!test\.com$)[^@]*\.[^@]*", email))
            assert validators.is_valid_email(email) == expected, email
            count += 1
    assert not validators.is_valid_email("user@test.com")
    assert validators.is_valid_email("user@sub.test.com")
    print("Email combinations checked:", count, "+ 2 domain cases")


def check_age():
    with open("users.csv", encoding="utf-8", newline="") as source:
        rows = list(csv.reader(source))
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "boundary.csv"
        for value, errors in [("-1", 1), ("0", 1), ("1", 0), ("119", 0),
                              ("120", 1), ("121", 1), ("abc", 1), ("", 1)]:
            rows[1][2] = value
            with path.open("w", encoding="utf-8", newline="") as file:
                csv.writer(file).writerows(rows)
            print("age =", repr(value))
            issues = check_data.check(path)
            assert len(issues) == errors and all("age" in x for x in issues), issues


def check_staff_sql():
    with open("staff.csv", encoding="utf-8", newline="") as file:
        data = list(csv.DictReader(file))
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE staff(line INTEGER, unit TEXT, title TEXT, degree TEXT, updated TEXT)")
    db.executemany("INSERT INTO staff VALUES (?, ?, ?, ?, ?)", (
        (i, r["unit_id"], r["job_title"], r["education"], r["updated_at"])
        for i, r in enumerate(data, 2)))
    singletons = [x for x, in db.execute("""
        SELECT min(line) FROM staff GROUP BY unit, title, degree
        HAVING count(*) = 1 ORDER BY min(line)
    """)]
    stale = [x for x, in db.execute("""
        SELECT line FROM staff WHERE date(updated) < date('2026-09-01', '-2 years')
        ORDER BY line
    """)]
    db.close()
    rows = check_staff.load("staff.csv")
    assert singletons == check_staff.k_anonymity(rows)
    assert stale == [i for i, _ in check_staff.check_timeliness(rows)]
    print("SQL k=1:", len(singletons), singletons)
    print("SQL stale:", len(stale), stale)


if __name__ == "__main__":
    check_emails()
    check_age()
    check_staff_sql()
    print("Independent checks passed")
