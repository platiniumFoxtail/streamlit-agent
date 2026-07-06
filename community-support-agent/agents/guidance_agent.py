"""
Guidance Agent for AI Community Support Navigator.

Generates human-readable explanations for each recommendation,
providing reasoning about why organizations match the user's needs
and offering practical next-step advice.

Follows Google ADK agent architecture patterns.
"""

import time
import logging
from typing import Any, Dict, List

from agents.memory import SharedMemory

logger = logging.getLogger("guidance_agent")


class GuidanceAgent:
    """
    Generates guidance and reasoning for resource recommendations.
    
    This agent:
    - Explains why each resource was recommended
    - Provides practical next-step advice
    - Highlights key services relevant to the user's needs
    - Adds contextual tips based on the resource type
    
    Follows Google ADK architecture with memory-based communication.
    """

    name = "GuidanceAgent"
    description = "Explains recommendations and provides actionable guidance"

    def __init__(self, memory: SharedMemory):
        """
        Initialize the Guidance Agent.
        
        Args:
            memory: Shared memory instance for inter-agent communication.
        """
        self.memory = memory
        logger.info(f"{self.name} initialized")

    def run(self) -> List[Dict[str, Any]]:
        """
        Generate guidance for each ranked recommendation.
        
        Returns:
            List of recommendation dictionaries with added
            'reasoning' and 'next_steps' fields.
        """
        start_time = time.time()
        self.memory.set_workflow_status(self.name, "running")
        self.memory.log_agent_action(self.name, "started", "Generating guidance for recommendations")

        try:
            intent = self.memory.get("parsed_intent")
            ranked_results = self.memory.get("ranked_results", [])

            if not intent:
                raise ValueError("No parsed intent found in memory")
            if not ranked_results:
                raise ValueError("No ranked results found in memory")

            recommendations = []
            for i, resource in enumerate(ranked_results):
                recommendation = resource.copy()

                # Generate reasoning
                recommendation["reasoning"] = self._generate_reasoning(
                    resource, intent, rank=i + 1
                )

                # Generate next steps
                recommendation["next_steps"] = self._generate_next_steps(
                    resource, intent
                )

                # Generate relevance summary
                recommendation["relevance_summary"] = self._generate_relevance_summary(
                    resource, intent
                )

                recommendations.append(recommendation)

            # Store in shared memory
            self.memory.set("recommendations", recommendations, self.name)

            duration_ms = (time.time() - start_time) * 1000
            self.memory.log_agent_action(
                self.name, "completed",
                f"Generated guidance for {len(recommendations)} recommendations",
                duration_ms,
            )
            self.memory.set_workflow_status(self.name, "completed")

            logger.info(f"{self.name} completed in {duration_ms:.0f}ms")
            return recommendations

        except Exception as e:
            self.memory.set_workflow_status(self.name, "error")
            self.memory.add_error(self.name, str(e))
            logger.error(f"{self.name} error: {e}")
            raise

    def _generate_reasoning(self, resource: Dict, intent: Dict, rank: int) -> str:
        """
        Generate a human-readable explanation for the recommendation.
        
        Args:
            resource: The resource dictionary.
            intent: The parsed intent.
            rank: The rank position of this resource.
        
        Returns:
            Reasoning string explaining why this resource was recommended.
        """
        parts = []
        score = resource.get("match_score", 0)
        breakdown = resource.get("score_breakdown", {})
        category = resource.get("category", "")
        city = resource.get("city", "")
        services = resource.get("services", [])
        needs = intent.get("needs", [])

        # Opening statement based on score
        if score >= 80:
            parts.append(f"This is an excellent match for your needs (score: {score}/100).")
        elif score >= 60:
            parts.append(f"This is a strong match for your needs (score: {score}/100).")
        elif score >= 40:
            parts.append(f"This is a good potential match (score: {score}/100).")
        else:
            parts.append(f"This may be a helpful resource (score: {score}/100).")

        # Category relevance
        intent_categories = intent.get("categories", [])
        if category in intent_categories:
            if category == intent_categories[0]:
                parts.append(
                    f"As a {category} organization, it directly addresses your primary need."
                )
            else:
                parts.append(
                    f"As a {category}, it provides relevant supplementary support."
                )

        # City match
        intent_city = intent.get("city")
        if intent_city and city.lower() == intent_city.lower():
            parts.append(f"Located in {city}, making it easily accessible to you.")
        elif not intent_city:
            parts.append(f"Located in {city}.")

        # Service highlights
        matched_services = self._find_matching_services(services, intent)
        if matched_services:
            service_list = ", ".join(matched_services[:3])
            parts.append(f"Key services include: {service_list}.")

        # Emergency note
        if resource.get("emergency", False) and intent.get("is_emergency", False):
            parts.append(
                "⚠️ This organization provides emergency services and can assist "
                "with urgent situations immediately."
            )

        # Eligibility note
        eligibility = resource.get("eligibility", "")
        if "all" in eligibility.lower() or "walk-in" in eligibility.lower():
            parts.append("Open to all community members — no barriers to access.")
        elif eligibility:
            parts.append(f"Eligibility: {eligibility}.")

        # Score breakdown insight
        if breakdown:
            top_factors = sorted(
                breakdown.items(), key=lambda x: x[1], reverse=True
            )[:2]
            factor_names = {
                "category": "category relevance",
                "services": "service alignment",
                "city": "location proximity",
                "emergency": "emergency availability",
                "eligibility": "eligibility fit",
                "accessibility": "accessibility features",
            }
            factors = [
                factor_names.get(f, f) for f, s in top_factors if s > 0
            ]
            if factors:
                parts.append(
                    f"Strongest match factors: {' and '.join(factors)}."
                )

        return " ".join(parts)

    def _generate_next_steps(self, resource: Dict, intent: Dict) -> List[str]:
        """
        Generate practical next-step advice.
        
        Args:
            resource: The resource dictionary.
            intent: The parsed intent.
        
        Returns:
            List of actionable next-step strings.
        """
        steps = []
        category = resource.get("category", "")
        phone = resource.get("phone", "")
        email = resource.get("email", "")
        hours = resource.get("opening_hours", "")
        is_emergency = intent.get("is_emergency", False)

        # Step 1: Contact method
        if is_emergency and phone:
            steps.append(f"Call immediately at {phone} for emergency assistance.")
        elif phone:
            steps.append(f"Call {phone} to schedule an appointment or ask about availability.")
        elif email:
            steps.append(f"Email {email} to inquire about services and eligibility.")

        # Step 2: Category-specific advice
        category_advice = {
            "Food Bank": "Bring a valid ID and proof of address if available. Ask about weekly distribution schedules.",
            "Shelter": "Bring personal identification if available. Arrive early as beds fill quickly. Ask about intake procedures.",
            "Mental Health": "Ask about sliding scale fees and insurance options. First appointments may take 1-2 weeks to schedule.",
            "Legal Aid": "Gather relevant documents (lease, court papers, etc.) before your consultation. Ask about eligibility requirements.",
            "Employment": "Bring an updated resume if you have one. Ask about upcoming job fairs and training programs.",
            "Disaster Relief": "Bring proof of residency and any documentation of disaster damage. Ask about available assistance programs.",
            "Senior Support": "Ask about available programs and whether they can coordinate with other senior services in your area.",
            "Youth Programs": "A parent or guardian may need to be present for enrollment. Ask about scholarships and fee waivers.",
            "Financial Assistance": "Bring recent pay stubs, bills, and bank statements. Ask about all available assistance programs.",
            "Blood Donation": "Eat a healthy meal and stay hydrated before donating. Bring a photo ID to your appointment.",
        }
        if category in category_advice:
            steps.append(category_advice[category])

        # Step 3: Hours
        if hours:
            steps.append(f"Operating hours: {hours}")

        # Step 4: General advice
        steps.append(
            "Ask the organization about any additional community resources they can connect you with."
        )

        return steps

    def _generate_relevance_summary(self, resource: Dict, intent: Dict) -> str:
        """
        Generate a brief one-line relevance summary.
        
        Args:
            resource: The resource dictionary.
            intent: The parsed intent.
        
        Returns:
            Brief summary string.
        """
        category = resource.get("category", "")
        city = resource.get("city", "")
        score = resource.get("match_score", 0)
        needs = intent.get("needs", [])

        if needs:
            primary_need = needs[0].replace("_", " ")
            return f"{category} in {city} providing {primary_need} (Score: {score}/100)"
        return f"{category} in {city} (Score: {score}/100)"

    def _find_matching_services(self, services: List[str], intent: Dict) -> List[str]:
        """Find services that match the user's needs."""
        keywords = intent.get("keywords", [])
        needs = intent.get("needs", [])

        all_search_terms = keywords + [
            word for need in needs for word in need.lower().split()
        ]

        matched = []
        for service in services:
            service_lower = service.lower()
            for term in all_search_terms:
                if term in service_lower:
                    matched.append(service)
                    break

        # If no direct matches, return first few services
        if not matched:
            matched = services[:3]

        return matched
