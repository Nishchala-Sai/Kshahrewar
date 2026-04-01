from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from database import get_db
from models import User, XPLedger
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

SECRET_KEY = os.getenv("SECRET_KEY", "fallback_secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------- Pydantic Schemas ----------

class SignupRequest(BaseModel):
    name: str
    email: str
    password: str
    is_placement_officer: bool = False

class LoginRequest(BaseModel):
    email: str
    password: str

class OnboardingRequest(BaseModel):
    branch: str
    semester: int
    github_url: str = ""
    linkedin_url: str = ""

# ---------- Helpers ----------

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    return jwt.encode({"sub": str(user_id), "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str, db: Session) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ---------- Routes ----------

@router.post("/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        is_placement_officer=data.is_placement_officer
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Give 100 XP for signing up
    xp = XPLedger(student_id=user.id, amount=100, reason="Signed up", reference_id=user.id)
    db.add(xp)
    db.commit()

    token = create_token(user.id)
    return {
        "token": token,
        "user_id": user.id,
        "name": user.name,
        "onboarding_complete": False
    }

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_token(user.id)
    onboarding_complete = user.branch is not None
    return {
        "token": token,
        "user_id": user.id,
        "name": user.name,
        "is_placement_officer": user.is_placement_officer,
        "onboarding_complete": onboarding_complete
    }

@router.put("/onboarding")
def complete_onboarding(
    data: OnboardingRequest,
    token: str,
    db: Session = Depends(get_db)
):
    user = get_current_user(token, db)
    user.branch = data.branch
    user.semester = data.semester
    user.github_url = data.github_url
    user.linkedin_url = data.linkedin_url
    db.commit()
    return {"message": "Onboarding complete"}

@router.get("/me")
def get_me(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "branch": user.branch,
        "semester": user.semester,
        "github_url": user.github_url,
        "linkedin_url": user.linkedin_url,
        "is_placement_officer": user.is_placement_officer
    }