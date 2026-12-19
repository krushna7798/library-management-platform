from flask import Blueprint, jsonify, request

from app.services.library_service import LibraryService

api_bp = Blueprint("api", __name__)


@api_bp.route("/health", methods=["GET"])
def healthcheck():
    """Liveness and readiness endpoint for Kubernetes & Docker healthchecks."""
    return (
        jsonify(
            {
                "status": "UP",
                "service": "Enterprise Smart Library Management Platform",
                "version": "1.0.0",
            }
        ),
        200,
    )


@api_bp.route("/stats", methods=["GET"])
def get_stats():
    """Aggregated summary statistics for the web dashboard."""
    return jsonify(LibraryService.get_stats()), 200


@api_bp.route("/users", methods=["GET"])
def list_users():
    users = LibraryService.list_users()
    return jsonify({"count": len(users), "users": users}), 200


@api_bp.route("/users", methods=["POST"])
def register_user():
    data = request.get_json(silent=True) or {}
    try:
        user = LibraryService.add_user(
            user_id=data.get("user_id"),
            name=data.get("name"),
            email=data.get("email"),
            role=data.get("role", "Student"),
        )
        return (
            jsonify({"message": "User registered successfully", "user": user}),
            201,
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@api_bp.route("/users/<user_id>", methods=["GET"])
def get_user(user_id):
    user = LibraryService.get_user(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user), 200


@api_bp.route("/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    try:
        LibraryService.delete_user(user_id)
        return jsonify({"message": "User deleted successfully"}), 200
    except ValueError as e:
        msg = str(e)
        status_code = 404 if "not found" in msg else 400
        return jsonify({"error": msg}), status_code


@api_bp.route("/books", methods=["GET"])
def list_books():
    q = request.args.get("q", "")
    books = LibraryService.search_books(q)
    return jsonify({"count": len(books), "books": books}), 200


@api_bp.route("/books", methods=["POST"])
def add_book():
    data = request.get_json(silent=True) or {}
    try:
        raw_copies = data.get("total_copies", 1)
        if isinstance(raw_copies, bool):
            raise ValueError("Total copies must be a valid integer.")
        total_copies = int(raw_copies)
        book = LibraryService.add_book(
            book_id=data.get("book_id"),
            title=data.get("title"),
            author=data.get("author"),
            isbn=data.get("isbn"),
            total_copies=total_copies,
        )
        return jsonify({"message": "Book added successfully", "book": book}), 201
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400


@api_bp.route("/loans", methods=["GET"])
def list_loans():
    status = request.args.get("status", "")
    loans = LibraryService.list_loans(status=status or None)
    return jsonify({"count": len(loans), "loans": loans}), 200


@api_bp.route("/borrow", methods=["POST"])
def borrow_book():
    data = request.get_json(silent=True) or {}
    try:
        loan = LibraryService.borrow_book(
            user_id=data.get("user_id"),
            book_id=data.get("book_id"),
        )
        return (
            jsonify({"message": "Book checked out successfully", "loan": loan}),
            200,
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@api_bp.route("/return", methods=["POST"])
def return_book():
    data = request.get_json(silent=True) or {}
    try:
        loan = LibraryService.return_book(
            user_id=data.get("user_id"),
            book_id=data.get("book_id"),
        )
        return (
            jsonify({"message": "Book returned successfully", "loan": loan}),
            200,
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
