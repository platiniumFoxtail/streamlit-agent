"""
Shared Memory Module for AI Community Support Navigator.

Provides thread-safe shared memory for inter-agent communication.
All agents read from and write to this shared context during pipeline execution.
"""

import threading
import time
import copy
from datetime import datetime
from typing import Any, Dict, List, Optional


class SharedMemory:
    """
    Thread-safe shared memory store for multi-agent communication.
    
    Stores user requests, agent logs, parsed intents, search results,
    rankings, recommendations, generated reports, and workflow status.
    Each entry is timestamped for audit trail.
    """

    def __init__(self):
        self._lock = threading.RLock()
        self._store: Dict[str, Any] = {}
        self._agent_logs: List[Dict[str, Any]] = []
        self._workflow_status: Dict[str, str] = {}
        self._created_at = datetime.now().isoformat()
        self._initialize_default_keys()

    def _initialize_default_keys(self):
        """Initialize all expected memory keys with defaults."""
        defaults = {
            "user_request": None,
            "parsed_intent": None,
            "search_results": [],
            "ranked_results": [],
            "recommendations": [],
            "generated_reports": {},
            "workflow_status": "initialized",
            "errors": [],
            "execution_timeline": [],
        }
        for key, value in defaults.items():
            self._store[key] = {
                "value": value,
                "updated_at": self._created_at,
                "updated_by": "system",
            }

    def set(self, key: str, value: Any, agent_name: str = "system") -> None:
        """
        Store a value in shared memory.

        Args:
            key: The memory key to store under.
            value: The value to store (will be deep-copied).
            agent_name: Name of the agent writing this value.
        """
        with self._lock:
            self._store[key] = {
                "value": copy.deepcopy(value),
                "updated_at": datetime.now().isoformat(),
                "updated_by": agent_name,
            }

    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieve a value from shared memory.

        Args:
            key: The memory key to retrieve.
            default: Default value if key doesn't exist.

        Returns:
            Deep copy of the stored value, or default if not found.
        """
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return default
            return copy.deepcopy(entry["value"])

    def get_metadata(self, key: str) -> Optional[Dict[str, str]]:
        """
        Get metadata (timestamp, author) for a memory key.

        Args:
            key: The memory key.

        Returns:
            Dict with 'updated_at' and 'updated_by', or None.
        """
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            return {
                "updated_at": entry["updated_at"],
                "updated_by": entry["updated_by"],
            }

    def log_agent_action(self, agent_name: str, action: str, details: str = "",
                         duration_ms: float = 0) -> None:
        """
        Log an agent action to the shared timeline.

        Args:
            agent_name: Name of the agent performing the action.
            action: Description of the action.
            details: Additional details about the action.
            duration_ms: Duration of the action in milliseconds.
        """
        with self._lock:
            log_entry = {
                "agent": agent_name,
                "action": action,
                "details": details,
                "duration_ms": round(duration_ms, 2),
                "timestamp": datetime.now().isoformat(),
            }
            self._agent_logs.append(log_entry)

            # Also update the execution timeline in store
            timeline = self._store.get("execution_timeline", {}).get("value", [])
            timeline.append(log_entry)
            self._store["execution_timeline"] = {
                "value": timeline,
                "updated_at": datetime.now().isoformat(),
                "updated_by": agent_name,
            }

    def get_agent_logs(self) -> List[Dict[str, Any]]:
        """
        Get all agent action logs.

        Returns:
            List of all agent log entries (deep copy).
        """
        with self._lock:
            return copy.deepcopy(self._agent_logs)

    def set_workflow_status(self, agent_name: str, status: str) -> None:
        """
        Update the workflow status for an agent.

        Args:
            agent_name: Name of the agent.
            status: Current status (e.g., 'running', 'completed', 'error').
        """
        with self._lock:
            self._workflow_status[agent_name] = status
            self._store["workflow_status"] = {
                "value": copy.deepcopy(self._workflow_status),
                "updated_at": datetime.now().isoformat(),
                "updated_by": agent_name,
            }

    def get_workflow_status(self) -> Dict[str, str]:
        """
        Get current workflow status for all agents.

        Returns:
            Dict mapping agent names to their current status.
        """
        with self._lock:
            return copy.deepcopy(self._workflow_status)

    def add_error(self, agent_name: str, error_message: str) -> None:
        """
        Record an error from an agent.

        Args:
            agent_name: Name of the agent that encountered the error.
            error_message: Description of the error.
        """
        with self._lock:
            errors = self._store.get("errors", {}).get("value", [])
            errors.append({
                "agent": agent_name,
                "error": error_message,
                "timestamp": datetime.now().isoformat(),
            })
            self._store["errors"] = {
                "value": errors,
                "updated_at": datetime.now().isoformat(),
                "updated_by": agent_name,
            }

    def get_full_context(self) -> Dict[str, Any]:
        """
        Get a snapshot of the entire shared memory state.
        Useful for debugging and the report agent.

        Returns:
            Deep copy of all stored values.
        """
        with self._lock:
            context = {}
            for key, entry in self._store.items():
                context[key] = copy.deepcopy(entry["value"])
            context["agent_logs"] = copy.deepcopy(self._agent_logs)
            context["created_at"] = self._created_at
            return context

    def reset(self) -> None:
        """Reset shared memory to initial state."""
        with self._lock:
            self._store.clear()
            self._agent_logs.clear()
            self._workflow_status.clear()
            self._created_at = datetime.now().isoformat()
            self._initialize_default_keys()

    def __repr__(self) -> str:
        with self._lock:
            keys = list(self._store.keys())
            return f"SharedMemory(keys={keys}, logs={len(self._agent_logs)})"
