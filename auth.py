import hashlib
import hmac
import json
import os
import secrets

USERS_FILE = "users.json"
ADMIN_PASSWORD_ENV = "BREACHBOT_ADMIN_PASSWORD"

SCRYPT_N = 2 ** 14
SCRYPT_R = 8
SCRYPT_P = 1
SALT_BYTES = 16


def hash_password(password, salt):
    """Derive a scrypt hash of the password with the given salt."""
    return hashlib.scrypt(password.encode(), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P)


def make_user(password, role):
    """Build a user record with a random per-user salt."""
    salt = secrets.token_bytes(SALT_BYTES)
    return {
        "salt": salt.hex(),
        "hash": hash_password(password, salt).hex(),
        "role": role,
    }


def load_users(filepath=USERS_FILE):
    """Load users from the given JSON file."""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def init_users(filepath=USERS_FILE):
    """Create the admin user on first run. Raises RuntimeError if that is not possible."""
    if os.path.exists(filepath):
        users = load_users(filepath)
        if any("salt" not in u or "hash" not in u for u in users.values()):
            raise RuntimeError(
                f"{filepath} uses the old unsalted format. Delete it and restart "
                f"with {ADMIN_PASSWORD_ENV} set to create a new admin user."
            )
        return

    password = os.environ.get(ADMIN_PASSWORD_ENV)
    if not password:
        raise RuntimeError(
            f"No {filepath} found and {ADMIN_PASSWORD_ENV} is not set. "
            f"Set {ADMIN_PASSWORD_ENV} to the admin password you want and restart."
        )

    users = {"admin": make_user(password, "admin")}
    fd = os.open(filepath, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(users, f, indent=2)


def authenticate(username, password, filepath=USERS_FILE):
    """Authenticate the user based on username and password."""
    user = load_users(filepath).get(username)
    if not user or "salt" not in user or "hash" not in user:
        return False, None
    computed = hash_password(password, bytes.fromhex(user["salt"]))
    if hmac.compare_digest(computed, bytes.fromhex(user["hash"])):
        return True, user["role"]
    return False, None
