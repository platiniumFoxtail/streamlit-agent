"""
FastMCP Server for AI Community Support Navigator.

Exposes 8 MCP tools for searching, filtering, and managing community resources.
All tools operate on local data files - no external APIs required.
"""

from fastmcp import FastMCP
from mcp_server.tools import (
    search_resources,
    filter_city,
    filter_category,
    find_emergency_services,
    get_resource_details,
    save_report,
    export_csv,
    list_categories,
)

# ============================================================
# MCP SERVER INITIALIZATION
# ============================================================

mcp_server = FastMCP(
    name="CommunityResourceNavigator",
    instructions=(
        "MCP server for the AI Community Support Navigator. "
        "Provides tools to search, filter, and manage community resource data. "
        "All data is local - no external API calls are made."
    ),
)


# ============================================================
# TOOL REGISTRATION
# ============================================================

@mcp_server.tool()
def tool_search_resources(query: str, limit: int = 20) -> dict:
    """
    Search community resources by keyword.
    Matches against name, category, description, services, tags, city, and eligibility.
    
    Args:
        query: Search keywords (e.g., "food assistance", "mental health").
        limit: Maximum results to return (1-50, default 20).
    """
    return search_resources(query=query, limit=limit)


@mcp_server.tool()
def tool_filter_city(city: str, limit: int = 50) -> dict:
    """
    Filter resources by city name.
    
    Args:
        city: City name (case-insensitive, e.g., "Chicago").
        limit: Maximum results (1-100, default 50).
    """
    return filter_city(city=city, limit=limit)


@mcp_server.tool()
def tool_filter_category(category: str, city: str = "", limit: int = 50) -> dict:
    """
    Filter resources by category, optionally within a specific city.
    
    Args:
        category: Category name (e.g., "Food Bank", "Mental Health").
        city: Optional city to narrow results.
        limit: Maximum results (1-100, default 50).
    """
    return filter_category(category=category, city=city, limit=limit)


@mcp_server.tool()
def tool_find_emergency_services(city: str = "", limit: int = 20) -> dict:
    """
    Find emergency services (shelters, crisis centers, disaster relief).
    
    Args:
        city: Optional city filter.
        limit: Maximum results (1-50, default 20).
    """
    return find_emergency_services(city=city, limit=limit)


@mcp_server.tool()
def tool_get_resource_details(resource_id: int) -> dict:
    """
    Get detailed information about a specific resource.
    
    Args:
        resource_id: Unique ID of the resource to retrieve.
    """
    return get_resource_details(resource_id=resource_id)


@mcp_server.tool()
def tool_save_report(content: str, filename: str = "") -> dict:
    """
    Save a Markdown report to the reports directory.
    
    Args:
        content: Report content in Markdown format.
        filename: Optional filename (auto-generated if empty).
    """
    return save_report(content=content, filename=filename)


@mcp_server.tool()
def tool_export_csv(resources_list: list, filename: str = "") -> dict:
    """
    Export resources to CSV format.
    
    Args:
        resources_list: List of resource dictionaries to export.
        filename: Optional filename (auto-generated if empty).
    """
    return export_csv(resources_list=resources_list, filename=filename)


@mcp_server.tool()
def tool_list_categories() -> dict:
    """
    List all available resource categories with counts.
    No arguments required.
    """
    return list_categories()


# ============================================================
# SERVER ENTRY POINT
# ============================================================

if __name__ == "__main__":
    print("Starting Community Resource Navigator MCP Server...")
    print("Available tools:")
    print("  - search_resources: Search by keyword")
    print("  - filter_city: Filter by city")
    print("  - filter_category: Filter by category")
    print("  - find_emergency_services: Find emergency resources")
    print("  - get_resource_details: Get resource details by ID")
    print("  - save_report: Save a Markdown report")
    print("  - export_csv: Export to CSV")
    print("  - list_categories: List all categories")
    mcp_server.run()
