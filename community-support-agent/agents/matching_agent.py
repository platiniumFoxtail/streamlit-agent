"""
Matching Agent for AI Community Support Navigator.

Ranks candidate organizations based on relevance to the user's needs.
Calculates match scores (0-100) considering category, services,
eligibility, emergency availability, and accessibility.

Follows Google ADK agent architecture patterns.
"""

import re
import time
import logging
from typing import Any, Dict, List, Tuple

from agents.memory import SharedMemory

logger = logging.getLogger("matching_agent")


class MatchingAgent:
    """
    Ranks and scores candidate resources based on relevance.
    
    Scoring factors (0-100 total):
    - Category match: 0-30 points
    - Service keyword match: 0-25 points
    - City match: 0-15 points
    - Emergency availability: 0-10 points
    - Eligibility fit: 0-10 points
    - Accessibility & languages: 0-10 points
    
    Follows Google ADK architecture with shared memory communication.
    """

    name = "MatchingAgent"
    description = "Ranks organizations by relevance and calculates match scores"

    def __init__(self, memory: SharedMemory):
        """
        Initialize the Matching Agent.
        
        Args:
            memory: Shared memory instance for inter-agent communication.
        """
        self.memory = memory
        logger.info(f"{self.name} initialized")

    def run(self) -> List[Dict[str, Any]]:
        """
        Score and rank the candidate resources from shared memory.
        
        Returns:
            List of resources sorted by match score (descending),
            each with a 'match_score' field added.
        """
        start_time = time.time()
        self.memory.set_workflow_status(self.name, "running")
        self.memory.log_agent_action(self.name, "started", "Scoring candidate resources")

        try:
            # Get data from shared memory
            intent = self.memory.get("parsed_intent")
            candidates = self.memory.get("search_results", [])

            if not intent:
                raise ValueError("No parsed intent found in memory")
            if not candidates:
                raise ValueError("No search results found in memory")

            # Score each candidate
            scored_results = []
            for resource in candidates:
                score, breakdown = self._calculate_score(resource, intent)
                scored_resource = resource.copy()
                scored_resource["match_score"] = score
                scored_resource["score_breakdown"] = breakdown
                scored_results.append(scored_resource)

            # Sort by score descending
            scored_results.sort(key=lambda x: x["match_score"], reverse=True)

            # Take top results (max 20)
            top_results = scored_results[:20]

            # Store in shared memory
            self.memory.set("ranked_results", top_results, self.name)

            duration_ms = (time.time() - start_time) * 1000
            top_score = top_results[0]["match_score"] if top_results else 0
            self.memory.log_agent_action(
                self.name, "completed",
                f"Ranked {len(top_results)} results. Top score: {top_score}",
                duration_ms,
            )
            self.memory.set_workflow_status(self.name, "completed")

            logger.info(
                f"{self.name} completed in {duration_ms:.0f}ms: "
                f"{len(top_results)} ranked results"
            )
            return top_results

        except Exception as e:
            self.memory.set_workflow_status(self.name, "error")
            self.memory.add_error(self.name, str(e))
            logger.error(f"{self.name} error: {e}")
            raise

    def _calculate_score(self, resource: Dict, intent: Dict) -> Tuple[int, Dict]:
        """
        Calculate the match score for a resource.
        
        Args:
            resource: The resource dictionary to score.
            intent: The parsed intent from the Intent Analysis Agent.
        
        Returns:
            Tuple of (total_score, score_breakdown_dict).
        """
        breakdown = {
            "category": 0,
            "services": 0,
            "city": 0,
            "emergency": 0,
            "eligibility": 0,
            "accessibility": 0,
        }

        categories = intent.get("categories", [])
        city = intent.get("city")
        is_emergency = intent.get("is_emergency", False)
        keywords = intent.get("keywords", [])
        needs = intent.get("needs", [])

        # --- Category Match (0-30 points) ---
        resource_category = resource.get("category", "").lower()
        for i, cat in enumerate(categories):
            if cat.lower() == resource_category:
                # Primary category gets full points, secondary gets less
                breakdown["category"] = max(30 - (i * 8), 10)
                break
            elif cat.lower() in resource_category or resource_category in cat.lower():
                breakdown["category"] = max(20 - (i * 5), 5)
                break

        # Also check tags for category relevance
        resource_tags = " ".join(resource.get("tags", [])).lower()
        for cat in categories:
            cat_words = cat.lower().split()
            for word in cat_words:
                if word in resource_tags and breakdown["category"] < 10:
                    breakdown["category"] += 3

        # --- Service Keyword Match (0-25 points) ---
        services_text = " ".join(resource.get("services", [])).lower()
        description_text = resource.get("description", "").lower()
        combined_text = f"{services_text} {description_text} {resource_tags}"

        service_score = 0
        matched_keywords = 0
        for keyword in keywords:
            if keyword.lower() in combined_text:
                service_score += 3
                matched_keywords += 1
        for need in needs:
            need_words = need.lower().split()
            for word in need_words:
                if word in combined_text:
                    service_score += 2

        breakdown["services"] = min(service_score, 25)

        # --- City Match (0-15 points) ---
        if city:
            resource_city = resource.get("city", "").lower()
            if resource_city == city.lower():
                breakdown["city"] = 15
            elif city.lower() in resource_city:
                breakdown["city"] = 10

        # --- Emergency Availability (0-10 points) ---
        if is_emergency:
            if resource.get("emergency", False):
                breakdown["emergency"] = 10
            # Check for 24/7 availability
            hours = resource.get("opening_hours", "").lower()
            if "24/7" in hours or "24 hours" in hours:
                breakdown["emergency"] = max(breakdown["emergency"], 8)
        else:
            # Small bonus for emergency resources even in non-emergency queries
            if resource.get("emergency", False):
                breakdown["emergency"] = 3

        # --- Eligibility Fit (0-10 points) ---
        eligibility = resource.get("eligibility", "").lower()
        if "all" in eligibility or "open to" in eligibility or "no requirements" in eligibility:
            breakdown["eligibility"] = 8
        elif "walk-in" in eligibility:
            breakdown["eligibility"] = 7

        # Check for specific eligibility matches
        query_lower = intent.get("original_query", "").lower()
        if "veteran" in query_lower and "veteran" in eligibility:
            breakdown["eligibility"] = 10
        elif "senior" in query_lower and ("senior" in eligibility or "60" in eligibility):
            breakdown["eligibility"] = 10
        elif "child" in query_lower or "youth" in query_lower:
            if "child" in eligibility or "youth" in eligibility:
                breakdown["eligibility"] = 10
        else:
            # General fit bonus
            if breakdown["eligibility"] == 0:
                breakdown["eligibility"] = 4

        # --- Accessibility & Languages (0-10 points) ---
        languages = resource.get("languages", [])
        accessibility = resource.get("accessibility", [])

        lang_score = min(len(languages) * 2, 5)
        access_score = min(len(accessibility) * 2, 5)
        breakdown["accessibility"] = lang_score + access_score

        # Calculate total
        total = sum(breakdown.values())
        total = min(total, 100)  # Cap at 100

        return total, breakdown
