from datetime import datetime, timezone

from app.models.book import Book
from app.models.user import ROLE_QUOTAS, User
from database.db import db


class LibraryService:
    """Encapsulates enterprise business rules for the library system."""

    @staticmethod
    def add_user(user_id, name, email, role="Student"):
        user_id = (user_id or "").strip()
        name = (name or "").strip()
        email = (email or "").strip()
        role = (role or "Student").strip() or "Student"

        user = User(user_id=user_id, name=name, email=email, role=role)
        with db._lock:
            if user.user_id in db.users:
                raise ValueError(f"User with ID '{user.user_id}' already exists.")
            user_record = user.to_dict()
            db.users[user.user_id] = user_record
            return dict(user_record)

    @staticmethod
    def get_user(user_id):
        user = db.users.get(user_id)
        return dict(user) if user else None

    @staticmethod
    def list_users():
        with db._lock:
            return [dict(u) for u in db.users.values()]

    @staticmethod
    def delete_user(user_id):
        with db._lock:
            user = db.users.get(user_id)
            if not user:
                raise ValueError(f"User '{user_id}' not found.")
            if user["active_loans"] > 0:
                raise ValueError(
                    f"Cannot delete user '{user_id}' with active book loans."
                )
            del db.users[user_id]
            return True

    @staticmethod
    def add_book(book_id, title, author, isbn, total_copies=1):
        book_id = (book_id or "").strip()
        title = (title or "").strip()
        author = (author or "").strip()
        isbn = (isbn or "").strip()

        book = Book(
            book_id=book_id,
            title=title,
            author=author,
            isbn=isbn,
            total_copies=total_copies,
        )
        with db._lock:
            if book.book_id in db.books:
                raise ValueError(f"Book with ID '{book.book_id}' already exists.")
            book_record = book.to_dict()
            db.books[book.book_id] = book_record
            return dict(book_record)

    @staticmethod
    def get_book(book_id):
        book = db.books.get(book_id)
        return dict(book) if book else None

    @staticmethod
    def search_books(query=""):
        q = (query or "").lower().strip()
        with db._lock:
            if not q:
                return [dict(b) for b in db.books.values()]
            return [
                dict(b)
                for b in db.books.values()
                if q in b["title"].lower()
                or q in b["author"].lower()
                or q in b["isbn"].lower()
                or q in b["book_id"].lower()
            ]

    @staticmethod
    def borrow_book(user_id, book_id):
        user_id = (user_id or "").strip()
        book_id = (book_id or "").strip()

        with db._lock:
            user = db.users.get(user_id)
            if not user:
                raise ValueError(f"User '{user_id}' not registered.")
            book = db.books.get(book_id)
            if not book:
                raise ValueError(f"Book '{book_id}' not found in catalog.")

            # Enforce quota: Students can borrow max 3 books, Faculty max 5
            max_quota = ROLE_QUOTAS.get(user["role"], 3)
            if user["active_loans"] >= max_quota:
                raise ValueError(f"User loan quota exceeded (Max: {max_quota}).")
            if book["available_copies"] <= 0:
                raise ValueError(
                    f"Book '{book['title']}' is currently out of stock."
                )

            # Update inventory and record loan
            book["available_copies"] -= 1
            user["active_loans"] += 1
            loan_record = {
                "loan_id": f"L-{len(db.loans) + 1:04d}",
                "user_id": user_id,
                "book_id": book_id,
                "borrowed_at": datetime.now(timezone.utc).isoformat(),
                "status": "ACTIVE",
            }
            db.loans.append(loan_record)
            return dict(loan_record)

    @staticmethod
    def return_book(user_id, book_id):
        user_id = (user_id or "").strip()
        book_id = (book_id or "").strip()

        with db._lock:
            user = db.users.get(user_id)
            book = db.books.get(book_id)
            if not user or not book:
                raise ValueError("Invalid user or book ID.")

            active_loan = None
            for loan in db.loans:
                if (
                    loan["user_id"] == user_id
                    and loan["book_id"] == book_id
                    and loan["status"] == "ACTIVE"
                ):
                    active_loan = loan
                    break

            if not active_loan:
                raise ValueError(
                    f"No active loan found for user '{user_id}' and book '{book_id}'."
                )

            active_loan["status"] = "RETURNED"
            active_loan["returned_at"] = datetime.now(timezone.utc).isoformat()
            book["available_copies"] += 1
            user["active_loans"] -= 1
            return dict(active_loan)

    @staticmethod
    def list_loans(status=None):
        status_filter = (status or "").upper().strip()
        with db._lock:
            enriched = []
            for loan in reversed(db.loans):
                if status_filter and loan["status"] != status_filter:
                    continue
                user = db.users.get(loan["user_id"])
                book = db.books.get(loan["book_id"])
                item = dict(loan)
                item["user_name"] = user["name"] if user else loan["user_id"]
                item["book_title"] = book["title"] if book else loan["book_id"]
                enriched.append(item)
            return enriched

    @staticmethod
    def get_stats():
        with db._lock:
            total_books = len(db.books)
            total_copies = sum(b["total_copies"] for b in db.books.values())
            available_copies = sum(b["available_copies"] for b in db.books.values())
            total_users = len(db.users)
            active_loans = sum(1 for ln in db.loans if ln["status"] == "ACTIVE")
            returned_loans = sum(1 for ln in db.loans if ln["status"] == "RETURNED")
            return {
                "total_books": total_books,
                "total_copies": total_copies,
                "available_copies": available_copies,
                "checked_out_copies": total_copies - available_copies,
                "total_users": total_users,
                "active_loans": active_loans,
                "returned_loans": returned_loans,
                "total_loans": len(db.loans),
            }
