
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from jwt.exceptions import InvalidTokenError

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    status
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field
from pwdlib import PasswordHash

from storage import storage


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# JWT configuration (development only)
SECRET_KEY = "change-this-to-a-long-random-secret-before-deployment"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# Password hashing
password_hash = PasswordHash.recommended()


# Two test users
users_db = {
    "alice": {
        "username": "alice",
        "hashed_password": password_hash.hash("alice123"),
    },
    "bob": {
        "username": "bob",
        "hashed_password": password_hash.hash("bob123"),
    },
}


# Request models
class LoginRequest(BaseModel):
    username: str
    password: str


class Order(BaseModel):
    product: str = Field(min_length=1, max_length=100)
    amount: float = Field(gt=0)
    quantity: int = Field(ge=1, le=100)
    description: str | None = Field(
        default=None,
        min_length=1,
        max_length=500
    )


# Create JWT token
def create_access_token(username: str):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": username,
        "exp": expire,
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# Verify token and identify user
def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)]
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except InvalidTokenError:
        raise credentials_exception

    user = users_db.get(username)

    if user is None:
        raise credentials_exception

    return user


# Login endpoint
@app.post("/login")
def login(credentials: LoginRequest):
    user = users_db.get(credentials.username)

    if (
        user is None
        or not password_hash.verify(
            credentials.password,
            user["hashed_password"]
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    token = create_access_token(user["username"])

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@app.get("/")
def root():
    return {"message": "Order Management API"}


# Protected: create order
@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(
    order: Order,
    current_user: Annotated[dict, Depends(get_current_user)]
):
    new_order = storage.create_order(
        order,
        current_user["username"]
    )

    return {
        "message": "Order created successfully",
        "order": new_order
    }


# Protected: get only logged-in user's orders
@app.get("/orders")
def get_orders(
    current_user: Annotated[dict, Depends(get_current_user)]
):
    return storage.get_all_orders(current_user["username"])


# Protected: get one of logged-in user's orders
@app.get("/orders/{order_id}")
def get_order(
    order_id: int,
    current_user: Annotated[dict, Depends(get_current_user)]
):
    order = storage.get_order(
        order_id,
        current_user["username"]
    )

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    return order
