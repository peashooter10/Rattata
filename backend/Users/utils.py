import hashlib
from pydantic import BaseModel

import re # for regex validation

# class for creating a user as an admin
class CreateUserRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str

class DeleteUserRequest(BaseModel):
    username: str
    email: str
    password: str

class UserInfo(BaseModel):
    username: str
    email: str
    password: str

class LoginRequest(BaseModel):
    username: str
    email: str
    password: str

class LogoutRequest(BaseModel):
    username: str
    email: str
    password: str

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password

def get_device_ip(ip_address: str | None) -> str:
    return ip_address or ""

def get_my_name(payload: UserInfo) -> str:
    return payload.username

def get_my_role(payload: UserInfo) -> str:
    return UserInfo.role

def check_email(email: str) -> bool:
    email_regex = r'^((?!\.)[\w\-_.]*[^.])(@\w+)(\.\w+(\.\w+)?[^.\W])$'
    return re.match(email_regex, email) is not None

def check_password(password: str) -> bool:
    password_regex=r'^(?=.*\d)(?=.*[A-Z])(?=.*[a-z])(?=.*[^\w\d\s:])([^\s]){8,16}$'
    return re.match(password_regex, password) is not None