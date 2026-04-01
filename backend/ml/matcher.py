from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def compute_match(student_vector: dict, required_skills: dict) -> float:
    if not required_skills or not student_vector:
        return 0.0

    all_skills = set(list(student_vector.keys()) + list(required_skills.keys()))
    all_skills = sorted(all_skills)

    student_arr = np.array([student_vector.get(s, 0.0) for s in all_skills]).reshape(1, -1)
    required_arr = np.array([required_skills.get(s, 0.0) for s in all_skills]).reshape(1, -1)

    if np.all(required_arr == 0) or np.all(student_arr == 0):
        return 0.0

    score = cosine_similarity(student_arr, required_arr)[0][0]
    return float(score)