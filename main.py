from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from passlib.context import CryptContext
from datetime import datetime, timedelta
import uuid
import nest_asyncio
import uvicorn
from threading import Thread

# Fix Jupyter loop
nest_asyncio.apply()

# -------------------------
# DB CONFIG (UPDATE THIS)
# -------------------------
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/postgres"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# -------------------------
# MODELS
# -------------------------
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)

class Token(Base):
    __tablename__ = "tokens"
    id = Column(Integer, primary_key=True)
    username = Column(String)
    access_token = Column(String)
    refresh_token = Column(String)
    access_expiry = Column(DateTime)
    refresh_expiry = Column(DateTime)

Base.metadata.create_all(bind=engine)

# -------------------------
# APP
# -------------------------
app = FastAPI()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# -------------------------
# DB DEPENDENCY
# -------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------
# REGISTER
# -------------------------
@app.post("/register")
def register(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        raise HTTPException(400, "User already exists")

    hashed = pwd_context.hash(password)
    user = User(username=username, password=hashed)
    db.add(user)
    db.commit()

    return {"message": "User registered"}

# -------------------------
# LOGIN (ACCESS + REFRESH)
# -------------------------
@app.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()

    if not user or not pwd_context.verify(password, user.password):
        raise HTTPException(401, "Invalid credentials")

    access_token = str(uuid.uuid4())
    refresh_token = str(uuid.uuid4())

    access_expiry = datetime.utcnow() + timedelta(minutes=15)
    refresh_expiry = datetime.utcnow() + timedelta(days=7)

    token_data = Token(
        username=username,
        access_token=access_token,
        refresh_token=refresh_token,
        access_expiry=access_expiry,
        refresh_expiry=refresh_expiry
    )

    db.add(token_data)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

# -------------------------
# AUTH MIDDLEWARE
# -------------------------
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    token_data = db.query(Token).filter(Token.access_token == token).first()

    if not token_data:
        raise HTTPException(401, "Invalid token")

    if token_data.access_expiry < datetime.utcnow():
        raise HTTPException(401, "Access token expired")

    return token_data.username

# -------------------------
# PROTECTED ROUTE
# -------------------------
@app.get("/profile")
def profile(user: str = Depends(get_current_user)):
    return {"message": "Authorized", "user": user}

# -------------------------
# REFRESH TOKEN
# -------------------------
@app.post("/refresh")
def refresh(refresh_token: str = Form(...), db: Session = Depends(get_db)):
    token_data = db.query(Token).filter(Token.refresh_token == refresh_token).first()

    if not token_data:
        raise HTTPException(401, "Invalid refresh token")

    if token_data.refresh_expiry < datetime.utcnow():
        raise HTTPException(401, "Refresh token expired")

    # Generate new access token
    new_access_token = str(uuid.uuid4())
    token_data.access_token = new_access_token
    token_data.access_expiry = datetime.utcnow() + timedelta(minutes=15)

    db.commit()

    return {"access_token": new_access_token}

# -------------------------
# RUN SERVER
# -------------------------
def run():
    uvicorn.run(app, host="127.0.0.1", port=5500)

Thread(target=run).start()
