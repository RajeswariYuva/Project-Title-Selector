from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import uuid
from datetime import datetime

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

# ====== Data storage (for now in memory, could be replaced with DB) ======
users = [
    {"name": "System Admin", "email": "admin@college.edu", "password": "admin123", "type": "admin"},
    {"name": "U Janardhan", "email": "Asac2025@gamil.com", "password": "As@cit@123", "type": "admin"}
]
projects = []  # load from file or keep hardcoded if desired
registrations = []
taken_projects = set()


# ====== Routes ======

@app.route("/")
def home():
    return render_template("project.html")


@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    if any(u["email"] == data["email"] for u in users):
        return jsonify({"success": False, "message": "User with this email already exists"}), 400

    users.append({
        "name": data["name"],
        "email": data["email"],
        "password": data["password"],
        "type": "student"
    })
    return jsonify({"success": True})


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    user = next((u for u in users if u["email"] == data["email"] and u["password"] == data["password"]), None)
    if not user:
        return jsonify({"success": False, "message": "Invalid email or password"}), 401
    return jsonify({"success": True, "user": user})


@app.route("/projects", methods=["GET"])
def get_projects():
    return jsonify({
        "projects": [
            {
                **proj,
                "status": "Taken" if proj["title"] in taken_projects else "Available"
            }
            for proj in projects
        ]
    })


@app.route("/register_project", methods=["POST"])
def register_project():
    data = request.json
    title = data["projectTitle"]

    if title in taken_projects:
        return jsonify({"success": False, "message": "Project already taken"}), 400

    reg_id = str(uuid.uuid4())
    registration = {
        "id": reg_id,
        "projectTitle": title,
        "members": data["members"],
        "registeredBy": data["registeredBy"],
        "registrationDate": datetime.utcnow().isoformat()
    }
    registrations.append(registration)
    taken_projects.add(title)
    return jsonify({"success": True, "registration": registration})


@app.route("/registrations", methods=["GET"])
def get_registrations():
    return jsonify({"registrations": registrations})


# ====== Static file serving if needed ======
@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)


if __name__ == "__main__":
    app.run(debug=True)
