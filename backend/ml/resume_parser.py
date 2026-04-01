import fitz  # PyMuPDF
import re
from sqlalchemy.orm import Session
from models import Skill, StudentSkill
from datetime import datetime

SKILL_KEYWORDS = {
    "python": "Python",
    "java": "Java",
    "c++": "C++",
    "javascript": "JavaScript",
    "react": "React",
    "node": "Node.js",
    "sql": "SQL",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "numpy": "NumPy",
    "pandas": "Pandas",
    "scikit": "scikit-learn",
    "git": "Git",
    "docker": "Docker",
    "linux": "Linux",
    "html": "HTML",
    "css": "CSS",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "django": "Django",
    "verilog": "Verilog",
    "vhdl": "VHDL",
    "matlab": "MATLAB",
    "autocad": "AutoCAD",
    "solidworks": "SolidWorks",
    "embedded": "Embedded C",
    "arduino": "Arduino",
    "raspberry": "Raspberry Pi",
    "power systems": "Power Systems",
    "circuit": "Circuit Design",
    "dsa": "Data Structures",
    "data structures": "Data Structures",
    "algorithms": "Algorithms",
    "system design": "System Design",
    "aws": "AWS",
    "azure": "Azure",
    "kubernetes": "Kubernetes",
}

def parse_resume(pdf_path: str, student_id: int, db: Session):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text().lower()
        doc.close()
    except Exception as e:
        return {"error": str(e), "skills_found": []}

    found_skills = []
    for keyword, skill_name in SKILL_KEYWORDS.items():
        if keyword in text:
            skill = db.query(Skill).filter(
                Skill.name.ilike(f"%{skill_name}%")
            ).first()

            if skill:
                existing = db.query(StudentSkill).filter(
                    StudentSkill.student_id == student_id,
                    StudentSkill.skill_id == skill.id
                ).first()

                if not existing:
                    student_skill = StudentSkill(
                        student_id=student_id,
                        skill_id=skill.id,
                        proficiency=2,
                        source="resume_parsed"
                    )
                    db.add(student_skill)
                    found_skills.append(skill_name)

    db.commit()
    return {"skills_found": found_skills}