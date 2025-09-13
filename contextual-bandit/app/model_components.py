# app/model_components.py
import time
import random
import requests
import os
import re
import json
import logging
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------- PersonaClassifier ----------
class PersonaClassifier:
    def __init__(self, model_name="meta-llama/llama-4-scout-17b-16e-instruct"):
        self.endpoint = "https://api.groq.com/openai/v1/chat/completions"
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_name = model_name
        self.personas = [
            "Browser",
            "Researcher",
            "Cart Abandoner",
            "Repeat Buyer",
            "Discount Seeker",
            "Urgent Buyer"
        ]
        self.prompt_prefix = (
            "Classify the following user query into one of these personas based on their behavior:\n"
            "1. Browser - The user is casually exploring options. Provide general information, comparisons, or overviews to support their browsing behavior.\n"
            "2. Researcher - The user is in research mode. Provide detailed, in-depth explanations or multiple references to support investigation and decision-making.\n"
            "3. Cart Abandoner - The user showed purchase intent but hesitated. Surface benefits, urgency, or reassurance to reduce drop-off and encourage conversion.\n"
            "4. Repeat Buyer - The user is a loyal customer. Use friendly tone, suggest related products/services, and acknowledge prior purchases if possible.\n"
            "5. Discount Seeker - The user is price-sensitive. Emphasize deals, ongoing discounts, bundled offers, or coupons to drive conversions.\n"
            "6. Urgent Buyer - The user has strong purchase urgency. Prioritize quick, confident, and actionable responses to help them check out fast.\n"
        )

    def classify(self, user_query):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        messages = [
            {"role": "user", "content": f"{self.prompt_prefix}\nQuery: {user_query}\nPersona:"}
        ]
        try:
            response = requests.post(
                self.endpoint,
                headers=headers,
                json={"model": self.model_name, "messages": messages},
                timeout=10
            )
            response.raise_for_status()
            output_text = response.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            for persona in self.personas:
                if persona.lower() in output_text.lower():
                    return persona
        except Exception as e:
            logger.exception("Classifier call failed, defaulting to 'Browser'")
        return "Browser"  # safe default

# ---------- FeatureExtractor ----------
class FeatureExtractor:
    def __init__(self, model_name="meta-llama/llama-4-scout-17b-16e-instruct"):
        self.endpoint = "https://api.groq.com/openai/v1/chat/completions"
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_name = model_name

    def extract(self, user_query):
        prompt = f"""
        You are an intelligent assistant that extracts structured features from a user's shopping or product-related query.

        Extract the following information:

        1. is_urgent: true if the user expresses urgency (e.g., 'today', 'asap', 'urgent', 'now')
        2. wants_discount: true if the user asks for a discount, coupon, promo, or price reduction
        3. product: the specific product name mentioned (e.g., phone, jacket, laptop etc)
        4. product_category: broader product category (e.g., electronics, apparel, groceries)
        5. quantity_requested: number of units the user wants (default is 1)
        6. has_time_constraint: true if user specifies a deadline or delivery urgency
        7. is_repeat_intent: true if the user says they are buying the same item again
        8. is_confused: true if the user seems unsure, hesitant, or is asking for help comparing
        9. urgency_level: integer from 0 to 3 (0 = no urgency, 3 = very urgent)
        10. emotion_tone: user's dominant tone (e.g., curious, urgent, confused, excited)
        11. budget_mentioned: true if a price limit is explicitly stated (e.g., under $500)
        12. intent_stage: one of: "explore", "compare", "ready_to_buy"

        Respond in pure JSON format only, using this exact schema and field names.

        User Query: {user_query}
        """
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            response = requests.post(
                self.endpoint,
                headers=headers,
                json={"model": self.model_name, "messages": [{"role": "user", "content": prompt}]},
                timeout=10
            )
            response.raise_for_status()
            output_text = response.json().get("choices", [{}])[0].get("message", {}).get("content", "{}").strip()
            cleaned_text = re.sub(r"^```(?:json)?|```$", "", output_text.strip(), flags=re.MULTILINE).strip()
            features = json.loads(cleaned_text)
        except Exception as e:
            logger.exception("Feature extraction failed, using defaults")
            features = {}

        enriched_defaults = {
            "is_urgent": False,
            "wants_discount": False,
            "product": "unknown",
            "product_category": "unknown",
            "quantity_requested": 1,
            "has_time_constraint": False,
            "is_repeat_intent": False,
            "is_confused": False,
            "urgency_level": 0,
            "emotion_tone": "neutral",
            "budget_mentioned": False,
            "intent_stage": "explore"
        }
        for key in enriched_defaults:
            features.setdefault(key, enriched_defaults[key])
        return features

# ---------- ActionMapper ----------
class ActionMapper:
    def __init__(self):
        self.actions = [
            "Provide Discount Code",
            "Show Similar Products",
            "Show Product Details",
            "Show Customer Reviews",
            "Compare with Alternative",
            "Offer Free Shipping",
            "Provide Delivery Time",
            "Check Stock Availability",
            "Initiate Checkout (Buy Now)",
            "Save to Wishlist/Cart",
            "Chat with Human Expert",
            "Show Related Accessories",
            "Offer Loyalty Benefits",
            "Display Current Promotions",
            "Provide Return Policy Info",
            "Ask Clarifying Question"
        ]
        self.persona_to_actions = {
            "Browser": ["Show Similar Products", "Display Current Promotions", "Save to Wishlist/Cart",
                        "Ask Clarifying Question", "Show Related Accessories"],
            "Researcher": ["Show Product Details", "Show Customer Reviews", "Compare with Alternative",
                           "Chat with Human Expert", "Provide Return Policy Info"],
            "Cart Abandoner": ["Provide Discount Code", "Offer Free Shipping", "Show Customer Reviews",
                               "Chat with Human Expert", "Initiate Checkout (Buy Now)"],
            "Repeat Buyer": ["Offer Loyalty Benefits", "Provide Discount Code", "Offer Free Shipping",
                             "Show Related Accessories", "Display Current Promotions"],
            "Discount Seeker": ["Provide Discount Code", "Display Current Promotions", "Compare with Alternative",
                                "Show Related Accessories", "Offer Loyalty Benefits"],
            "Urgent Buyer": ["Check Stock Availability", "Provide Delivery Time", "Initiate Checkout (Buy Now)",
                             "Offer Free Shipping", "Chat with Human Expert"]
        }

    def map_actions(self, persona):
        return self.persona_to_actions.get(persona, self.actions)

# ---------- EpsilonGreedyBandit ----------
class EpsilonGreedyBandit:
    def __init__(self, epsilon=0.1):
        self.epsilon = epsilon
        self.action_values = {}  # {(persona, action): [total_reward, count]}

    def select_top_k_actions(self, features, candidate_actions, k=3):
        persona = features.get("persona")
        if random.random() < self.epsilon:
            return random.sample(candidate_actions, min(k, len(candidate_actions)))

        action_estimates = []
        for action in candidate_actions:
            key = (persona, action)
            total_reward, count = self.action_values.get(key, (0, 0))
            avg_reward = total_reward / count if count > 0 else 0
            action_estimates.append((avg_reward, action))
        action_estimates.sort(reverse=True)
        top_k = [action for _, action in action_estimates[:k]]
        # fill with random if needed
        while len(top_k) < k:
            missing = random.choice(candidate_actions)
            if missing not in top_k:
                top_k.append(missing)
        return top_k

    def update(self, features, action, reward):
        key = (features.get("persona"), action)
        total_reward, count = self.action_values.get(key, (0, 0))
        total_reward += reward
        count += 1
        self.action_values[key] = (total_reward, count)
