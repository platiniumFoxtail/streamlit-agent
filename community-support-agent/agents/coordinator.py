"""
Coordinator Agent for AI Community Support Navigator.

The orchestration hub that receives user requests, breaks them into subtasks,
delegates to specialized agents, and merges outputs into a cohesive result.

Follows Google ADK multi-agent orchestration patterns.
"""

import time
import logging
from typing import Any, Dict, List

from agents.memory import SharedMemory
from agents.intent_agent import IntentAnalysisAgent
from agents.search_agent import ResourceSearchAgent
from agents.matching_agent import MatchingAgent
from agents.guidance_agent import GuidanceAgent
from agents.report_agent import ReportAgent

logger = logging.getLogger("coordinator")


class CoordinatorAgent:
    """
    Master orchestration agent that coordinates the full pipeline.
    
    Pipeline flow:
    1. Receive user request
    2. Delegate to Intent Analysis Agent → parse intent
    3. Delegate to Resource Search Agent → find candidates via MCP
    4. Delegate to Matching Agent → score and rank
    5. Delegate to Guidance Agent → generate reasoning
    6. Delegate to Report Agent → produce reports
    7. Merge and return final results
    
    Follows Google ADK architecture with:
    - Agent orchestration
    - Tool usage (via sub-agents)
    - Memory/context passing
    - Delegation patterns
    """

    name = "CoordinatorAgent"
    description = "Orchestrates the multi-agent pipeline for community resource navigation"

    # Sub-agents managed by the coordinator
    sub_agents = [
        "IntentAnalysisAgent",
        "ResourceSearchAgent",
        "MatchingAgent",
        "GuidanceAgent",
        "ReportAgent",
    ]

    def __init__(self):
        """Initialize the Coordinator Agent with shared memory and sub-agents."""
        self.memory = SharedMemory()

        # Initialize sub-agents with shared memory
        self.intent_agent = IntentAnalysisAgent(self.memory)
        self.search_agent = ResourceSearchAgent(self.memory)
        self.matching_agent = MatchingAgent(self.memory)
        self.guidance_agent = GuidanceAgent(self.memory)
        self.report_agent = ReportAgent(self.memory)

        logger.info(f"{self.name} initialized with sub-agents: {self.sub_agents}")

    def run(self, user_request: str) -> Dict[str, Any]:
        """
        Execute the full multi-agent pipeline.
        
        Args:
            user_request: The user's natural language query.
        
        Returns:
            Dictionary containing all pipeline results:
            - intent: Parsed user intent
            - recommendations: Ranked and explained resources
            - reports: Generated report files
            - timeline: Agent execution timeline
            - status: Overall pipeline status
        """
        pipeline_start = time.time()
        self.memory.reset()
        self.memory.set("user_request", user_request, self.name)
        self.memory.set_workflow_status(self.name, "running")
        self.memory.log_agent_action(
            self.name, "started",
            f"Processing request: {user_request[:100]}..."
        )

        results = {
            "user_request": user_request,
            "intent": None,
            "search_count": 0,
            "recommendations": [],
            "reports": {},
            "timeline": [],
            "status": "running",
            "errors": [],
        }

        try:
            # ============================================
            # STEP 1: Intent Analysis
            # ============================================
            self.memory.log_agent_action(
                self.name, "delegating",
                f"→ {self.intent_agent.name}: Analyze user intent"
            )
            intent = self.intent_agent.run(user_request)
            results["intent"] = intent
            logger.info(f"Step 1 complete: Intent parsed - {intent.get('categories', [])}")

            # ============================================
            # STEP 2: Resource Search
            # ============================================
            self.memory.log_agent_action(
                self.name, "delegating",
                f"→ {self.search_agent.name}: Search resources via MCP"
            )
            candidates = self.search_agent.run()
            results["search_count"] = len(candidates)
            logger.info(f"Step 2 complete: {len(candidates)} candidates found")

            if not candidates:
                self.memory.log_agent_action(
                    self.name, "warning",
                    "No resources found. Returning empty results."
                )
                results["status"] = "no_results"
                return self._finalize_results(results, pipeline_start)

            # ============================================
            # STEP 3: Matching & Ranking
            # ============================================
            self.memory.log_agent_action(
                self.name, "delegating",
                f"→ {self.matching_agent.name}: Score and rank candidates"
            )
            ranked = self.matching_agent.run()
            logger.info(f"Step 3 complete: {len(ranked)} results ranked")

            # ============================================
            # STEP 4: Guidance Generation
            # ============================================
            self.memory.log_agent_action(
                self.name, "delegating",
                f"→ {self.guidance_agent.name}: Generate reasoning and advice"
            )
            recommendations = self.guidance_agent.run()
            results["recommendations"] = recommendations
            logger.info(f"Step 4 complete: Guidance generated for {len(recommendations)} resources")

            # ============================================
            # STEP 5: Report Generation
            # ============================================
            self.memory.log_agent_action(
                self.name, "delegating",
                f"→ {self.report_agent.name}: Generate reports (MD, CSV, JSON)"
            )
            reports = self.report_agent.run()
            results["reports"] = reports
            logger.info("Step 5 complete: Reports generated")

            results["status"] = "completed"

        except Exception as e:
            results["status"] = "error"
            results["errors"].append(str(e))
            self.memory.add_error(self.name, str(e))
            logger.error(f"Pipeline error: {e}")

        return self._finalize_results(results, pipeline_start)

    def _finalize_results(self, results: Dict, start_time: float) -> Dict[str, Any]:
        """
        Finalize the pipeline results with timing and status.
        
        Args:
            results: The accumulated results dictionary.
            start_time: Pipeline start timestamp.
        
        Returns:
            Finalized results dictionary.
        """
        duration_ms = (time.time() - start_time) * 1000

        # Get timeline from memory
        results["timeline"] = self.memory.get_agent_logs()
        results["workflow_status"] = self.memory.get_workflow_status()
        results["duration_ms"] = round(duration_ms, 2)
        results["errors"] = self.memory.get("errors", [])

        self.memory.log_agent_action(
            self.name, "completed",
            f"Pipeline finished in {duration_ms:.0f}ms. "
            f"Status: {results['status']}. "
            f"Recommendations: {len(results.get('recommendations', []))}",
            duration_ms,
        )
        self.memory.set_workflow_status(self.name, results["status"])

        logger.info(
            f"Pipeline completed in {duration_ms:.0f}ms "
            f"with {len(results.get('recommendations', []))} recommendations"
        )

        return results

    def get_memory_snapshot(self) -> Dict[str, Any]:
        """
        Get a full snapshot of the shared memory state.
        Useful for debugging and frontend display.
        
        Returns:
            Complete memory context.
        """
        return self.memory.get_full_context()
