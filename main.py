from fastapi import FastAPI, HTTPException
from schemas import UserCreate, UserOut
from passlib.hash import pbkdf2_sha256
from jose import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
from database import SessionLocal, engine
from models import Users

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

Users.metadata.create_all(bind=engine)

app = FastAPI()

def hash_password(password: str) -> str:
    return pbkdf2_sha256.hash(password)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/register", response_model=UserOut)
def register(user: UserCreate):
    db = SessionLocal()
    # check is user already exists
    existing_user = db.query(Users).filter(Users.email == user.email).first()
    if existing_user is not None:
        raise HTTPException( status_code=400, detail="Email already in use")
    
    hashed_password = hash_password(user.password)

    new_user = Users(email=user.email, hashed_password=hashed_password)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.close()

    return new_user

@app.post("/login", response_model=UserOut)
def login(user: UserCreate):
    db = SessionLocal()
    user_in_db = db.query(Users).filter(Users.email == user.email).first()
    if user_in_db is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    check = pbkdf2_sha256.verify(user.password, user_in_db.hashed_password)
    if not check:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    db.close()
    
    return user_in_db
    

    

