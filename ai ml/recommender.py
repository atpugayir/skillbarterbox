import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple

class SkillRecommender:
    """Finds ideal matches between learners and teachers"""

    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2), stop_words="english")
        self.users_db = []
        self.user_ids = []
        self.skill_matrix = None

    def preprocess_skills(self, skills: List[str]) -> str:
        return ' '.join([s.lower().strip() for s in skills])

    def add_user(self, user: Dict) -> bool:
        required = ["user_id", "skills_to_teach", "skills_to_learn"]
        if not all(f in user for f in required):
            return False
        self.users_db.append(user)
        self.user_ids.append(user["user_id"])
        return True

    def build_skill_matrix(self):
        docs = []
        for u in self.users_db:
            combined = f"{self.preprocess_skills(u['skills_to_teach'])} " \
                       f"{self.preprocess_skills(u['skills_to_teach'])} " \
                       f"{self.preprocess_skills(u['skills_to_learn'])}"
            docs.append(combined)
        self.skill_matrix = self.vectorizer.fit_transform(docs)

    def find_matches(self, user_id: str, top_n: int = 5) -> List[Dict]:
        if user_id not in self.user_ids: return []
        if self.skill_matrix is None: self.build_skill_matrix()
        idx = self.user_ids.index(user_id)
        user = self.users_db[idx]
        sims = cosine_similarity(self.skill_matrix[idx], self.skill_matrix)[0]
        indices = np.argsort(sims)[::-1][1:top_n + 1]
        matches = []
        for i in indices:
            if sims[i] < 0.1: continue
            m = self.users_db[i]
            can_teach_you = list(set(s.lower() for s in m["skills_to_teach"]) &
                                 set(s.lower() for s in user["skills_to_learn"]))
            can_learn_from_you = list(set(s.lower() for s in user["skills_to_teach"]) &
                                      set(s.lower() for s in m["skills_to_learn"]))
            if not can_teach_you and not can_learn_from_you: continue
            matches.append({
                "user_id": m["user_id"],
                "name": m.get("name", "Unknown"),
                "match_score": float(sims[i]),
                "can_teach_you": can_teach_you,
                "can_learn_from_you": can_learn_from_you,
                "location": m.get("location", "N/A"),
            })
        return matches
