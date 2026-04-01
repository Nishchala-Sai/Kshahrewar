from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Resource, StudentSkill
from routers.auth import get_current_user

router = APIRouter()

@router.get("/me")
def get_resources(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)

    student_skills = db.query(StudentSkill).filter(
        StudentSkill.student_id == user.id
    ).all()

    weak_skill_ids = [
        ss.skill_id for ss in student_skills if ss.proficiency <= 2
    ]

    resources = db.query(Resource).filter(
        Resource.skill_id.in_(weak_skill_ids)
    ).all() if weak_skill_ids else db.query(Resource).limit(20).all()

    grouped = {}
    for r in resources:
        skill_id = str(r.skill_id)
        if skill_id not in grouped:
            grouped[skill_id] = []
        grouped[skill_id].append({
            "id": r.id,
            "title": r.title,
            "type": r.type,
            "url": r.url,
            "source": r.source,
            "is_free": r.is_free
        })

    return {"resources": grouped}

@router.get("/all")
def get_all_resources(branch: str = "ALL", db: Session = Depends(get_db)):
    query = db.query(Resource)
    if branch != "ALL":
        query = query.filter(
            (Resource.branch_relevant == "ALL") |
            (Resource.branch_relevant.contains(branch))
        )
    resources = query.all()
    return {"resources": [
        {
            "id": r.id,
            "title": r.title,
            "type": r.type,
            "url": r.url,
            "skill_id": r.skill_id,
            "source": r.source,
            "is_free": r.is_free
        }
        for r in resources
    ]}