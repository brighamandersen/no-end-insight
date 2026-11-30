import os
from flask import (
    Flask,
    session,
    flash,
    render_template,
    request,
    abort,
    url_for,
    redirect,
)
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

PASSWORD_HASH_METHOD = "pbkdf2:sha256:600000"

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    os.path.abspath(os.path.dirname(__file__)), "app.db"
)

db = SQLAlchemy(app)

# Models


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  # Stores a hash
    bio = db.Column(db.String(300))
    insights = db.relationship(
        "Insight", backref="author", order_by="Insight.date.desc()"
    )


class Insight(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    title = db.Column(db.String(50), nullable=False)
    body = db.Column(db.Text, nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"))


# Create any missing tables (existing tables and their data are left alone)
with app.app_context():
    db.create_all()

# Utils


def hash_password(password):
    return generate_password_hash(password, method=PASSWORD_HASH_METHOD)


def get_auth_user_from_session():
    user_id = session.get("user_id")

    if not user_id:
        return None

    return User.query.get(user_id)


def get_own_insight_or_abort(insight_id):
    auth_user = get_auth_user_from_session()
    # Give a 401 unauthorized error if not signed in
    if not auth_user:
        abort(401)

    insight = Insight.query.get_or_404(insight_id)
    # Give a 403 forbidden error if it's someone else's insight
    if insight.author_id != auth_user.id:
        abort(403)

    return insight


# Routes


@app.route("/")
def index():
    auth_user = get_auth_user_from_session()

    # Go straight to feed if logged in
    if auth_user:
        all_insights = Insight.query.order_by(Insight.date.desc()).all()
        return render_template("feed.html", auth_user=auth_user, insights=all_insights)

    # Otherwise show login
    return render_template("login.html")


@app.route("/register")
def register():
    return render_template("register.html")


@app.route("/profile")
@app.route("/profile/<string:username>")
def profile(username=None):
    auth_user = get_auth_user_from_session()
    # Give a 401 unauthorized error if not signed in
    if not auth_user:
        abort(401)

    # Attempt to access specific profile if username provided (otherwise it'll go to the logged in user's profile)
    view_user = auth_user
    if username:
        # User whose profile you're attempting to view
        view_user = User.query.filter_by(username=username).first()
        # Give a 404 not found error if they try to access an unknown username
        if not view_user:
            abort(404)
    own_profile = auth_user.id == view_user.id

    return render_template(
        "profile.html",
        auth_user=auth_user,
        view_user=view_user,
        own_profile=own_profile,
    )


@app.route("/post")
def post():
    auth_user = get_auth_user_from_session()
    # Give a 401 unauthorized error if not signed in
    if not auth_user:
        abort(401)

    return render_template("post.html", auth_user=auth_user)


# Backend-only POST API Endpoints


@app.route("/api/login", methods=["POST"])
def api_login():
    username = request.form["username"]
    password = request.form["password"]

    matching_user = User.query.filter_by(username=username).first()

    if matching_user and check_password_hash(matching_user.password, password):
        session["user_id"] = matching_user.id
    else:
        flash("Invalid username or password. Try again.", "error")
    return redirect(url_for("index"))


@app.route("/api/register", methods=["POST"])
def api_register():
    username = request.form["username"]
    password = request.form["password"]
    confirm_password = request.form["passwordConfirm"]

    # Check if user already exists
    user_found = User.query.filter_by(username=username).first()
    if user_found:
        flash(f"The username {username} is already taken.", "error")
        return redirect(url_for("register"))

    # Check if passwords don't match
    if password != confirm_password:
        flash("Passwords do not match.", "error")
        return redirect(url_for("register"))

    # Check if password is too short
    if len(password) < 5:
        flash("Password too short.", "error")
        return redirect(url_for("register"))

    user = User(username=username, password=hash_password(password))
    db.session.add(user)
    db.session.commit()

    return api_login()


@app.route("/api/logout")
def api_logout():
    session["user_id"] = None  # Nullify user's session id
    return redirect(url_for("index"))


@app.route("/api/post", methods=["POST"])
def api_post():
    auth_user = get_auth_user_from_session()
    # Give a 401 unauthorized error if not signed in
    if not auth_user:
        abort(401)

    title = request.form["insight-title"]
    body = request.form["insight-body"]
    author = auth_user

    if title and body and author:
        insight = Insight(title=title, body=body, author_id=author.id)
        db.session.add(insight)
        db.session.commit()
    # Go back to home screen
    return redirect(url_for("index"))


@app.route("/api/update-bio", methods=["POST"])
def api_update_bio():
    auth_user = get_auth_user_from_session()
    # Give a 401 unauthorized error if not signed in
    if not auth_user:
        abort(401)

    new_bio = request.form.get("bio")

    if new_bio:
        auth_user.bio = new_bio
        db.session.commit()
        flash("Bio updated successfully", "success")
    else:
        flash("Invalid bio data", "error")

    # Refresh profile page
    return redirect(url_for("profile"))


@app.route("/api/update-insight/<int:insight_id>", methods=["POST"])
def api_update_insight(insight_id):
    insight = get_own_insight_or_abort(insight_id)

    title = request.form["insight-title"]
    body = request.form["insight-body"]

    if title and body:
        insight.title = title
        insight.body = body
        db.session.commit()
        flash("Insight updated successfully", "success")
    else:
        flash("Invalid insight data", "error")

    # Go back to the page they came from
    return redirect(request.referrer or url_for("index"))


@app.route("/api/delete-insight/<int:insight_id>", methods=["POST"])
def api_delete_insight(insight_id):
    insight = get_own_insight_or_abort(insight_id)

    db.session.delete(insight)
    db.session.commit()
    flash("Insight deleted successfully", "success")

    # Go back to the page they came from
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
