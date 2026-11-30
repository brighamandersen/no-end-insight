from flask import session, abort
from werkzeug.security import generate_password_hash
from models import User, Insight

PASSWORD_HASH_METHOD = "pbkdf2:sha256:600000"


def hash_password(password):
    return generate_password_hash(password, method=PASSWORD_HASH_METHOD)


def get_auth_user_from_session():
    user_id = session.get("user_id")

    if not user_id:
        return None

    return User.query.get(user_id)


def require_auth_user():
    """Return the signed-in user, or give a 401 unauthorized error."""
    auth_user = get_auth_user_from_session()
    if not auth_user:
        abort(401)
    return auth_user


def get_own_insight_or_abort(insight_id):
    auth_user = require_auth_user()

    insight = Insight.query.get_or_404(insight_id)
    # Give a 403 forbidden error if it's someone else's insight
    if insight.author_id != auth_user.id:
        abort(403)

    return insight
