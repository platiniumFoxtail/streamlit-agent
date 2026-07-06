"""
MCP Tools for AI Community Support Navigator.

Provides 8 tools for searching, filtering, and managing community resources.
All tools operate on local JSON data - no external APIs required.
Includes security features: input validation, path traversal protection,
rate limiting, and safe file handling.
"""

import json
import csv
import io
import os
import re
import time
import threading
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime
from functools import wraps

# ============================================================
# LOGGING SETUP
# ============================================================

logger = logging.getLogger("mcp_tools")
logger.setLevel(logging.INFO)

# ============================================================
# SECURITY: RATE LIMITER
# ============================================================

class RateLimiter:
    """Thread-safe rate limiter for MCP tools."""

    def __init__(self, max_calls: int = 100, window_seconds: int = 60):
        self._max_calls = max_calls
        self._window = window_seconds
        self._calls: List[float] = []
        self._lock = threading.Lock()

    def check(self) -> bool:
        """Check if a call is allowed under the rate limit."""
        with self._lock:
            now = time.time()
            # Remove expired entries
            self._calls = [t for t in self._calls if now - t < self._window]
            if len(self._calls) >= self._max_calls:
                return False
            self._calls.append(now)
            return True


# Global rate limiter instance
_rate_limiter = RateLimiter(max_calls=200, window_seconds=60)


def rate_limited(func):
    """Decorator to enforce rate limiting on tool functions."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not _rate_limiter.check():
            return {"error": "Rate limit exceeded. Please try again later.", "status": "rate_limited"}
        return func(*args, **kwargs)
    return wrapper


# ============================================================
# SECURITY: INPUT VALIDATION
# ============================================================

MAX_QUERY_LENGTH = 500
MAX_FIELD_LENGTH = 200
ALLOWED_REPORT_DIR = "reports"

# Characters allowed in search queries
SAFE_QUERY_PATTERN = re.compile(r'^[\w\s\-\.,;:!?\'"()/&#+@]+$', re.UNICODE)

# Dangerous path patterns
DANGEROUS_PATH_PATTERNS = [
    "..",        # Directory traversal
    "~",         # Home directory expansion
    "$",         # Variable expansion
    "|",         # Pipe
    ";",         # Command separator
    "`",         # Command substitution
    "\x00",      # Null byte
]


def validate_text_input(text: str, field_name: str = "input",
                        max_length: int = MAX_QUERY_LENGTH) -> str:
    """
    Validate and sanitize text input.
    
    Args:
        text: Raw input text.
        field_name: Name of the field (for error messages).
        max_length: Maximum allowed length.
    
    Returns:
        Sanitized text string.
    
    Raises:
        ValueError: If input fails validation.
    """
    if not isinstance(text, str):
        raise ValueError(f"{field_name} must be a string")

    text = text.strip()

    if not text:
        raise ValueError(f"{field_name} cannot be empty")

    if len(text) > max_length:
        raise ValueError(f"{field_name} exceeds maximum length of {max_length} characters")

    # Allow common query text - letters, numbers, spaces, basic punctuation
    if not SAFE_QUERY_PATTERN.match(text):
        # Strip disallowed characters instead of rejecting
        text = re.sub(r'[^\w\s\-\.,;:!?\'"()/&#+@]', '', text)
        if not text:
            raise ValueError(f"{field_name} contains only disallowed characters")

    return text


def validate_path(filepath: str) -> str:
    """
    Validate a file path to prevent path traversal attacks.
    
    Args:
        filepath: The file path to validate.
    
    Returns:
        Validated absolute path string.
    
    Raises:
        ValueError: If path is dangerous.
    """
    if not isinstance(filepath, str):
        raise ValueError("File path must be a string")

    # Check for dangerous patterns
    for pattern in DANGEROUS_PATH_PATTERNS:
        if pattern in filepath:
            raise ValueError(f"Dangerous path pattern detected: '{pattern}'")

    # Reject absolute paths from user input
    if os.path.isabs(filepath):
        raise ValueError("Absolute paths are not allowed")

    return filepath


def get_safe_report_path(filename: str) -> str:
    """
    Generate a safe file path for report output.
    
    Args:
        filename: Desired filename for the report.
    
    Returns:
        Safe absolute path within the allowed reports directory.
    
    Raises:
        ValueError: If filename is invalid.
    """
    filename = validate_path(filename)

    # Sanitize filename
    safe_name = re.sub(r'[^\w\-.]', '_', filename)
    if not safe_name:
        safe_name = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # Ensure it ends with appropriate extension
    valid_extensions = {'.md', '.csv', '.json', '.txt'}
    _, ext = os.path.splitext(safe_name)
    if ext.lower() not in valid_extensions:
        safe_name += '.md'

    # Build path within allowed directory
    project_root = Path(__file__).parent.parent.resolve()
    reports_dir = project_root / ALLOWED_REPORT_DIR
    reports_dir.mkdir(parents=True, exist_ok=True)

    full_path = (reports_dir / safe_name).resolve()

    # Final safety check: ensure path is within reports directory
    if not str(full_path).startswith(str(reports_dir)):
        raise ValueError("Path traversal attempt detected")

    return str(full_path)


# ============================================================
# DATA LOADING (READ-ONLY)
# ============================================================

_resources_cache: Optional[List[Dict]] = None
_cache_lock = threading.Lock()


def _load_resources() -> List[Dict]:
    """
    Load the resource dataset (read-only, cached).
    
    Returns:
        List of resource dictionaries.
    """
    global _resources_cache

    with _cache_lock:
        if _resources_cache is not None:
            return _resources_cache

        data_path = Path(__file__).parent.parent / "data" / "resources.json"

        if not data_path.exists():
            logger.error(f"Dataset not found: {data_path}")
            return []

        try:
            with open(data_path, "r", encoding="utf-8") as f:
                _resources_cache = json.load(f)
            logger.info(f"Loaded {len(_resources_cache)} resources from dataset")
            return _resources_cache
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error loading dataset: {e}")
            return []


def reload_resources() -> None:
    """Force reload the resource cache."""
    global _resources_cache
    with _cache_lock:
        _resources_cache = None
    _load_resources()


# ============================================================
# MCP TOOL IMPLEMENTATIONS
# ============================================================

@rate_limited
def search_resources(query: str, limit: int = 20) -> Dict[str, Any]:
    """
    Search community resources by keyword matching across multiple fields.
    
    Args:
        query: Search query string (e.g., "food assistance", "mental health support").
        limit: Maximum number of results to return (default: 20, max: 50).
    
    Returns:
        Dictionary with 'results' list and 'count'.
    """
    try:
        query = validate_text_input(query, "query")
        limit = min(max(1, int(limit)), 50)
    except ValueError as e:
        return {"error": str(e), "results": [], "count": 0}

    resources = _load_resources()
    query_lower = query.lower()
    query_terms = query_lower.split()

    scored_results = []
    for resource in resources:
        score = 0
        # Search across multiple fields
        searchable_text = " ".join([
            resource.get("name", ""),
            resource.get("category", ""),
            resource.get("description", ""),
            " ".join(resource.get("services", [])),
            " ".join(resource.get("tags", [])),
            resource.get("city", ""),
            resource.get("eligibility", ""),
        ]).lower()

        for term in query_terms:
            if term in searchable_text:
                score += 1
                # Bonus for exact matches in name or category
                if term in resource.get("name", "").lower():
                    score += 3
                if term in resource.get("category", "").lower():
                    score += 2
                # Bonus for tag matches
                for tag in resource.get("tags", []):
                    if term in tag.lower():
                        score += 1

        if score > 0:
            scored_results.append((score, resource))

    # Sort by score descending
    scored_results.sort(key=lambda x: x[0], reverse=True)
    results = [r for _, r in scored_results[:limit]]

    logger.info(f"Search '{query}' returned {len(results)} results")
    return {
        "results": results,
        "count": len(results),
        "query": query,
        "total_matched": len(scored_results),
    }


@rate_limited
def filter_city(city: str, limit: int = 50) -> Dict[str, Any]:
    """
    Filter resources by city name.
    
    Args:
        city: City name to filter by (case-insensitive).
        limit: Maximum number of results (default: 50).
    
    Returns:
        Dictionary with 'results' list and 'count'.
    """
    try:
        city = validate_text_input(city, "city", MAX_FIELD_LENGTH)
        limit = min(max(1, int(limit)), 100)
    except ValueError as e:
        return {"error": str(e), "results": [], "count": 0}

    resources = _load_resources()
    city_lower = city.lower().strip()

    results = [r for r in resources if r.get("city", "").lower() == city_lower][:limit]

    logger.info(f"Filter city '{city}' returned {len(results)} results")
    return {
        "results": results,
        "count": len(results),
        "city": city,
    }


@rate_limited
def filter_category(category: str, city: str = "", limit: int = 50) -> Dict[str, Any]:
    """
    Filter resources by category, optionally within a city.
    
    Args:
        category: Category name (e.g., "Food Bank", "Shelter").
        city: Optional city filter.
        limit: Maximum number of results (default: 50).
    
    Returns:
        Dictionary with 'results' list and 'count'.
    """
    try:
        category = validate_text_input(category, "category", MAX_FIELD_LENGTH)
        if city:
            city = validate_text_input(city, "city", MAX_FIELD_LENGTH)
        limit = min(max(1, int(limit)), 100)
    except ValueError as e:
        return {"error": str(e), "results": [], "count": 0}

    resources = _load_resources()
    cat_lower = category.lower().strip()
    city_lower = city.lower().strip() if city else ""

    results = []
    for r in resources:
        if cat_lower in r.get("category", "").lower():
            if not city_lower or r.get("city", "").lower() == city_lower:
                results.append(r)
        if len(results) >= limit:
            break

    logger.info(f"Filter category '{category}' (city='{city}') returned {len(results)} results")
    return {
        "results": results,
        "count": len(results),
        "category": category,
        "city": city or "all",
    }


@rate_limited
def find_emergency_services(city: str = "", limit: int = 20) -> Dict[str, Any]:
    """
    Find emergency services, optionally filtered by city.
    
    Args:
        city: Optional city filter.
        limit: Maximum number of results (default: 20).
    
    Returns:
        Dictionary with emergency resources.
    """
    try:
        if city:
            city = validate_text_input(city, "city", MAX_FIELD_LENGTH)
        limit = min(max(1, int(limit)), 50)
    except ValueError as e:
        return {"error": str(e), "results": [], "count": 0}

    resources = _load_resources()
    city_lower = city.lower().strip() if city else ""

    results = []
    for r in resources:
        if r.get("emergency", False):
            if not city_lower or r.get("city", "").lower() == city_lower:
                results.append(r)
        if len(results) >= limit:
            break

    logger.info(f"Emergency services (city='{city}') returned {len(results)} results")
    return {
        "results": results,
        "count": len(results),
        "city": city or "all",
        "type": "emergency",
    }


@rate_limited
def get_resource_details(resource_id: int) -> Dict[str, Any]:
    """
    Get detailed information about a specific resource by ID.
    
    Args:
        resource_id: The unique ID of the resource.
    
    Returns:
        Dictionary with resource details or error.
    """
    try:
        resource_id = int(resource_id)
        if resource_id < 1:
            raise ValueError("Resource ID must be positive")
    except (ValueError, TypeError) as e:
        return {"error": str(e), "resource": None}

    resources = _load_resources()

    for r in resources:
        if r.get("id") == resource_id:
            logger.info(f"Retrieved details for resource ID {resource_id}")
            return {"resource": r, "found": True}

    return {"resource": None, "found": False, "error": f"Resource ID {resource_id} not found"}


@rate_limited
def save_report(content: str, filename: str = "") -> Dict[str, Any]:
    """
    Save a generated report to the reports directory.
    
    Args:
        content: Report content (Markdown format).
        filename: Optional filename (auto-generated if empty).
    
    Returns:
        Dictionary with save status and file path.
    """
    try:
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Report content cannot be empty")

        if len(content) > 100000:
            raise ValueError("Report content exceeds maximum size (100KB)")

        if not filename:
            filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

        filepath = get_safe_report_path(filename)
    except ValueError as e:
        return {"error": str(e), "saved": False}

    try:
        # Atomic write: write to temp file first, then rename
        temp_path = filepath + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            f.write(content)
        # Rename for atomic operation (on same filesystem)
        if os.path.exists(filepath):
            os.remove(filepath)
        os.rename(temp_path, filepath)

        logger.info(f"Report saved: {filepath}")
        return {
            "saved": True,
            "filepath": filepath,
            "filename": os.path.basename(filepath),
            "size_bytes": len(content.encode("utf-8")),
        }
    except IOError as e:
        # Clean up temp file on error
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        logger.error(f"Error saving report: {e}")
        return {"error": f"Failed to save report: {str(e)}", "saved": False}


@rate_limited
def export_csv(resources_list: List[Dict], filename: str = "") -> Dict[str, Any]:
    """
    Export a list of resources to CSV format and save to reports directory.
    
    Args:
        resources_list: List of resource dictionaries to export.
        filename: Optional filename (auto-generated if empty).
    
    Returns:
        Dictionary with save status and file path.
    """
    try:
        if not isinstance(resources_list, list) or not resources_list:
            raise ValueError("Resources list cannot be empty")

        if len(resources_list) > 500:
            raise ValueError("Too many resources to export (max 500)")

        if not filename:
            filename = f"resources_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        if not filename.endswith('.csv'):
            filename += '.csv'

        filepath = get_safe_report_path(filename)
    except ValueError as e:
        return {"error": str(e), "saved": False}

    try:
        # Define CSV columns
        columns = [
            "id", "name", "category", "city", "state", "address",
            "phone", "email", "website", "description", "services",
            "eligibility", "opening_hours", "emergency"
        ]

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()

        for resource in resources_list:
            row = {}
            for col in columns:
                val = resource.get(col, "")
                if isinstance(val, list):
                    val = "; ".join(str(v) for v in val)
                elif isinstance(val, bool):
                    val = "Yes" if val else "No"
                row[col] = val
            writer.writerow(row)

        csv_content = output.getvalue()

        # Atomic write
        temp_path = filepath + ".tmp"
        with open(temp_path, "w", encoding="utf-8", newline="") as f:
            f.write(csv_content)
        if os.path.exists(filepath):
            os.remove(filepath)
        os.rename(temp_path, filepath)

        logger.info(f"CSV exported: {filepath} ({len(resources_list)} records)")
        return {
            "saved": True,
            "filepath": filepath,
            "filename": os.path.basename(filepath),
            "records": len(resources_list),
        }
    except IOError as e:
        if os.path.exists(filepath + ".tmp"):
            try:
                os.remove(filepath + ".tmp")
            except OSError:
                pass
        logger.error(f"Error exporting CSV: {e}")
        return {"error": f"Failed to export CSV: {str(e)}", "saved": False}


@rate_limited
def list_categories() -> Dict[str, Any]:
    """
    List all available resource categories with counts.
    
    Returns:
        Dictionary with category names and resource counts.
    """
    resources = _load_resources()

    categories = {}
    for r in resources:
        cat = r.get("category", "Unknown")
        categories[cat] = categories.get(cat, 0) + 1

    sorted_categories = [
        {"name": name, "count": count}
        for name, count in sorted(categories.items())
    ]

    logger.info(f"Listed {len(sorted_categories)} categories")
    return {
        "categories": sorted_categories,
        "total_categories": len(sorted_categories),
        "total_resources": len(resources),
    }
