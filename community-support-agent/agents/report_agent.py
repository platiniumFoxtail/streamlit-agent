"""
Report Agent for AI Community Support Navigator.

Generates structured reports in Markdown, CSV, and JSON formats.
Saves reports using MCP tools with security protections.

Follows Google ADK agent architecture patterns.
"""

import json
import time
import logging
from datetime import datetime
from typing import Any, Dict, List

from agents.memory import SharedMemory
from mcp_server.tools import save_report, export_csv

logger = logging.getLogger("report_agent")


class ReportAgent:
    """
    Generates and saves comprehensive reports of recommendations.
    
    This agent:
    - Creates Markdown reports with full details
    - Exports CSV for data analysis
    - Exports JSON for programmatic use
    - Saves all files via MCP tools (with security)
    
    Follows Google ADK architecture with tool usage and delegation.
    """

    name = "ReportAgent"
    description = "Generates Markdown, CSV, and JSON reports of recommendations"

    tools = ["save_report", "export_csv"]

    def __init__(self, memory: SharedMemory):
        """
        Initialize the Report Agent.
        
        Args:
            memory: Shared memory instance for inter-agent communication.
        """
        self.memory = memory
        logger.info(f"{self.name} initialized with tools: {self.tools}")

    def run(self) -> Dict[str, Any]:
        """
        Generate and save all report formats.
        
        Returns:
            Dictionary with report content and save status for each format.
        """
        start_time = time.time()
        self.memory.set_workflow_status(self.name, "running")
        self.memory.log_agent_action(self.name, "started", "Generating reports")

        try:
            intent = self.memory.get("parsed_intent")
            recommendations = self.memory.get("recommendations", [])
            agent_logs = self.memory.get_agent_logs()

            if not recommendations:
                raise ValueError("No recommendations found in memory")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            reports = {}

            # Generate Markdown report
            md_content = self._generate_markdown_report(intent, recommendations, agent_logs)
            md_result = save_report(
                content=md_content,
                filename=f"report_{timestamp}.md"
            )
            reports["markdown"] = {
                "content": md_content,
                "save_result": md_result,
            }
            self.memory.log_agent_action(
                self.name, "tool_call",
                f"Saved Markdown report: {md_result.get('filename', 'error')}"
            )

            # Export CSV
            csv_result = export_csv(
                resources_list=recommendations,
                filename=f"resources_{timestamp}.csv"
            )
            reports["csv"] = {
                "save_result": csv_result,
            }
            self.memory.log_agent_action(
                self.name, "tool_call",
                f"Exported CSV: {csv_result.get('filename', 'error')}"
            )

            # Export JSON
            json_content = self._generate_json_report(intent, recommendations)
            json_result = save_report(
                content=json_content,
                filename=f"report_{timestamp}.json"
            )
            reports["json"] = {
                "content": json_content,
                "save_result": json_result,
            }
            self.memory.log_agent_action(
                self.name, "tool_call",
                f"Saved JSON report: {json_result.get('filename', 'error')}"
            )

            # Store report info in shared memory
            self.memory.set("generated_reports", reports, self.name)

            duration_ms = (time.time() - start_time) * 1000
            self.memory.log_agent_action(
                self.name, "completed",
                f"Generated 3 reports (MD, CSV, JSON)",
                duration_ms,
            )
            self.memory.set_workflow_status(self.name, "completed")

            logger.info(f"{self.name} completed in {duration_ms:.0f}ms")
            return reports

        except Exception as e:
            self.memory.set_workflow_status(self.name, "error")
            self.memory.add_error(self.name, str(e))
            logger.error(f"{self.name} error: {e}")
            raise

    def _generate_markdown_report(self, intent: Dict, recommendations: List[Dict],
                                   agent_logs: List[Dict]) -> str:
        """Generate a comprehensive Markdown report."""
        lines = []

        # Header
        lines.append("# 🤝 AI Community Support Navigator — Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        lines.append("")

        # Query Summary
        lines.append("## 📋 Query Summary")
        lines.append("")
        lines.append(f"**Original Request:** {intent.get('original_query', 'N/A')}")
        lines.append(f"**City:** {intent.get('city', 'Not specified')}")
        lines.append(f"**Categories:** {', '.join(intent.get('categories', []))}")
        lines.append(f"**Urgency:** {intent.get('urgency', 'low').capitalize()}")
        lines.append(f"**Emergency:** {'Yes ⚠️' if intent.get('is_emergency') else 'No'}")
        lines.append(f"**Identified Needs:** {', '.join(intent.get('needs', []))}")
        lines.append("")

        # Recommendations
        lines.append("---")
        lines.append("")
        lines.append(f"## 🏆 Top Recommendations ({len(recommendations)})")
        lines.append("")

        for i, rec in enumerate(recommendations, 1):
            score = rec.get("match_score", 0)
            score_emoji = "🟢" if score >= 70 else "🟡" if score >= 40 else "🔴"

            lines.append(f"### {i}. {rec.get('name', 'Unknown')} {score_emoji}")
            lines.append("")
            lines.append(f"**Category:** {rec.get('category', 'N/A')}")
            lines.append(f"**Match Score:** {score}/100")
            lines.append(f"**City:** {rec.get('city', 'N/A')}, {rec.get('state', '')}")
            lines.append(f"**Address:** {rec.get('address', 'N/A')}")
            lines.append(f"**Phone:** {rec.get('phone', 'N/A')}")
            lines.append(f"**Email:** {rec.get('email', 'N/A')}")
            lines.append(f"**Website:** {rec.get('website', 'N/A')}")
            lines.append(f"**Hours:** {rec.get('opening_hours', 'N/A')}")
            lines.append(f"**Emergency Services:** {'Yes ⚠️' if rec.get('emergency') else 'No'}")
            lines.append("")

            # Services
            services = rec.get("services", [])
            if services:
                lines.append("**Services:**")
                for svc in services:
                    lines.append(f"- {svc}")
                lines.append("")

            # Languages
            languages = rec.get("languages", [])
            if languages:
                lines.append(f"**Languages:** {', '.join(languages)}")
                lines.append("")

            # Accessibility
            accessibility = rec.get("accessibility", [])
            if accessibility:
                lines.append(f"**Accessibility:** {', '.join(accessibility)}")
                lines.append("")

            # Reasoning
            reasoning = rec.get("reasoning", "")
            if reasoning:
                lines.append(f"**Why this was recommended:** {reasoning}")
                lines.append("")

            # Next Steps
            next_steps = rec.get("next_steps", [])
            if next_steps:
                lines.append("**Next Steps:**")
                for step in next_steps:
                    lines.append(f"1. {step}")
                lines.append("")

            # Score Breakdown
            breakdown = rec.get("score_breakdown", {})
            if breakdown:
                lines.append("**Score Breakdown:**")
                lines.append("")
                lines.append("| Factor | Score |")
                lines.append("|--------|-------|")
                factor_names = {
                    "category": "Category Match",
                    "services": "Service Alignment",
                    "city": "Location Match",
                    "emergency": "Emergency Availability",
                    "eligibility": "Eligibility Fit",
                    "accessibility": "Accessibility",
                }
                for key, value in breakdown.items():
                    name = factor_names.get(key, key.capitalize())
                    lines.append(f"| {name} | {value} |")
                lines.append("")

            lines.append("---")
            lines.append("")

        # Agent Execution Timeline
        lines.append("## ⏱️ Agent Execution Timeline")
        lines.append("")
        lines.append("| Timestamp | Agent | Action | Duration |")
        lines.append("|-----------|-------|--------|----------|")
        for log in agent_logs:
            ts = log.get("timestamp", "")[:19]
            agent = log.get("agent", "")
            action = log.get("action", "")
            duration = log.get("duration_ms", 0)
            dur_str = f"{duration:.0f}ms" if duration > 0 else "-"
            lines.append(f"| {ts} | {agent} | {action} | {dur_str} |")
        lines.append("")

        # Footer
        lines.append("---")
        lines.append("")
        lines.append("*This report was generated by the AI Community Support Navigator, "
                      "a multi-agent system built for the Kaggle x Google AI Agents Capstone. "
                      "All data is sourced from a local dataset — no external APIs were used.*")

        return "\n".join(lines)

    def _generate_json_report(self, intent: Dict, recommendations: List[Dict]) -> str:
        """Generate a structured JSON report."""
        report = {
            "report_metadata": {
                "title": "AI Community Support Navigator Report",
                "generated_at": datetime.now().isoformat(),
                "version": "1.0.0",
                "total_recommendations": len(recommendations),
            },
            "query": {
                "original_request": intent.get("original_query", ""),
                "city": intent.get("city"),
                "categories": intent.get("categories", []),
                "urgency": intent.get("urgency", "low"),
                "is_emergency": intent.get("is_emergency", False),
                "needs": intent.get("needs", []),
            },
            "recommendations": [
                {
                    "rank": i + 1,
                    "id": rec.get("id"),
                    "name": rec.get("name"),
                    "category": rec.get("category"),
                    "city": rec.get("city"),
                    "state": rec.get("state"),
                    "address": rec.get("address"),
                    "phone": rec.get("phone"),
                    "email": rec.get("email"),
                    "website": rec.get("website"),
                    "match_score": rec.get("match_score", 0),
                    "services": rec.get("services", []),
                    "reasoning": rec.get("reasoning", ""),
                    "next_steps": rec.get("next_steps", []),
                }
                for i, rec in enumerate(recommendations)
            ],
        }

        return json.dumps(report, indent=2, ensure_ascii=False)
