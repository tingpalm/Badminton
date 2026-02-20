import hashlib
from sqlalchemy.orm import Session
from utils.db import User

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(db: Session, username: str, password: str, is_owner: bool = False):
    password_hash = hash_password(password)
    new_user = User(
        username=username,
        password_hash=password_hash,
        is_owner=is_owner,
        skill_category="N/A",
        skill_level=0
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if user and user.password_hash == hash_password(password):
        return user
    return None

def check_username_exists(db: Session, username: str):
    return db.query(User).filter(User.username == username).first() is not None
