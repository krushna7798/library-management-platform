import pytest

from app.services.library_service import LibraryService
from database.db import db


@pytest.fixture(autouse=True)
def run_around_tests():
    db.reset()
    yield
    db.reset()


def test_add_book_success():
    book = LibraryService.add_book(
        "B010", "Kubernetes Up & Running", "Kelsey Hightower", "978-1492046530", 4
    )
    assert book["book_id"] == "B010"
    assert book["total_copies"] == 4
    assert book["available_copies"] == 4


def test_add_duplicate_book_raises_error():
    with pytest.raises(ValueError, match="already exists"):
        LibraryService.add_book("B001", "Duplicate", "Author", "000-0000000000", 2)


def test_add_book_invalid_copies_raises_error():
    with pytest.raises(ValueError, match="at least 1"):
        LibraryService.add_book("B011", "Zero Copies", "Author", "111-1111111111", 0)


def test_add_book_missing_fields_raises_error():
    with pytest.raises(ValueError, match="mandatory"):
        LibraryService.add_book("", "No ID", "Author", "222-2222222222", 1)


def test_get_book_and_search():
    assert LibraryService.get_book("B001")["title"] == "Cloud Native DevOps Architecture"
    assert LibraryService.get_book("NON_EXISTENT") is None

    by_title = LibraryService.search_books("continuous")
    assert len(by_title) == 1
    assert by_title[0]["book_id"] == "B002"

    by_isbn = LibraryService.search_books("978-0134685991")
    assert len(by_isbn) == 1
    assert by_isbn[0]["book_id"] == "B001"

    all_books = LibraryService.search_books("")
    assert len(all_books) >= 2
