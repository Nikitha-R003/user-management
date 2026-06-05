from fastapi import FastAPI
from database import engine, Base
import models
from fastapi import Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas import UserCreate
from models import User
from schemas import UserCreate, UserUpdate, LoginRequest
from auth import hash_password
from auth import verify_password, create_access_token
from fastapi.security import OAuth2PasswordBearer
from auth import verify_token, oauth2_scheme

app = FastAPI()

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/register")
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    hashed_password = hash_password(
    user.password
    )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.id
    }

@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return {"message": "User not found"}

    return user

@app.put("/users/{user_id}")
def update_user(
    user_id: int,
    updated_user: UserUpdate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return {"message": "User not found"}

    user.username = updated_user.username
    user.email = updated_user.email

    db.commit()
    db.refresh(user)

    return {
        "message": "User updated successfully",
        "user": user
    }

@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return {"message": "User not found"}

    db.delete(user)
    db.commit()

    return {
        "message": "User deleted successfully"
    }

@app.post("/login")
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if not user:
        return {"message": "Invalid email or password"}

    if not verify_password(
        login_data.password,
        user.password
    ):
        return {"message": "Invalid email or password"}

    token = create_access_token(
        {"sub": user.email}
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@app.get("/me")
def get_current_user(
    token: str = Depends(oauth2_scheme)
):
    email = verify_token(token)

    return {
        "email": email,
        "message": "Authenticated user"
    }

@app.get("/")
def home():
    return {"message": "User Management API is running"}

