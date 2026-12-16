
import os
import logging

from datetime import datetime, timedelta, timezone

import jwt

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel


# ============================================================
# 1. SECURITY LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )
)

logger = logging.getLogger("sentinel.security")


# ============================================================
# 2. JWT CONFIGURATION
# ============================================================

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY environment variable is missing"
    )

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 30


# ============================================================
# 3. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Sentinel Bank API",
    description="Educational Cybersecurity Laboratory",
    version="2.1.0"
)

security = HTTPBearer()


# ============================================================
# 4. DEMO DATABASE
# ============================================================

# Demonstration credentials only.
# Plaintext passwords are NOT suitable for production.

users = {
    101: {
        "username": "pavel",
        "password": "pavel123"
    },
    102: {
        "username": "andrii",
        "password": "andrii123"
    }
}


accounts = {
    5001: {
        "account_id": 5001,
        "owner_id": 101,
        "owner": "Pavel",
        "balance": 25000,
        "currency": "UAH"
    },
    5002: {
        "account_id": 5002,
        "owner_id": 102,
        "owner": "Andrii",
        "balance": 87000,
        "currency": "UAH"
    }
}


# ============================================================
# 5. REQUEST MODELS
# ============================================================

class LoginRequest(BaseModel):
    username: str
    password: str


# ============================================================
# 6. JWT TOKEN GENERATION
# ============================================================

def create_access_token(user_id: int) -> str:

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=JWT_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expires_at
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token


# ============================================================
# 7. JWT AUTHENTICATION
# ============================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:

    token = credentials.credentials

    try:

        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        user_id = int(payload["sub"])

    except jwt.ExpiredSignatureError:

        logger.warning(
            "event=token_expired"
        )

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):

        logger.warning(
            "event=token_invalid"
        )

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if user_id not in users:

        logger.warning(
            "event=token_user_not_found user_id=%s",
            user_id
        )

        raise HTTPException(
            status_code=401,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user_id


# ============================================================
# 8. ROOT ENDPOINT
# ============================================================

@app.get("/")
def root():

    return {
        "message": "Welcome to Sentinel Bank API",
        "status": "running",
        "version": "2.1.0"
    }


# ============================================================
# 9. USER AUTHENTICATION
# ============================================================

@app.post("/api/auth/login")
def login(data: LoginRequest):

    for user_id, user in users.items():

        if (
            user["username"] == data.username
            and user["password"] == data.password
        ):

            token = create_access_token(user_id)

            logger.info(
                "event=login_success user_id=%s username=%s",
                user_id,
                user["username"]
            )

            return {
                "access_token": token,
                "token_type": "bearer",
                "expires_in": JWT_EXPIRE_MINUTES * 60
            }

    # %r safely represents unusual characters in the username.
    # Limit its length to avoid oversized log entries.

    logger.warning(
        "event=login_failed username=%r",
        data.username[:64]
    )

    raise HTTPException(
        status_code=401,
        detail="Incorrect username or password"
    )


# ============================================================
# 10. ACCOUNT ACCESS CONTROL
# ============================================================

@app.get("/api/accounts/{account_id}")
def get_account(
    account_id: int,
    current_user_id: int = Depends(get_current_user)
):

    account = accounts.get(account_id)

    if account is None:

        logger.warning(
            "event=account_not_found user_id=%s account_id=%s",
            current_user_id,
            account_id
        )

        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    # Object-Level Authorization:
    # A user can access only their own account.

    if account["owner_id"] != current_user_id:

        logger.warning(
            "event=account_access_denied user_id=%s account_id=%s",
            current_user_id,
            account_id
        )

        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    logger.info(
        "event=account_access_success user_id=%s account_id=%s",
        current_user_id,
        account_id
    )

    return account
