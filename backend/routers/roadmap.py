from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import (Roadmap, RoadmapMilestone, StudentProgress,
                    StudentGoal, Goal, XPLedger)
from routers.auth import get_current_user
from routers.xp import add_xp
from datetime import datetime
from pydantic import BaseModel

router = APIRouter()

class CompleteRequest(BaseModel):
    notes: str = ""

@router.get("/me")
def get_my_roadmap(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)

    student_goal = db.query(StudentGoal).filter(
        StudentGoal.student_id == user.id,
        StudentGoal.is_primary == True
    ).first()

    if not student_goal:
        return {"message": "No goal set yet", "roadmap": None}

    roadmap = db.query(Roadmap).filter(
        Roadmap.goal_id == student_goal.goal_id,
        Roadmap.branch == user.branch
    ).first()

    if not roadmap:
        # Fallback: get any roadmap for this goal
        roadmap = db.query(Roadmap).filter(
            Roadmap.goal_id == student_goal.goal_id
        ).first()

    if not roadmap:
        return {"message": "No roadmap available for your goal yet", "roadmap": None}

    milestones = db.query(RoadmapMilestone).filter(
        RoadmapMilestone.roadmap_id == roadmap.id
    ).order_by(RoadmapMilestone.order_index).all()

    completed_ids = set(
        p.milestone_id for p in db.query(StudentProgress).filter(
            StudentProgress.student_id == user.id
        ).all()
    )

    total = len(milestones)
    completed = len([m for m in milestones if m.id in completed_ids])
    progress_pct = round((completed / total * 100) if total > 0 else 0)

    return {
        "roadmap": {
            "id": roadmap.id,
            "title": roadmap.title,
            "description": roadmap.description,
            "total_weeks": roadmap.total_weeks,
            "progress_percent": progress_pct,
            "completed_milestones": completed,
            "total_milestones": total
        },
        "milestones": [
            {
                "id": m.id,
                "week_number": m.week_number,
                "title": m.title,
                "description": m.description,
                "type": m.milestone_type,
                "xp_reward": m.xp_reward,
                "order_index": m.order_index,
                "completed": m.id in completed_ids
            }
            for m in milestones
        ]
    }

@router.post("/complete/{milestone_id}")
def complete_milestone(
    milestone_id: int,
    data: CompleteRequest,
    token: str,
    db: Session = Depends(get_db)
):
    user = get_current_user(token, db)

    already = db.query(StudentProgress).filter(
        StudentProgress.student_id == user.id,
        StudentProgress.milestone_id == milestone_id
    ).first()

    if already:
        raise HTTPException(status_code=400, detail="Already completed")

    milestone = db.query(RoadmapMilestone).filter(
        RoadmapMilestone.id == milestone_id
    ).first()

    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")

    progress = StudentProgress(
        student_id=user.id,
        milestone_id=milestone_id,
        notes=data.notes
    )
    db.add(progress)
    db.commit()

    add_xp(db, user.id, milestone.xp_reward, f"Completed: {milestone.title}", milestone_id)

    return {
        "message": "Milestone completed",
        "xp_earned": milestone.xp_reward
    }

@router.delete("/uncomplete/{milestone_id}")
def uncomplete_milestone(milestone_id: int, token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)
    record = db.query(StudentProgress).filter(
        StudentProgress.student_id == user.id,
        StudentProgress.milestone_id == milestone_id
    ).first()
    if record:
        db.delete(record)
        db.commit()
    return {"message": "Milestone unmarked"}