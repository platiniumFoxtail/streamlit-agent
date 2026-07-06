"""
Resource Search Agent for AI Community Support Navigator.

Searches the local resource database using MCP tools based on
the parsed intent from the Intent Analysis Agent.

Follows Google ADK agent architecture patterns.
"""

import time
import logging
from typing import Any, Dict, List

from agents.memory import SharedMemory
from mcp_server.tools import (
    search_resources,
    filter_city,
    filter_category,
    find_emergency_services,
    list_categories,
)

logger = logging.getLogger("search_agent")


class ResourceSearchAgent:
    """
    Searches the local resource database using MCP tools.
    
    This agent:
    - Reads the parsed intent from shared memory
    - Calls appropriate MCP search/filter tools
    - Combines results from multiple search strategies
    - Deduplicates and stores candidates in shared memory
    
    Follows Google ADK architecture with tool usage and delegation.
    """

    name = "ResourceSearchAgent"
    description = "Searches the local resource database using MCP tools"

    # MCP tools this agent uses
    tools = [
        "search_resources",
        "filter_city",
        "filter_category",
        "find_emergency_services",
        "list_categories",
    ]

    def __init__(self, memory: SharedMemory):
        """
        Initialize the Resource Search Agent.
        
        Args:
            memory: Shared memory instance for inter-agent communication.
        """
        self.memory = memory
        logger.info(f"{self.name} initialized with tools: {self.tools}")

    def run(self) -> List[Dict[str, Any]]:
        """
        Search for resources based on the parsed intent in shared memory.
        
        Returns:
            List of candidate resource dictionaries.
        """
        start_time = time.time()
        self.memory.set_workflow_status(self.name, "running")
        self.memory.log_agent_action(self.name, "started", "Beginning resource search")

        try:
            # Get parsed intent from shared memory
            intent = self.memory.get("parsed_intent")
            if not intent:
                raise ValueError("No parsed intent found in memory. Run IntentAnalysisAgent first.")

            city = intent.get("city")
            categories = intent.get("categories", [])
            is_emergency = intent.get("is_emergency", False)
            keywords = intent.get("keywords", [])
            needs = intent.get("needs", [])

            all_candidates = []

            # Strategy 1: Search by emergency if urgent
            if is_emergency:
                self.memory.log_agent_action(
                    self.name, "tool_call",
                    f"Calling find_emergency_services(city={city})"
                )
                emergency_result = find_emergency_services(city=city or "")
                if emergency_result.get("results"):
                    all_candidates.extend(emergency_result["results"])
                    self.memory.log_agent_action(
                        self.name, "tool_result",
                        f"Emergency services: {emergency_result['count']} found"
                    )

            # Strategy 2: Search by category + city
            for category in categories[:3]:  # Top 3 categories
                self.memory.log_agent_action(
                    self.name, "tool_call",
                    f"Calling filter_category(category={category}, city={city or 'all'})"
                )
                cat_result = filter_category(category=category, city=city or "")
                if cat_result.get("results"):
                    all_candidates.extend(cat_result["results"])
                    self.memory.log_agent_action(
                        self.name, "tool_result",
                        f"Category '{category}': {cat_result['count']} found"
                    )

            # Strategy 3: Search by keywords
            if keywords:
                search_query = " ".join(keywords[:5])  # Use top 5 keywords
                self.memory.log_agent_action(
                    self.name, "tool_call",
                    f"Calling search_resources(query={search_query})"
                )
                keyword_result = search_resources(query=search_query, limit=30)
                if keyword_result.get("results"):
                    all_candidates.extend(keyword_result["results"])
                    self.memory.log_agent_action(
                        self.name, "tool_result",
                        f"Keyword search: {keyword_result['count']} found"
                    )

            # Strategy 4: Search by needs
            for need in needs[:3]:
                self.memory.log_agent_action(
                    self.name, "tool_call",
                    f"Calling search_resources(query={need})"
                )
                need_result = search_resources(query=need, limit=20)
                if need_result.get("results"):
                    all_candidates.extend(need_result["results"])

            # Strategy 5: If city specified but few results, get all city resources
            if city and len(all_candidates) < 10:
                self.memory.log_agent_action(
                    self.name, "tool_call",
                    f"Calling filter_city(city={city}) - broadening search"
                )
                city_result = filter_city(city=city)
                if city_result.get("results"):
                    all_candidates.extend(city_result["results"])

            # Deduplicate by resource ID
            seen_ids = set()
            unique_candidates = []
            for resource in all_candidates:
                rid = resource.get("id")
                if rid and rid not in seen_ids:
                    seen_ids.add(rid)
                    unique_candidates.append(resource)

            # Store in shared memory
            self.memory.set("search_results", unique_candidates, self.name)

            duration_ms = (time.time() - start_time) * 1000
            self.memory.log_agent_action(
                self.name, "completed",
                f"Found {len(unique_candidates)} unique candidates (from {len(all_candidates)} total)",
                duration_ms,
            )
            self.memory.set_workflow_status(self.name, "completed")

            logger.info(
                f"{self.name} completed in {duration_ms:.0f}ms: "
                f"{len(unique_candidates)} unique candidates"
            )
            return unique_candidates

        except Exception as e:
            self.memory.set_workflow_status(self.name, "error")
            self.memory.add_error(self.name, str(e))
            logger.error(f"{self.name} error: {e}")
            raise
