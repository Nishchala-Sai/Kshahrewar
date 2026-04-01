from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import XPLedger, StudentProgress, RoadmapMilestone
from routers.auth import get_current_user
from datetime import datetime, timedelta

router = APIRouter()

def add_xp(db: Session, student_id: int, amount: int, reason: str, reference_id: int = 0):
    entry = XPLedger(
        student_id=student_id,
        amount=amount,
        reason=reason,
        reference_id=reference_id
    )
    db.add(entry)
    db.commit()

def get_total_xp(db: Session, student_id: int) -> int:
    result = db.query(func.sum(XPLedger.amount)).filter(
        XPLedger.student_id == student_id
    ).scalar()
    return result or 0

def get_streak(db: Session, student_id: int) -> int:
    entries = db.query(XPLedger).filter(
        XPLedger.student_id == student_id
    ).order_by(XPLedger.earned_at.desc()).all()

    if not entries:
        return 0

    streak = 0
    today = datetime.utcnow().date()
    check_date = today

    dates_with_activity = set(e.earned_at.date() for e in entries)

    while check_date in dates_with_activity:
        streak += 1
        check_date -= timedelta(days=1)

    return streak

@router.get("/summary")
def xp_summary(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    total = get_total_xp(db, user.id)
    streak = get_streak(db, user.id)

    recent = db.query(XPLedger).filter(
        XPLedger.student_id == user.id
    ).order_by(XPLedger.earned_at.desc()).limit(10).all()

    return {
        "total_xp": total,
        "streak_days": streak,
        "recent_activity": [
            {"amount": e.amount, "reason": e.reason, "earned_at": e.earned_at}
            for e in recent
        ]
    }

@router.post("/log-pomodoro")
def log_pomodoro(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    add_xp(db, user.id, 30, "Completed a Pomodoro session")
    return {"message": "Pomodoro XP added", "xp_earned": 30}