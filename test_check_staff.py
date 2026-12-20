"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest
import check_staff as staff
from check_staff import check_uniqueness


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_id_conflict():
    assert check_uniqueness(rows_of(row(), row(firstname="Өлзий"))) == [(3, "U2")]


def test_same_person_changed_room():
    assert not check_uniqueness(rows_of(row(), row(room="311")))


@pytest.mark.parametrize("value", ["", " ", "-", "0", "мэдээлэл байхгvй"])
def test_missing(value):
    rows = rows_of(row(email=value))
    assert staff.check_completeness(rows) == [(2, "C1 email")]
    assert not staff.check_validity(rows)


def test_optional():
    assert not staff.check_completeness(rows_of(row(room="", ext_phone="")))


@pytest.mark.parametrize("field,value,code", [
    ("staff_id", "S1234", "V1"), ("email", "a@b.mn,c@d.mn", "V2"),
    ("email", "a@b", "V2"), ("ext_phone", "123", "V3"),
    ("room", "321a", "V4"), ("hire_date", "2026-09-02", "V5"),
    ("hire_date", "2025-02-29", "V5"), ("updated_at", "2024-9-1", "V6"),
])
def test_format(field, value, code):
    assert staff.check_validity(rows_of(row(**{field: value}))) == [(2, code)]


def test_valid_boundary():
    assert not staff.check_validity(rows_of(row(room="321а", ext_phone="0123", hire_date="2026-09-01")))


@pytest.mark.parametrize("field,value", [
    ("firstname", "Бoлд"), ("lastname", " Бат"), ("job_title", "багш"), ("education", "MSc")
])
def test_spelling(field, value):
    assert staff.check_consistency(rows_of(row(**{field: value})))


def test_hyphen():
    assert not staff.check_consistency(rows_of(row(firstname="Өлзий-Үүр")))


def test_reference():
    assert staff.check_accuracy(rows_of(row(), row(unit_id="U02")), {"U01": "Өөр"}) == [(2, "A2"), (3, "A1")]


def test_matching():
    assert not staff.check_accuracy(rows_of(row()), {"U01": row()["unit_name"]})


def test_stale():
    assert staff.check_timeliness(rows_of(row(updated_at="2024-08-31"))) == [(2, "T1")]


def test_cutoff():
    assert not staff.check_timeliness(rows_of(row(updated_at="2024-09-01")))


def test_singleton():
    assert staff.k_anonymity(rows_of(row(), row(firstname="Од"), row(unit_id="U02"))) == [4]

