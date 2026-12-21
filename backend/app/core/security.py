
import hashlib
import secrets
import hmac
import base64
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv


# Password hashing configuration
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
KEY_LENGTH = 64


def hash_password(password: str) -> str:
    # Generate a unique random salt
    salt = secrets.token_bytes(16)

    # Generate password hash using scrypt
    hashed = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=KEY_LENGTH
    )

    # Encode salt and hash
    salt_encoded = base64.urlsafe_b64encode(salt).decode("utf-8")
    hash_encoded = base64.urlsafe_b64encode(hashed).decode("utf-8")

    # Store algorithm and configuration with hash
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt_encoded}${hash_encoded}"


def verify_password(plain_password: str, stored_password: str) -> bool:
    try:
        # Extract stored password information
        algorithm, n, r, p, salt_encoded, hash_encoded = stored_password.split("$")

        if algorithm != "scrypt":
            return False

        # Decode salt and original hash
        salt = base64.urlsafe_b64decode(salt_encoded)
        original_hash = base64.urlsafe_b64decode(hash_encoded)

        # Hash the entered password using the same configuration
        new_hash = hashlib.scrypt(
            plain_password.encode("utf-8"),
            salt=salt,
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(original_hash)
        )

        # Compare hashes securely
        return hmac.compare_digest(original_hash, new_hash)

    except (ValueError, TypeError):
        return False


# ==============================
# JWT CONFIGURATION
# ==============================

load_dotenv()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


def get_jwt_secret() -> str:
    if not JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY is not configured")

    return JWT_SECRET_KEY


# ==============================
# JWT TOKEN GENERATION
# ==============================

def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
) -> str:

    payload = data.copy()

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

    expire = datetime.now(timezone.utc) + expires_delta

    payload.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    })

    token = jwt.encode(
        payload,
        get_jwt_secret(),
        algorithm=JWT_ALGORITHM
    )

    return token


# ==============================
# JWT TOKEN VALIDATION
# ==============================

def decode_access_token(token: str) -> dict | None:

    try:
        payload = jwt.decode(
            token,
            get_jwt_secret(),
            algorithms=[JWT_ALGORITHM]
        )

        return payload

    except jwt.InvalidTokenError:
        return None
