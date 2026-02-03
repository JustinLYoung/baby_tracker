from fastapi import FastAPI
from schemas import UserCreate, UserOut
from passlib.hash import pbkdf2_sha256


app = FastAPI()


def hash_password(password: str) -> str:
    return pbkdf2_sha256.hash(password)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/register", response_model=UserOut)
def register(user: UserCreate):
    db = SessionLocal()

    existing_user = db.query(Users).filter(Users.email == user.email).first()
    if existing_user is not None:
        return ("Email already in use")
    
    hashed_password = hash_password(user.password)

    new_user = Users(email=user.email, hashed_password=hashed_password)

    db.add(new_user)
    db.commit()
    db.close()

    return new_user

@app.post("/login", response_model=UserOut)
def login(user: UserCreate):
    db = SessionLocal()
    user_in_db = db.query(Users).filter(Users.email == user.email).first()
    if user_in_db is None:
        return ("Invalid email or password")
    check = pbkdf2_sha256.verify(user.password, user_in_db.hashed_password)
    if not check:
        return ("Invalid email or password")
    
    db.close()

    return user_in_db
    

    

