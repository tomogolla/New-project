from pathlib import Path

from flask import Flask, jsonify, send_from_directory

try:
    from .content import PROFILE_DATA
except ImportError:
    from content import PROFILE_DATA


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

app = Flask(__name__, static_folder=str(FRONTEND_DIST), static_url_path="")


@app.get("/api/profile")
def get_profile():
    return jsonify(PROFILE_DATA)


@app.get("/")
def index():
    if (FRONTEND_DIST / "index.html").exists():
        return send_from_directory(FRONTEND_DIST, "index.html")

    return {
        "message": (
            "Frontend build not found yet. Run the Svelte frontend in dev mode "
            "or build it into frontend/dist."
        )
    }


@app.get("/<path:path>")
def spa(path: str):
    asset_path = FRONTEND_DIST / path
    if asset_path.exists():
        return send_from_directory(FRONTEND_DIST, path)

    if (FRONTEND_DIST / "index.html").exists():
        return send_from_directory(FRONTEND_DIST, "index.html")

    return {"message": "Frontend asset not found."}, 404


if __name__ == "__main__":
    app.run(debug=True)
