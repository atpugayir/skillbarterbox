import os, re, random
from typing import Dict, List, Optional
from openai import OpenAI

class SkillBarterChatbot:
    """AI Chatbot for SkillBarterBox"""

    def __init__(self, use_openai: bool = False, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.use_openai = use_openai and self.api_key
        self.conversation_history = []

        if self.use_openai:
            try:
                self.openai_client = OpenAI(api_key=self.api_key)
                print("✅ OpenAI API initialized.")
            except Exception as e:
                print("❌ OpenAI error:", e)
                self.use_openai = False
        else:
            print("⚙️ Running in rule-based mode.")

        self.intent_patterns = {
            "greeting": [r"\bhello\b", r"\bhi\b", r"hey"],
            "find_match": [r"find.*match", r"who.*teach", r"connect.*learn"],
            "how_it_works": [r"how.*work", r"explain", r"use platform"],
            "skills": [r"what.*skill", r"popular skills"],
            "thanks": [r"thanks", r"thank you"],
            "farewell": [r"bye", r"see you"],
        }

        self.responses = {
            "greeting": ["Hello {user_name}! Ready to learn or teach today?"],
            "find_match": [
                "Based on your profile, I can find people who want to learn {skills_to_teach} "
                "and teach you {skills_to_learn}. Want me to show matches?"
            ],
            "how_it_works": [
                "SkillBarterBox connects learners and teachers. Add your skills and get AI-recommended matches instantly!"
            ],
            "skills": ["Some trending skills are Python, React, Design, and AI."],
            "thanks": ["You're welcome! Would you like to find new matches?"],
            "farewell": ["Goodbye! Keep growing your skills."],
            "default": ["I can help find matches or explain how SkillBarterBox works."],
        }

    def detect_intent(self, message: str) -> str:
        message = message.lower()
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, message):
                    return intent
        return "default"

    def get_rule_based_response(self, message: str, user_context: Optional[Dict]) -> str:
        intent = self.detect_intent(message)
        template = random.choice(self.responses.get(intent, self.responses["default"]))
        if user_context:
            return template.format(
                user_name=user_context.get("name", "there"),
                skills_to_teach=", ".join(user_context.get("skills_to_teach", [])),
                skills_to_learn=", ".join(user_context.get("skills_to_learn", []))
            )
        return template.format(user_name="there", skills_to_teach="your skills", skills_to_learn="new skills")

    def get_openai_response(self, message: str, user_context: Optional[Dict]) -> str:
        try:
            system_prompt = (
                "You are SkillBarterBox's helpful assistant. "
                "Help users find ideal matches based on skills to teach and learn."
            )
            if user_context:
                system_prompt += (
                    f"\nUser: {user_context.get('name')}\n"
                    f"Skills to teach: {', '.join(user_context.get('skills_to_teach', []))}\n"
                    f"Skills to learn: {', '.join(user_context.get('skills_to_learn', []))}\n"
                )
            self.conversation_history.append({"role": "user", "content": message})
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": system_prompt}] + self.conversation_history[-10:],
                max_tokens=200,
                temperature=0.7,
            )
            reply = response.choices[0].message.content
            self.conversation_history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            print("⚠️ LLM error:", e)
            return self.get_rule_based_response(message, user_context)

    def chat(self, message: str, user_context: Optional[Dict] = None) -> Dict:
        intent = self.detect_intent(message)
        if self.use_openai:
            response = self.get_openai_response(message, user_context)
        else:
            response = self.get_rule_based_response(message, user_context)
        suggestions = self._generate_suggestions(intent)
        return {"response": response, "intent": intent, "suggestions": suggestions}

    def _generate_suggestions(self, intent: str) -> List[str]:
        return {
            "greeting": ["Find matches", "Popular skills"],
            "find_match": ["Show my matches", "Add new skills"],
            "how_it_works": ["Find people", "Update profile"],
        }.get(intent, ["Help", "Main menu"])
