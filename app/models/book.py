from dataclasses import dataclass


@dataclass
class Book:
    """Book entity with schema validation for the library catalog."""

    book_id: str
    title: str
    author: str
    isbn: str
    total_copies: int = 1
    available_copies: int | None = None

    def __post_init__(self):
        if not self.book_id or not self.title or not self.author or not self.isbn:
            raise ValueError(
                "All book fields (book_id, title, author, isbn) are mandatory."
            )
        if not isinstance(self.total_copies, int) or isinstance(self.total_copies, bool):
            raise ValueError("Total copies must be an integer.")
        if self.total_copies < 1:
            raise ValueError("Total copies must be at least 1.")
        if self.available_copies is None:
            self.available_copies = self.total_copies

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
        }
