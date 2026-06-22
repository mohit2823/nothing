"""
auth.py
-------
Handles administrator authentication using SHA-256
password hashing.
"""

import hashlib


def hash_password(plain_password):
    """
    Return the SHA-256 hex digest of a plain-text
    password.
    """
    return hashlib.sha256(
        plain_password.encode()
    ).hexdigest()


def verify_login(db, username, plain_password):
    """
    Check the supplied credentials against the ADMIN
    table. Returns True if the username exists and the
    password hash matches.
    """
    row = db.fetchone(
        "SELECT password_hash FROM ADMIN "
        "WHERE username = ?",
        (username,),
    )
    if row is None:
        return False
    expected = hash_password(plain_password)
    return row["password_hash"] == expected


def change_password(db, username, new_password):
    """
    Update the stored password hash for a given admin
    username.
    """
    new_hash = hash_password(new_password)
    db.execute(
        "UPDATE ADMIN SET password_hash = ? "
        "WHERE username = ?",
        (new_hash, username),
    )
