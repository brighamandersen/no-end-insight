"""One-time migration: hash any passwords still stored in plain text.

Stop the app and back up app.db before running. Safe to run more than once,
since passwords that are already hashed get skipped.
"""
import re

from app import app, db, User, hash_password

HASH_PATTERN = re.compile(r"pbkdf2:sha256:\d+\$[A-Za-z0-9]+\$[0-9a-f]{64}")


def main():
    with app.app_context():
        users = User.query.all()
        plain_text_users = [
            user for user in users if not HASH_PATTERN.fullmatch(user.password)
        ]

        for user in plain_text_users:
            user.password = hash_password(user.password)
        db.session.commit()
        db.session.remove()

        # Rewrite the database file so old passwords don't linger in unused space
        with db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            conn.exec_driver_sql("VACUUM")
            conn.exec_driver_sql("PRAGMA wal_checkpoint(TRUNCATE)")

        skipped = len(users) - len(plain_text_users)
        print(f"Hashed {len(plain_text_users)} password(s), skipped {skipped} already hashed.")


if __name__ == "__main__":
    main()
