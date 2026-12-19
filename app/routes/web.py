from flask import Blueprint, render_template

from app.services.library_service import LibraryService

web_bp = Blueprint("web", __name__)


@web_bp.route("/", methods=["GET"])
def dashboard():
    """Render the main Enterprise Smart Library web UI dashboard."""
    stats = LibraryService.get_stats()
    return render_template(
        "index.html",
        service_name="Enterprise Smart Library",
        version="1.0.0",
        initial_stats=stats,
    )
