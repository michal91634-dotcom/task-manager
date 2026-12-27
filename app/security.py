import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt 
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.environ["SECRET_KEY"]

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

def create_token(username: str, role: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    content = {"sub": username, "role": role, "exp": expires}
    return jwt.encode(content, SECRET_KEY, algorithm="HS256")


def read_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])