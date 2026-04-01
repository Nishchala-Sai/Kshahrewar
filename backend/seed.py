from database import SessionLocal, engine, Base
import models
from models import (Goal, Skill, Roadmap, RoadmapMilestone,
                    Opportunity, Resource, User)
from routers.auth import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

def seed():
    if db.query(Goal).count() > 0:
        print("Database already seeded. Skipping.")
        db.close()
        return

    print("Seeding database...")

    # ── GOALS ──────────────────────────────────────────────
    goals_data = [
        {"name": "FAANG / Product Company Placement",  "category": "placement",    "branch_applicable": "CSE,IT,CSE-AIML"},
        {"name": "Service Company Placement",           "category": "placement",    "branch_applicable": "ALL"},
        {"name": "GATE Preparation",                   "category": "gate",         "branch_applicable": "ALL"},
        {"name": "GRE + MS Abroad",                    "category": "abroad",       "branch_applicable": "ALL"},
        {"name": "Machine Learning / AI Career",        "category": "ml",           "branch_applicable": "CSE,CSE-AIML,IT"},
        {"name": "Freelancing",                        "category": "freelance",    "branch_applicable": "CSE,IT,CSE-AIML"},
        {"name": "VLSI / Chip Design",                 "category": "core",         "branch_applicable": "ECE"},
        {"name": "Embedded Systems",                   "category": "core",         "branch_applicable": "ECE"},
        {"name": "PSU Jobs (Power Sector)",            "category": "psu",          "branch_applicable": "EEE"},
        {"name": "Core Mechanical / Manufacturing",    "category": "core",         "branch_applicable": "Mechanical"},
        {"name": "PSU Jobs (Mechanical / Oil & Gas)",  "category": "psu",          "branch_applicable": "Mechanical"},
        {"name": "Structural / Civil Design",          "category": "core",         "branch_applicable": "Civil"},
        {"name": "Software Pivot (Non-CS to Software)","category": "pivot",        "branch_applicable": "ECE,EEE,Mechanical,Civil"},
        {"name": "Research / Academia",                "category": "research",     "branch_applicable": "ALL"},
        {"name": "Entrepreneurship / Startup",         "category": "entrepreneurship","branch_applicable": "ALL"},
    ]
    goals = {}
    for g in goals_data:
        obj = Goal(**g)
        db.add(obj)
        db.flush()
        goals[g["name"]] = obj
    db.commit()
    print(f"  ✓ {len(goals_data)} goals seeded")

    # ── SKILLS ─────────────────────────────────────────────
    skills_data = [
        # Programming
        ("Python",           "programming", "ALL"),
        ("Java",             "programming", "ALL"),
        ("C++",              "programming", "ALL"),
        ("C",                "programming", "ALL"),
        ("JavaScript",       "programming", "CSE,IT,CSE-AIML"),
        ("HTML",             "web",         "CSE,IT,CSE-AIML"),
        ("CSS",              "web",         "CSE,IT,CSE-AIML"),
        ("React",            "web",         "CSE,IT,CSE-AIML"),
        ("Node.js",          "web",         "CSE,IT,CSE-AIML"),
        ("FastAPI",          "web",         "CSE,IT,CSE-AIML"),
        ("Flask",            "web",         "CSE,IT,CSE-AIML"),
        ("Django",           "web",         "CSE,IT,CSE-AIML"),
        # Data & ML
        ("SQL",              "data",        "ALL"),
        ("MySQL",            "data",        "ALL"),
        ("PostgreSQL",       "data",        "CSE,IT,CSE-AIML"),
        ("MongoDB",          "data",        "CSE,IT,CSE-AIML"),
        ("Machine Learning", "ml",          "CSE,CSE-AIML,IT"),
        ("Deep Learning",    "ml",          "CSE,CSE-AIML"),
        ("TensorFlow",       "ml",          "CSE,CSE-AIML"),
        ("PyTorch",          "ml",          "CSE,CSE-AIML"),
        ("NumPy",            "ml",          "CSE,CSE-AIML,IT"),
        ("Pandas",           "ml",          "CSE,CSE-AIML,IT"),
        ("scikit-learn",     "ml",          "CSE,CSE-AIML,IT"),
        # CS Core
        ("Data Structures",  "cs_core",     "CSE,IT,CSE-AIML"),
        ("Algorithms",       "cs_core",     "CSE,IT,CSE-AIML"),
        ("System Design",    "cs_core",     "CSE,IT"),
        ("OS Concepts",      "cs_core",     "CSE,IT"),
        ("DBMS",             "cs_core",     "ALL"),
        ("Computer Networks","cs_core",     "CSE,IT,ECE"),
        # DevOps & Tools
        ("Git",              "tools",       "ALL"),
        ("Docker",           "tools",       "CSE,IT,CSE-AIML"),
        ("Linux",            "tools",       "ALL"),
        ("AWS",              "cloud",       "CSE,IT,CSE-AIML"),
        # ECE
        ("Verilog",          "ece",         "ECE"),
        ("VHDL",             "ece",         "ECE"),
        ("Embedded C",       "ece",         "ECE"),
        ("Arduino",          "ece",         "ECE"),
        ("Raspberry Pi",     "ece",         "ECE"),
        ("Signal Processing","ece",         "ECE"),
        ("Digital Electronics","ece",       "ECE"),
        ("VLSI Design",      "ece",         "ECE"),
        ("PCB Design",       "ece",         "ECE"),
        # EEE
        ("Power Systems",    "eee",         "EEE"),
        ("Circuit Design",   "eee",         "EEE"),
        ("MATLAB",           "tools",       "ECE,EEE,Mechanical"),
        ("Simulink",         "tools",       "EEE,Mechanical"),
        ("AutoCAD Electrical","tools",      "EEE"),
        ("SCADA",            "eee",         "EEE"),
        ("Control Systems",  "eee",         "EEE,Mechanical"),
        # Mechanical
        ("SolidWorks",       "mechanical",  "Mechanical"),
        ("AutoCAD",          "mechanical",  "Mechanical,Civil"),
        ("ANSYS",            "mechanical",  "Mechanical"),
        ("Thermodynamics",   "mechanical",  "Mechanical"),
        ("Manufacturing Processes","mechanical","Mechanical"),
        ("CAD/CAM",          "mechanical",  "Mechanical"),
        # Civil
        ("Structural Analysis","civil",     "Civil"),
        ("Revit",            "civil",       "Civil"),
        ("STAAD Pro",        "civil",       "Civil"),
        ("Estimation & Costing","civil",    "Civil"),
        # Soft skills
        ("Communication",    "soft",        "ALL"),
        ("Problem Solving",  "soft",        "ALL"),
        ("Aptitude",         "soft",        "ALL"),
    ]
    skills = {}
    for name, category, branch in skills_data:
        obj = Skill(name=name, category=category, branch_relevant=branch)
        db.add(obj)
        db.flush()
        skills[name] = obj
    db.commit()
    print(f"  ✓ {len(skills_data)} skills seeded")

    # ── ROADMAPS ────────────────────────────────────────────
    faang_goal = goals["FAANG / Product Company Placement"]
    gate_goal  = goals["GATE Preparation"]
    ml_goal    = goals["Machine Learning / AI Career"]

    # CSE → FAANG
    r1 = Roadmap(branch="CSE", goal_id=faang_goal.id,
                 title="CSE → FAANG Roadmap",
                 description="A structured 16-week plan to get placement-ready at top product companies.",
                 total_weeks=16)
    db.add(r1)
    db.flush()

    faang_milestones = [
        (1, "Master Python Basics",         "Variables, loops, functions, OOP in Python",          "learn",    50, 1),
        (1, "Set Up GitHub Profile",         "Create account, push your first repo",                "build",    30, 2),
        (2, "Arrays & Strings",              "Solve 20 easy LeetCode problems",                     "practice", 60, 3),
        (3, "Linked Lists & Stacks",         "Implement from scratch + 15 problems",                "practice", 60, 4),
        (4, "Trees & Graphs",                "BFS, DFS, binary trees — 20 problems",                "practice", 75, 5),
        (5, "Dynamic Programming Basics",    "Top 10 DP patterns with problems",                    "practice", 75, 6),
        (6, "Build a CRUD Project",          "Build a full-stack project with REST API",            "build",    100,7),
        (7, "OS & DBMS Fundamentals",        "Process management, SQL queries, transactions",       "learn",    60, 8),
        (8, "Computer Networks Basics",      "HTTP, TCP/IP, DNS — study + notes",                   "learn",    50, 9),
        (9, "System Design Introduction",    "Study scalability, load balancing, caching",          "learn",    75, 10),
        (10,"Mock Interview Round 1",        "Do a timed 45-min mock coding interview",             "practice", 100,11),
        (11,"Advanced DSA",                  "Heaps, tries, segment trees — 25 problems",           "practice", 75, 12),
        (12,"Build a Portfolio Project",     "Deploy a full project with GitHub README",            "build",    120,13),
        (13,"Resume Polish",                 "Update resume with projects and skills",              "build",    50, 14),
        (14,"Apply to 10 Companies",         "Submit applications to target companies",             "apply",    100,15),
        (15,"Mock Interview Round 2",        "Behavioural + technical combined mock",               "practice", 100,16),
        (16,"Offer Negotiation Prep",        "Research salaries and prepare negotiation answers",   "learn",    50, 17),
    ]
    for week, title, desc, mtype, xp, order in faang_milestones:
        db.add(RoadmapMilestone(roadmap_id=r1.id, week_number=week,
                                title=title, description=desc,
                                milestone_type=mtype, xp_reward=xp, order_index=order))

    # ECE → GATE
    r2 = Roadmap(branch="ECE", goal_id=gate_goal.id,
                 title="ECE → GATE Preparation Roadmap",
                 description="A 20-week structured plan to crack GATE ECE.",
                 total_weeks=20)
    db.add(r2)
    db.flush()

    gate_ece_milestones = [
        (1, "GATE Syllabus & Strategy",     "Download syllabus, plan subject-wise schedule",       "learn",    30, 1),
        (2, "Network Theory",               "KVL, KCL, Thevenin, Norton — solve PYQs",             "learn",    60, 2),
        (3, "Electronic Devices",           "Diodes, BJT, MOSFET — theory + problems",             "learn",    60, 3),
        (4, "Digital Electronics",          "Boolean algebra, combinational circuits, flip-flops",  "learn",    60, 4),
        (5, "Signals & Systems",            "Fourier, Laplace, Z-transform — theory + PYQs",       "learn",    75, 5),
        (6, "Control Systems",              "Transfer functions, Bode plot, stability",             "learn",    75, 6),
        (7, "Engineering Mathematics",      "Linear algebra, calculus, probability",                "learn",    60, 7),
        (8, "Aptitude & Reasoning",         "Quant, verbal, logical — 2hr daily practice",         "practice", 50, 8),
        (9, "Communication Systems",        "AM, FM, digital comms — study + notes",               "learn",    60, 9),
        (10,"Electromagnetics",             "Maxwell equations, transmission lines, waveguides",    "learn",    75, 10),
        (12,"Full Syllabus Revision 1",     "Quick notes revision of all subjects",                "practice", 75, 11),
        (14,"GATE Mock Test 1",             "Full 3-hour mock test under exam conditions",          "practice", 100,12),
        (16,"Weak Area Deep Dive",          "Identify weak topics from mock, revise deeply",        "learn",    75, 13),
        (18,"GATE Mock Test 2",             "Second full mock test + detailed analysis",            "practice", 100,14),
        (20,"Final Revision & Exam",        "Last week revision + appear for GATE",                 "apply",    150,15),
    ]
    for week, title, desc, mtype, xp, order in gate_ece_milestones:
        db.add(RoadmapMilestone(roadmap_id=r2.id, week_number=week,
                                title=title, description=desc,
                                milestone_type=mtype, xp_reward=xp, order_index=order))

    # CSE-AIML → ML Career
    r3 = Roadmap(branch="CSE-AIML", goal_id=ml_goal.id,
                 title="CSE-AIML → ML Engineer Roadmap",
                 description="A 16-week plan to become job-ready as a Machine Learning Engineer.",
                 total_weeks=16)
    db.add(r3)
    db.flush()

    ml_milestones = [
        (1, "Python for Data Science",      "NumPy, Pandas, Matplotlib — hands-on practice",       "learn",    50, 1),
        (2, "Mathematics for ML",           "Linear algebra, calculus, probability fundamentals",   "learn",    60, 2),
        (3, "Machine Learning Basics",      "Regression, classification, clustering — sklearn",     "learn",    75, 3),
        (4, "First Kaggle Competition",     "Join a beginner Kaggle comp and submit",               "build",    100,4),
        (5, "Deep Learning Fundamentals",   "Neural networks, backprop, activation functions",      "learn",    75, 5),
        (6, "CNNs and Image Data",          "Build an image classifier with TensorFlow/PyTorch",    "build",    100,6),
        (7, "NLP Basics",                   "Tokenization, embeddings, text classification",        "learn",    75, 7),
        (8, "End-to-End ML Project",        "Data → model → deployment. Host on HuggingFace.",      "build",    120,8),
        (9, "SQL for Data Science",         "Joins, aggregations, window functions — 30 problems",  "practice", 60, 9),
        (10,"ML System Design",             "Feature stores, model serving, MLOps basics",          "learn",    75, 10),
        (12,"Build ML Portfolio",           "3 projects on GitHub with clear READMEs",              "build",    120,11),
        (14,"Apply to ML Internships",      "Apply to 10 ML/data roles with tailored resume",       "apply",    100,12),
        (16,"Mock ML Interview",            "Technical ML interview + coding round practice",        "practice", 100,13),
    ]
    for week, title, desc, mtype, xp, order in ml_milestones:
        db.add(RoadmapMilestone(roadmap_id=r3.id, week_number=week,
                                title=title, description=desc,
                                milestone_type=mtype, xp_reward=xp, order_index=order))

    db.commit()
    print("  ✓ 3 roadmaps seeded (CSE-FAANG, ECE-GATE, CSE-AIML-ML)")

    # ── OPPORTUNITIES ───────────────────────────────────────
    python_id = skills["Python"].id
    dsa_id    = skills["Data Structures"].id
    algo_id   = skills["Algorithms"].id
    ml_id     = skills["Machine Learning"].id
    react_id  = skills["React"].id
    sql_id    = skills["SQL"].id
    verilog_id= skills["Verilog"].id
    matlab_id = skills["MATLAB"].id
    cad_id    = skills["AutoCAD"].id
    git_id    = skills["Git"].id

    opportunities_data = [
        {
            "title": "SDE Intern",
            "company": "Google Summer of Code",
            "type": "internship",
            "required_skills": {str(python_id): 0.8, str(dsa_id): 0.9, str(git_id): 0.6},
            "branch_relevant": "CSE,IT,CSE-AIML",
            "goal_relevant": "FAANG / Product Company Placement",
            "external_url": "https://summerofcode.withgoogle.com",
            "deadline": "March 2026",
            "description": "Open source internship program by Google. Work on real projects.",
        },
        {
            "title": "ML Engineer Intern",
            "company": "Microsoft Research",
            "type": "internship",
            "required_skills": {str(python_id): 0.8, str(ml_id): 0.7, str(sql_id): 0.5},
            "branch_relevant": "CSE,CSE-AIML",
            "goal_relevant": "Machine Learning / AI Career",
            "external_url": "https://careers.microsoft.com",
            "deadline": "April 2026",
            "description": "Research internship in AI/ML team.",
        },
        {
            "title": "Full Stack Dev Intern",
            "company": "Internshala Startup",
            "type": "internship",
            "required_skills": {str(react_id): 0.6, str(python_id): 0.5, str(sql_id): 0.4},
            "branch_relevant": "CSE,IT,CSE-AIML",
            "goal_relevant": "Freelancing",
            "external_url": "https://internshala.com",
            "deadline": "Rolling",
            "description": "Build and ship features for a growing startup.",
        },
        {
            "title": "Smart India Hackathon 2026",
            "company": "Government of India",
            "type": "hackathon",
            "required_skills": {str(python_id): 0.5, str(git_id): 0.4},
            "branch_relevant": "ALL",
            "goal_relevant": "ALL",
            "external_url": "https://sih.gov.in",
            "deadline": "August 2026",
            "description": "National hackathon open to all engineering branches.",
        },
        {
            "title": "VLSI Design Intern",
            "company": "Texas Instruments India",
            "type": "internship",
            "required_skills": {str(verilog_id): 0.8, str(matlab_id): 0.5},
            "branch_relevant": "ECE",
            "goal_relevant": "VLSI / Chip Design",
            "external_url": "https://ti.com/careers",
            "deadline": "February 2026",
            "description": "Work on chip design and verification projects.",
        },
        {
            "title": "Mechanical Design Intern",
            "company": "L&T Construction",
            "type": "internship",
            "required_skills": {str(cad_id): 0.7, str(matlab_id): 0.4},
            "branch_relevant": "Mechanical",
            "goal_relevant": "Core Mechanical / Manufacturing",
            "external_url": "https://lntecc.com/careers",
            "deadline": "May 2026",
            "description": "CAD-based design internship in construction machinery division.",
        },
        {
            "title": "Kaggle ML Competition — Tabular Playground",
            "company": "Kaggle",
            "type": "competition",
            "required_skills": {str(python_id): 0.6, str(ml_id): 0.6, str(sql_id): 0.4},
            "branch_relevant": "CSE,CSE-AIML,IT",
            "goal_relevant": "Machine Learning / AI Career",
            "external_url": "https://kaggle.com/competitions",
            "deadline": "Monthly",
            "description": "Monthly ML competition on structured data. Great for portfolio.",
        },
        {
            "title": "Data Analyst Intern",
            "company": "Flipkart",
            "type": "internship",
            "required_skills": {str(sql_id): 0.8, str(python_id): 0.6, str(ml_id): 0.4},
            "branch_relevant": "CSE,IT,CSE-AIML",
            "goal_relevant": "Machine Learning / AI Career",
            "external_url": "https://careers.flipkart.com",
            "deadline": "March 2026",
            "description": "Analyse large datasets to drive business decisions at Flipkart.",
        },
    ]
    for o in opportunities_data:
        db.add(Opportunity(**o))
    db.commit()
    print(f"  ✓ {len(opportunities_data)} opportunities seeded")

    # ── RESOURCES ───────────────────────────────────────────
    resources_data = [
        ("CS50 by Harvard",                 "course",    "https://cs50.harvard.edu",                         skills["Python"].id,           "ALL",          "ALL", "Harvard/edX",    True),
        ("NeetCode DSA Roadmap",            "video",     "https://neetcode.io",                              skills["Data Structures"].id,   "CSE,IT",       "FAANG / Product Company Placement", "NeetCode", True),
        ("freeCodeCamp Full Stack",         "course",    "https://freecodecamp.org",                         skills["React"].id,             "CSE,IT",       "ALL", "freeCodeCamp",   True),
        ("fast.ai Deep Learning",           "course",    "https://fast.ai",                                  skills["Deep Learning"].id,     "CSE,CSE-AIML", "Machine Learning / AI Career", "fast.ai", True),
        ("GATE Smashers ECE YouTube",       "video",     "https://youtube.com/@GateSmashers",                skills["Digital Electronics"].id,"ECE",          "GATE Preparation", "YouTube", True),
        ("NPTEL NOC — Digital Circuits",    "course",    "https://nptel.ac.in",                              skills["Digital Electronics"].id,"ECE",          "GATE Preparation", "NPTEL", True),
        ("NPTEL Power Systems",             "course",    "https://nptel.ac.in",                              skills["Power Systems"].id,     "EEE",          "PSU Jobs (Power Sector)", "NPTEL", True),
        ("roadmap.sh Backend Developer",    "article",   "https://roadmap.sh/backend",                       skills["System Design"].id,     "CSE,IT",       "FAANG / Product Company Placement", "roadmap.sh", True),
        ("LeetCode Top 150",                "problem-set","https://leetcode.com/studyplan/top-interview-150/",skills["Algorithms"].id,       "CSE,IT",       "FAANG / Product Company Placement", "LeetCode", True),
        ("Kaggle Learn — ML",               "course",    "https://kaggle.com/learn",                         skills["Machine Learning"].id,  "CSE,CSE-AIML", "Machine Learning / AI Career", "Kaggle", True),
        ("The Odin Project",                "course",    "https://theodinproject.com",                       skills["JavaScript"].id,        "CSE,IT",       "Freelancing", "The Odin Project", True),
        ("NPTEL Thermodynamics",            "course",    "https://nptel.ac.in",                              skills["Thermodynamics"].id,    "Mechanical",   "Core Mechanical / Manufacturing", "NPTEL", True),
        ("SolidWorks Tutorials",            "video",     "https://youtube.com/solidworks+tutorial",          skills["SolidWorks"].id,        "Mechanical",   "Core Mechanical / Manufacturing", "YouTube", True),
        ("MIT OpenCourseWare Linear Algebra","course",   "https://ocw.mit.edu/18-06",                        skills["Machine Learning"].id,  "CSE,CSE-AIML", "Machine Learning / AI Career", "MIT OCW", True),
    ]
    for title, rtype, url, skill_id, branch, goal, source, is_free in resources_data:
        db.add(Resource(title=title, type=rtype, url=url, skill_id=skill_id,
                        branch_relevant=branch, goal_relevant=goal,
                        source=source, is_free=is_free))
    db.commit()
    print(f"  ✓ {len(resources_data)} resources seeded")

    # ── DEMO PLACEMENT OFFICER ACCOUNT ──────────────────────
    officer = User(
        name="Placement Officer",
        email="placement@college.edu",
        password_hash=hash_password("placement123"),
        branch="Admin",
        semester=0,
        is_placement_officer=True
    )
    db.add(officer)
    db.commit()
    print("  ✓ Demo placement officer account created (placement@college.edu / placement123)")

    print("\nDatabase seeded successfully!")
    db.close()

if __name__ == "__main__":
    seed()