from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(100), nullable=False)
    email           = Column(String(100), unique=True, index=True, nullable=False)
    password_hash   = Column(String(255), nullable=False)
    branch          = Column(String(50))
    semester        = Column(Integer)
    github_url      = Column(String(255))
    linkedin_url    = Column(String(255))
    resume_path     = Column(String(255))
    created_at      = Column(DateTime, default=datetime.utcnow)
    is_placement_officer = Column(Boolean, default=False)

    skills          = relationship("StudentSkill", back_populates="user")
    goals           = relationship("StudentGoal", back_populates="user")
    progress        = relationship("StudentProgress", back_populates="user")
    xp_ledger       = relationship("XPLedger", back_populates="user")
    opportunities   = relationship("StudentOpportunity", back_populates="user")


class Goal(Base):
    __tablename__ = "goals"
    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(100), nullable=False)
    category        = Column(String(50))
    branch_applicable = Column(String(255), default="ALL")
    description     = Column(Text)

    roadmaps        = relationship("Roadmap", back_populates="goal")


class StudentGoal(Base):
    __tablename__ = "student_goals"
    id              = Column(Integer, primary_key=True, index=True)
    student_id      = Column(Integer, ForeignKey("users.id"))
    goal_id         = Column(Integer, ForeignKey("goals.id"))
    is_primary      = Column(Boolean, default=True)
    custom_goal     = Column(Text)
    chosen_at       = Column(DateTime, default=datetime.utcnow)

    user            = relationship("User", back_populates="goals")
    goal            = relationship("Goal")


class Skill(Base):
    __tablename__ = "skills"
    id              = Column(Integer, primary_key=True, index=True)
    name            = Column(String(100), nullable=False)
    category        = Column(String(50))
    branch_relevant = Column(String(255), default="ALL")

    student_skills  = relationship("StudentSkill", back_populates="skill")


class StudentSkill(Base):
    __tablename__ = "student_skills"
    id              = Column(Integer, primary_key=True, index=True)
    student_id      = Column(Integer, ForeignKey("users.id"))
    skill_id        = Column(Integer, ForeignKey("skills.id"))
    proficiency     = Column(Integer, default=1)
    source          = Column(String(50), default="manual")
    updated_at      = Column(DateTime, default=datetime.utcnow)

    user            = relationship("User", back_populates="skills")
    skill           = relationship("Skill", back_populates="student_skills")


class Roadmap(Base):
    __tablename__ = "roadmaps"
    id              = Column(Integer, primary_key=True, index=True)
    branch          = Column(String(50))
    goal_id         = Column(Integer, ForeignKey("goals.id"))
    title           = Column(String(200))
    description     = Column(Text)
    total_weeks     = Column(Integer)

    goal            = relationship("Goal", back_populates="roadmaps")
    milestones      = relationship("RoadmapMilestone", back_populates="roadmap")


class RoadmapMilestone(Base):
    __tablename__ = "roadmap_milestones"
    id              = Column(Integer, primary_key=True, index=True)
    roadmap_id      = Column(Integer, ForeignKey("roadmaps.id"))
    week_number     = Column(Integer)
    title           = Column(String(200))
    description     = Column(Text)
    milestone_type  = Column(String(50))
    xp_reward       = Column(Integer, default=50)
    order_index     = Column(Integer)

    roadmap         = relationship("Roadmap", back_populates="milestones")
    progress        = relationship("StudentProgress", back_populates="milestone")


class StudentProgress(Base):
    __tablename__ = "student_progress"
    id              = Column(Integer, primary_key=True, index=True)
    student_id      = Column(Integer, ForeignKey("users.id"))
    milestone_id    = Column(Integer, ForeignKey("roadmap_milestones.id"))
    completed_at    = Column(DateTime, default=datetime.utcnow)
    notes           = Column(Text)

    user            = relationship("User", back_populates="progress")
    milestone       = relationship("RoadmapMilestone", back_populates="progress")


class Opportunity(Base):
    __tablename__ = "opportunities"
    id              = Column(Integer, primary_key=True, index=True)
    title           = Column(String(200))
    company         = Column(String(100))
    type            = Column(String(50))
    required_skills = Column(JSON)
    branch_relevant = Column(String(255), default="ALL")
    goal_relevant   = Column(String(255), default="ALL")
    source          = Column(String(50), default="manual")
    external_url    = Column(String(500))
    deadline        = Column(String(100))
    is_active       = Column(Boolean, default=True)
    description     = Column(Text)
    fetched_at      = Column(DateTime, default=datetime.utcnow)

    student_opportunities = relationship("StudentOpportunity", back_populates="opportunity")


class StudentOpportunity(Base):
    __tablename__ = "student_opportunities"
    id              = Column(Integer, primary_key=True, index=True)
    student_id      = Column(Integer, ForeignKey("users.id"))
    opportunity_id  = Column(Integer, ForeignKey("opportunities.id"))
    action          = Column(String(50))
    actioned_at     = Column(DateTime, default=datetime.utcnow)

    user            = relationship("User", back_populates="opportunities")
    opportunity     = relationship("Opportunity", back_populates="student_opportunities")


class Resource(Base):
    __tablename__ = "resources"
    id              = Column(Integer, primary_key=True, index=True)
    title           = Column(String(200))
    type            = Column(String(50))
    url             = Column(String(500))
    skill_id        = Column(Integer, ForeignKey("skills.id"))
    branch_relevant = Column(String(255), default="ALL")
    goal_relevant   = Column(String(255), default="ALL")
    source          = Column(String(100))
    is_free         = Column(Boolean, default=True)


class XPLedger(Base):
    __tablename__ = "xp_ledger"
    id              = Column(Integer, primary_key=True, index=True)
    student_id      = Column(Integer, ForeignKey("users.id"))
    amount          = Column(Integer)
    reason          = Column(String(200))
    reference_id    = Column(Integer)
    earned_at       = Column(DateTime, default=datetime.utcnow)

    user            = relationship("User", back_populates="xp_ledger")