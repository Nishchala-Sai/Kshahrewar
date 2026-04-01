from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Opportunity, StudentSkill, Skill, StudentGoal, StudentOpportunity
from routers.auth import get_current_user
from ml.matcher import compute_match
from pydantic import BaseModel

router = APIRouter()

class ActionRequest(BaseModel):
    action: str  # "saved" or "applied"

@router.get("/recommended")
def get_recommended(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)

    student_skills = db.query(StudentSkill).filter(
        StudentSkill.student_id == user.id
    ).all()

    skill_vector = {ss.skill_id: ss.proficiency / 3.0 for ss in student_skills}

    student_goal = db.query(StudentGoal).filter(
        StudentGoal.student_id == user.id,
        StudentGoal.is_primary == True
    ).first()

    opportunities = db.query(Opportunity).filter(
        Opportunity.is_active == True
    ).all()

    scored = []
    for opp in opportunities:
        score = compute_match(skill_vector, opp.required_skills or {})
        scored.append({
            "id": opp.id,
            "title": opp.title,
            "company": opp.company,
            "type": opp.type,
            "description": opp.description,
            "external_url": opp.external_url,
            "deadline": opp.deadline,
            "match_percent": round(score * 100),
            "branch_relevant": opp.branch_relevant,
        })

    scored.sort(key=lambda x: x["match_percent"], reverse=True)
    return {"opportunities": scored[:20]}

@router.post("/{opportunity_id}/action")
def action_opportunity(
    opportunity_id: int,
    data: ActionRequest,
    token: str,
    db: Session = Depends(get_db)
):
    user = get_current_user(token, db)

    existing = db.query(StudentOpportunity).filter(
        StudentOpportunity.student_id == user.id,
        StudentOpportunity.opportunity_id == opportunity_id
    ).first()

    if existing:
        existing.action = data.action
        db.commit()
        return {"message": f"Updated to {data.action}"}

    record = StudentOpportunity(
        student_id=user.id,
        opportunity_id=opportunity_id,
        action=data.action
    )
    db.add(record)
    db.commit()
    return {"message": f"Opportunity {data.action}"}

@router.get("/saved")
def get_saved(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    saved = db.query(StudentOpportunity).filter(
        StudentOpportunity.student_id == user.id,
        StudentOpportunity.action.in_(["saved", "applied"])
    ).all()

    result = []
    for s in saved:
        opp = db.query(Opportunity).filter(Opportunity.id == s.opportunity_id).first()
        if opp:
            result.append({
                "id": opp.id,
                "title": opp.title,
                "company": opp.company,
                "type": opp.type,
                "external_url": opp.external_url,
                "deadline": opp.deadline,
                "action": s.action
            })
    return {"opportunities": result}