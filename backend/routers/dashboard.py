from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import (StudentGoal, Goal, Roadmap, RoadmapMilestone,
                    StudentProgress, XPLedger, StudentSkill, Skill)
from routers.auth import get_current_user
from routers.xp import get_total_xp, get_streak
from sqlalchemy import func

router = APIRouter()

AFFIRMATIONS = [
    "Every expert was once a beginner. Keep going!",
    "Your consistency today is your success tomorrow.",
    "Small progress is still progress. You've got this!",
    "The best time to start was yesterday. The second best time is now.",
    "You are building something great — one day at a time.",
    "Believe in the process. Your hard work will pay off.",
    "Every line of code, every page read — it all adds up.",
    "You're not behind. You're exactly where you need to be.",
]

@router.get("/me")
def get_dashboard(token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)

    # XP and streak
    total_xp = get_total_xp(db, user.id)
    streak = get_streak(db, user.id)

    # Primary goal
    student_goal = db.query(StudentGoal).filter(
        StudentGoal.student_id == user.id,
        StudentGoal.is_primary == True
    ).first()

    goal_name = None
    today_focus = "Complete your onboarding to get your personalised roadmap!"

    if student_goal:
        goal = db.query(Goal).filter(Goal.id == student_goal.goal_id).first()
        goal_name = goal.name if goal else None

        roadmap = db.query(Roadmap).filter(
            Roadmap.goal_id == student_goal.goal_id
        ).first()

        if roadmap:
            completed_ids = set(
                p.milestone_id for p in db.query(StudentProgress).filter(
                    StudentProgress.student_id == user.id
                ).all()
            )
            next_milestone = db.query(RoadmapMilestone).filter(
                RoadmapMilestone.roadmap_id == roadmap.id,
                ~RoadmapMilestone.id.in_(completed_ids)
            ).order_by(RoadmapMilestone.order_index).first()

            if next_milestone:
                today_focus = f"Week {next_milestone.week_number}: {next_milestone.title}"

    # Skill summary
    student_skills = db.query(StudentSkill).filter(
        StudentSkill.student_id == user.id
    ).all()

    skills_data = []
    for ss in student_skills:
        skill = db.query(Skill).filter(Skill.id == ss.skill_id).first()
        if skill:
            skills_data.append({
                "name": skill.name,
                "proficiency": ss.proficiency
            })

    # Progress
    total_milestones = 0
    completed_milestones = 0
    if student_goal:
        roadmap = db.query(Roadmap).filter(
            Roadmap.goal_id == student_goal.goal_id
        ).first()
        if roadmap:
            total_milestones = db.query(RoadmapMilestone).filter(
                RoadmapMilestone.roadmap_id == roadmap.id
            ).count()
            completed_milestones = db.query(StudentProgress).filter(
                StudentProgress.student_id == user.id
            ).count()

    progress_pct = round((completed_milestones / total_milestones * 100)
                         if total_milestones > 0 else 0)

    # Affirmation of the day
    from datetime import datetime
    day_index = datetime.utcnow().timetuple().tm_yday % len(AFFIRMATIONS)
    affirmation = AFFIRMATIONS[day_index]

    return {
        "user": {
            "name": user.name,
            "branch": user.branch,
            "semester": user.semester,
        },
        "goal": goal_name,
        "total_xp": total_xp,
        "streak_days": streak,
        "today_focus": today_focus,
        "progress_percent": progress_pct,
        "completed_milestones": completed_milestones,
        "total_milestones": total_milestones,
        "skills": skills_data,
        "affirmation": affirmation,
        "onboarding_complete": user.branch is not None
    }