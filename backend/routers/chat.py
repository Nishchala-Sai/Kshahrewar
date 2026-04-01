from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import (StudentGoal, Goal, StudentSkill, Skill,
                    StudentProgress, RoadmapMilestone, Roadmap)
from routers.auth import get_current_user
from pydantic import BaseModel
from typing import List
from groq import Groq
import os

router = APIRouter()

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

def build_system_prompt(user, db: Session) -> str:
    branch   = user.branch or "engineering"
    semester = user.semester or "unknown"

    student_goal = db.query(StudentGoal).filter(
        StudentGoal.student_id == user.id,
        StudentGoal.is_primary == True
    ).first()

    goal_name = "not set yet"
    if student_goal:
        goal = db.query(Goal).filter(Goal.id == student_goal.goal_id).first()
        goal_name = goal.name if goal else "not set"

    student_skills = db.query(StudentSkill).filter(
        StudentSkill.student_id == user.id
    ).all()

    skill_names = []
    for ss in student_skills:
        skill = db.query(Skill).filter(Skill.id == ss.skill_id).first()
        if skill:
            level = ["", "Beginner", "Intermediate", "Strong"][ss.proficiency]
            skill_names.append(f"{skill.name} ({level})")

    current_milestone = "not started"
    if student_goal:
        roadmap = db.query(Roadmap).filter(
            Roadmap.goal_id == student_goal.goal_id
        ).first()
        if roadmap:
            completed_ids = set(
                p.milestone_id for p in db.query(StudentProgress).filter(
                    StudentProgress.student_id == user.id
                ).all()
            )
            next_m = db.query(RoadmapMilestone).filter(
                RoadmapMilestone.roadmap_id == roadmap.id,
                ~RoadmapMilestone.id.in_(completed_ids)
            ).order_by(RoadmapMilestone.order_index).first()
            if next_m:
                current_milestone = next_m.title

    skills_str = ", ".join(skill_names) if skill_names else "none added yet"

    return f"""You are a career advisor for a {branch} engineering student in semester {semester}.
Their career goal is: {goal_name}.
Their current skills: {skills_str}.
They are currently working on: {current_milestone}.

Be encouraging, concise, and practical. Always tailor advice to their branch and goal.
If they ask about resources, recommend free ones (YouTube, NPTEL, LeetCode, Kaggle).
If they seem stuck, break things down into small achievable steps.
Keep responses under 150 words unless the student explicitly asks for more detail."""


@router.post("/message")
def chat(data: ChatRequest, token: str, db: Session = Depends(get_db)):
    user = get_current_user(token, db)

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_gsk_key_here":
        return {
            "response": "Chatbot not configured yet. Add your GROQ_API_KEY to the .env file — it's free at console.groq.com!"
        }

    system_prompt = build_system_prompt(user, db)
    messages = [{"role": m.role, "content": m.content} for m in data.messages]

    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            max_tokens=500,
            messages=[
                {"role": "system", "content": system_prompt},
                *messages
            ]
        )
        return {"response": response.choices[0].message.content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))