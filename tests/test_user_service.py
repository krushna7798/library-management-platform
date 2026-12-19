import pytest

from app.services.library_service import LibraryService
from database.db import db


@pytest.fixture(autouse=True)
def run_around_tests():
    db.reset()
    yield
    db.reset()


def test_add_user_success():
    user = LibraryService.add_user("U200", "Grace Hopper", "grace@navy.mil", "Faculty")
    assert user["user_id"] == "U200"
    assert user["name"] == "Grace Hopper"
    assert user["active_loans"] == 0


def test_add_duplicate_user_raises_error():
    with pytest.raises(ValueError, match="already exists"):
        LibraryService.add_user("U101", "Duplicate Alice", "alice2@edu.com")


def test_add_user_invalid_role_raises_error():
    with pytest.raises(ValueError, match="Invalid role"):
        LibraryService.add_user("U201", "Bad Role", "bad@edu.com", "Admin")


def test_delete_user_success():
    LibraryService.add_user("U202", "Temp Member", "temp@edu.com", "Student")
    assert LibraryService.delete_user("U202") is True
    assert LibraryService.get_user("U202") is None


def test_delete_user_with_loans_fails():
    LibraryService.borrow_book("U101", "B001")
    with pytest.raises(ValueError, match="with active book loans"):
        LibraryService.delete_user("U101")


def test_list_users_includes_seeds():
    users = LibraryService.list_users()
    assert len(users) >= 2
    assert any(u["user_id"] == "U101" for u in users)
