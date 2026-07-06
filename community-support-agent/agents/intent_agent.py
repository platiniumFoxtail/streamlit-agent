"""
Intent Analysis Agent for AI Community Support Navigator.

Analyzes the user's natural language request and extracts structured intent:
- City identification
- Category detection
- Urgency assessment
- Specific needs extraction

Uses rule-based NLP matching (offline, no API keys required).
Follows Google ADK agent architecture patterns.
"""

import re
import time
import logging
from typing import Any, Dict, List, Optional

from agents.memory import SharedMemory

logger = logging.getLogger("intent_agent")


# ============================================================
# CATEGORY KEYWORDS MAPPING
# ============================================================

CATEGORY_KEYWORDS = {
    "Food Bank": [
        "food", "hungry", "hunger", "meals", "eat", "eating", "groceries",
        "pantry", "nutrition", "starving", "feed", "snap", "food stamps",
        "food bank", "food assistance", "food insecurity", "nourishment",
    ],
    "Shelter": [
        "shelter", "housing", "homeless", "sleep", "bed", "roof",
        "evicted", "eviction", "unhoused", "streets", "tent",
        "transitional housing", "emergency housing", "place to stay",
    ],
    "Mental Health": [
        "mental health", "depression", "anxiety", "counseling", "therapy",
        "therapist", "psychiatric", "suicide", "crisis", "stress",
        "trauma", "ptsd", "emotional", "wellness", "psychologist",
        "counselor", "bipolar", "addiction", "substance abuse",
    ],
    "Legal Aid": [
        "legal", "lawyer", "attorney", "court", "law", "rights",
        "eviction defense", "immigration", "custody", "divorce",
        "tenant rights", "discrimination", "lawsuit", "legal help",
        "pro bono", "asylum", "daca", "deportation",
    ],
    "Employment": [
        "job", "employment", "career", "work", "hire", "resume",
        "interview", "training", "skill", "unemployed", "laid off",
        "fired", "lost my job", "job search", "workforce",
        "certification", "apprentice", "vocational",
    ],
    "Disaster Relief": [
        "disaster", "flood", "fire", "hurricane", "tornado", "earthquake",
        "storm", "emergency relief", "fema", "evacuation", "recovery",
        "rebuild", "natural disaster", "wildfire", "displaced",
    ],
    "Senior Support": [
        "senior", "elderly", "aging", "older", "retirement", "medicare",
        "senior center", "meals on wheels", "caregiver", "elder care",
        "aging in place", "geriatric", "senior services",
    ],
    "Youth Programs": [
        "youth", "teen", "teenager", "child", "children", "kid",
        "after school", "after-school", "tutoring", "mentoring",
        "summer camp", "college prep", "ged", "young people",
        "boys and girls", "juvenile", "student",
    ],
    "Financial Assistance": [
        "financial", "money", "rent", "utility", "bills", "assistance",
        "aid", "poverty", "income", "debt", "budget", "bankrupt",
        "foreclosure", "rent help", "utility assistance", "financial help",
        "cash assistance", "emergency funds", "tax",
    ],
    "Blood Donation": [
        "blood", "donation", "donor", "plasma", "platelet", "transfusion",
        "blood drive", "blood bank", "give blood", "donate blood",
        "bone marrow",
    ],
}

# ============================================================
# CITY ALIASES
# ============================================================

CITY_ALIASES = {
    "new york": "New York",
    "nyc": "New York",
    "new york city": "New York",
    "manhattan": "New York",
    "brooklyn": "New York",
    "bronx": "New York",
    "los angeles": "Los Angeles",
    "la": "Los Angeles",
    "l.a.": "Los Angeles",
    "chicago": "Chicago",
    "houston": "Houston",
    "phoenix": "Phoenix",
    "philadelphia": "Philadelphia",
    "philly": "Philadelphia",
    "san antonio": "San Antonio",
    "san diego": "San Diego",
    "dallas": "Dallas",
    "san jose": "San Jose",
}

# Known city names for detection
KNOWN_CITIES = [
    "New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
    "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose",
]

# ============================================================
# URGENCY KEYWORDS
# ============================================================

HIGH_URGENCY_KEYWORDS = [
    "emergency", "urgent", "immediately", "now", "tonight", "today",
    "crisis", "danger", "desperate", "asap", "right now", "help me",
    "life threatening", "suicide", "domestic violence", "abuse",
    "homeless tonight", "starving", "no food", "nowhere to go",
]

MEDIUM_URGENCY_KEYWORDS = [
    "soon", "quickly", "need", "struggling", "difficult", "trouble",
    "worried", "concerned", "can't afford", "running out", "behind on",
    "lost", "facing",
]


class IntentAnalysisAgent:
    """
    Analyzes user requests to extract structured intent.
    
    This agent identifies:
    - The user's city/location
    - Relevant resource categories
    - Urgency level (low/medium/high)
    - Specific needs and keywords
    
    Follows Google ADK agent architecture with tool usage and memory.
    """

    name = "IntentAnalysisAgent"
    description = "Analyzes user queries to identify location, needs, urgency, and relevant categories"

    def __init__(self, memory: SharedMemory):
        """
        Initialize the Intent Analysis Agent.
        
        Args:
            memory: Shared memory instance for inter-agent communication.
        """
        self.memory = memory
        logger.info(f"{self.name} initialized")

    def run(self, user_request: str) -> Dict[str, Any]:
        """
        Analyze the user's request and produce structured intent.
        
        Args:
            user_request: The raw user query string.
        
        Returns:
            Dictionary containing parsed intent with city, categories,
            urgency, needs, and keywords.
        """
        start_time = time.time()
        self.memory.set_workflow_status(self.name, "running")
        self.memory.log_agent_action(self.name, "started", f"Analyzing: {user_request[:100]}")

        try:
            # Step 1: Identify city
            city = self._identify_city(user_request)

            # Step 2: Identify categories
            categories = self._identify_categories(user_request)

            # Step 3: Assess urgency
            urgency = self._assess_urgency(user_request)

            # Step 4: Extract specific needs
            needs = self._extract_needs(user_request, categories)

            # Step 5: Check if emergency services needed
            is_emergency = urgency == "high" or self._check_emergency(user_request)

            # Build structured intent
            intent = {
                "original_query": user_request,
                "city": city,
                "categories": categories,
                "urgency": urgency,
                "is_emergency": is_emergency,
                "needs": needs,
                "keywords": self._extract_keywords(user_request),
            }

            # Store in shared memory
            self.memory.set("parsed_intent", intent, self.name)

            duration_ms = (time.time() - start_time) * 1000
            self.memory.log_agent_action(
                self.name, "completed",
                f"City: {city}, Categories: {categories}, Urgency: {urgency}",
                duration_ms,
            )
            self.memory.set_workflow_status(self.name, "completed")

            logger.info(f"{self.name} completed in {duration_ms:.0f}ms")
            return intent

        except Exception as e:
            self.memory.set_workflow_status(self.name, "error")
            self.memory.add_error(self.name, str(e))
            logger.error(f"{self.name} error: {e}")
            raise

    def _identify_city(self, text: str) -> Optional[str]:
        """Identify the city from the user's request."""
        text_lower = text.lower()

        # Check aliases first (handles "NYC", "LA", "Philly" etc.)
        for alias, city in CITY_ALIASES.items():
            # Use word boundary matching to avoid false positives
            pattern = r'\b' + re.escape(alias) + r'\b'
            if re.search(pattern, text_lower):
                return city

        # Check full city names
        for city in KNOWN_CITIES:
            if city.lower() in text_lower:
                return city

        return None

    def _identify_categories(self, text: str) -> List[str]:
        """Identify relevant resource categories from the request."""
        text_lower = text.lower()
        category_scores = {}

        for category, keywords in CATEGORY_KEYWORDS.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    # Multi-word keywords get higher score
                    score += len(keyword.split())
            if score > 0:
                category_scores[category] = score

        # Sort by score and return categories
        sorted_cats = sorted(category_scores.items(), key=lambda x: x[1], reverse=True)
        categories = [cat for cat, _ in sorted_cats]

        # If no categories found, try broader matching
        if not categories:
            categories = ["Financial Assistance"]  # Default fallback

        return categories

    def _assess_urgency(self, text: str) -> str:
        """Assess the urgency level of the request."""
        text_lower = text.lower()

        for keyword in HIGH_URGENCY_KEYWORDS:
            if keyword in text_lower:
                return "high"

        for keyword in MEDIUM_URGENCY_KEYWORDS:
            if keyword in text_lower:
                return "medium"

        return "low"

    def _extract_needs(self, text: str, categories: List[str]) -> List[str]:
        """Extract specific needs from the request."""
        needs = []
        text_lower = text.lower()

        need_patterns = {
            "food assistance": ["food", "hungry", "meals", "eat", "groceries"],
            "housing support": ["shelter", "housing", "homeless", "place to stay", "evicted"],
            "mental health services": ["mental health", "counseling", "therapy", "depression", "anxiety"],
            "legal help": ["legal", "lawyer", "attorney", "court", "rights"],
            "employment support": ["job", "work", "employment", "career", "resume"],
            "disaster recovery": ["disaster", "flood", "fire", "storm", "emergency relief"],
            "senior care": ["senior", "elderly", "aging", "older adult"],
            "youth services": ["youth", "teen", "child", "after school", "tutoring"],
            "financial help": ["financial", "rent", "utility", "bills", "money", "debt"],
            "blood donation": ["blood", "donation", "plasma", "donor"],
        }

        for need, keywords in need_patterns.items():
            for keyword in keywords:
                if keyword in text_lower:
                    needs.append(need)
                    break

        if not needs and categories:
            needs = [f"{categories[0].lower()} services"]

        return list(set(needs))

    def _check_emergency(self, text: str) -> bool:
        """Check if the request indicates an emergency situation."""
        text_lower = text.lower()
        emergency_phrases = [
            "emergency", "crisis", "danger", "suicide", "abuse",
            "domestic violence", "homeless tonight", "no food today",
            "life threatening", "nowhere to go", "in danger",
        ]
        return any(phrase in text_lower for phrase in emergency_phrases)

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract significant keywords from the query for search."""
        # Remove common stop words
        stop_words = {
            "i", "me", "my", "we", "our", "you", "your", "the", "a", "an",
            "is", "am", "are", "was", "were", "be", "been", "being",
            "have", "has", "had", "do", "does", "did", "will", "would",
            "could", "should", "may", "might", "can", "shall",
            "in", "on", "at", "to", "for", "of", "with", "by", "from",
            "and", "or", "but", "not", "no", "if", "so", "as", "it",
            "that", "this", "what", "which", "who", "how", "where", "when",
            "there", "here", "just", "also", "very", "really", "some", "any",
        }

        # Tokenize and filter
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]

        return list(dict.fromkeys(keywords))  # Preserve order, remove duplicates
