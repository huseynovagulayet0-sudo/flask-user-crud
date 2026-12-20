
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    role = db.Column(db.String(50), default="student")


def user_to_dict(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "age": user.age,
        "role": user.role
    }


def valid_age(data):
    age = data.get("age")
    return age is None or (type(age) is int and age > 0)


@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    if not valid_age(data):
        return jsonify({"error": "Age must be a positive integer"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 409

    user = User(
        name=name,
        email=email,
        age=data.get("age"),
        role=data.get("role", "student")
    )

    db.session.add(user)
    db.session.commit()

    return jsonify(user_to_dict(user)), 201


@app.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()
    return jsonify([user_to_dict(user) for user in users]), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({"error": "User not found"}), 404

    return jsonify(user_to_dict(user)), 200


@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(silent=True) or {}

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    if not valid_age(data):
        return jsonify({"error": "Age must be a positive integer"}), 400

    existing = User.query.filter_by(email=email).first()

    if existing and existing.id != user_id:
        return jsonify({"error": "Email already exists"}), 409

    user.name = name
    user.email = email

    if "age" in data:
        user.age = data["age"]

    if "role" in data:
        user.role = data["role"]

    db.session.commit()

    return jsonify({
        "message": "User updated successfully",
        "user": user_to_dict(user)
    }), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({"error": "User not found"}), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "User deleted successfully"}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
