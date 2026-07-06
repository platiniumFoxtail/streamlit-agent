"""
Verification Script for AI Community Support Navigator.

Automatically verifies the complete system:
✓ ADK agents initialize
✓ MCP server loads
✓ Shared memory works
✓ Dataset loads (500 organizations)
✓ Full pipeline executes
✓ Reports generated successfully
✓ Security features work

Run: python verify_run.py
"""

import sys
import os
import json
import time
import traceback
from pathlib import Path

# Fix Windows console encoding for Unicode/emoji support
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# ============================================================
# COLORS FOR TERMINAL OUTPUT
# ============================================================

class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    END = "\033[0m"


def success(msg):
    print(f"  {Colors.GREEN}✓{Colors.END} {msg}")

def fail(msg):
    print(f"  {Colors.RED}✗{Colors.END} {msg}")

def info(msg):
    print(f"  {Colors.CYAN}ℹ{Colors.END} {msg}")

def header(msg):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}  {msg}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")


# ============================================================
# VERIFICATION TESTS
# ============================================================

passed = 0
failed = 0


def check(condition, pass_msg, fail_msg):
    global passed, failed
    if condition:
        success(pass_msg)
        passed += 1
    else:
        fail(fail_msg)
        failed += 1


def run_verification():
    global passed, failed

    print(f"\n{Colors.BOLD}🤝 AI Community Support Navigator — System Verification{Colors.END}")
    print(f"{'='*60}")

    # ============================================
    # TEST 1: Dataset Loading
    # ============================================
    header("1. Dataset Verification")

    try:
        from mcp_server.tools import _load_resources
        resources = _load_resources()
        check(len(resources) == 500,
              f"Dataset loaded: {len(resources)} organizations",
              f"Expected 500 organizations, got {len(resources)}")

        # Check fields
        required_fields = [
            "id", "name", "category", "city", "state", "address",
            "phone", "email", "website", "description", "services",
            "eligibility", "opening_hours", "languages", "accessibility",
            "emergency", "latitude", "longitude", "tags"
        ]
        sample = resources[0]
        missing = [f for f in required_fields if f not in sample]
        check(len(missing) == 0,
              f"All {len(required_fields)} required fields present",
              f"Missing fields: {missing}")

        # Check categories
        categories = set(r["category"] for r in resources)
        check(len(categories) == 10,
              f"10 categories found: {', '.join(sorted(categories))}",
              f"Expected 10 categories, got {len(categories)}")

        # Check cities
        cities = set(r["city"] for r in resources)
        check(len(cities) == 10,
              f"10 cities found: {', '.join(sorted(cities))}",
              f"Expected 10 cities, got {len(cities)}")

    except Exception as e:
        fail(f"Dataset loading failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 2: Shared Memory
    # ============================================
    header("2. Shared Memory Verification")

    try:
        from agents.memory import SharedMemory
        memory = SharedMemory()

        # Test set/get
        memory.set("test_key", "test_value", "test_agent")
        val = memory.get("test_key")
        check(val == "test_value", "Set/Get works correctly", f"Get returned: {val}")

        # Test logging
        memory.log_agent_action("TestAgent", "test_action", "test details", 42.5)
        logs = memory.get_agent_logs()
        check(len(logs) > 0, "Agent logging works", "No logs recorded")

        # Test workflow status
        memory.set_workflow_status("TestAgent", "completed")
        status = memory.get_workflow_status()
        check(status.get("TestAgent") == "completed",
              "Workflow status tracking works",
              f"Status: {status}")

        # Test thread safety (deep copy)
        memory.set("list_test", [1, 2, 3], "test")
        retrieved = memory.get("list_test")
        retrieved.append(4)
        original = memory.get("list_test")
        check(len(original) == 3,
              "Thread-safe deep copy isolation works",
              f"Deep copy failed: original modified to {original}")

        # Test reset
        memory.reset()
        check(memory.get("test_key") is None, "Memory reset works", "Reset failed")

    except Exception as e:
        fail(f"Shared memory failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 3: MCP Tools
    # ============================================
    header("3. MCP Tools Verification")

    try:
        from mcp_server.tools import (
            search_resources, filter_city, filter_category,
            find_emergency_services, get_resource_details,
            save_report, export_csv, list_categories,
        )

        # Test search_resources
        result = search_resources("food assistance", limit=5)
        check("results" in result and len(result["results"]) > 0,
              f"search_resources: {result['count']} results for 'food assistance'",
              "search_resources returned no results")

        # Test filter_city
        result = filter_city("Chicago")
        check(result["count"] == 50,
              f"filter_city: {result['count']} resources in Chicago",
              f"Expected 50 in Chicago, got {result['count']}")

        # Test filter_category
        result = filter_category("Mental Health", city="New York")
        check(result["count"] > 0,
              f"filter_category: {result['count']} Mental Health in NY",
              "filter_category returned no results")

        # Test find_emergency_services
        result = find_emergency_services("Houston")
        check(result["count"] > 0,
              f"find_emergency_services: {result['count']} in Houston",
              "No emergency services found")

        # Test get_resource_details
        result = get_resource_details(1)
        check(result.get("found") is True,
              f"get_resource_details: Found '{result['resource']['name']}'",
              "Resource ID 1 not found")

        # Test list_categories
        result = list_categories()
        check(result["total_categories"] == 10,
              f"list_categories: {result['total_categories']} categories",
              f"Expected 10 categories, got {result['total_categories']}")

        # Test save_report
        test_content = "# Test Report\nThis is a test."
        result = save_report(test_content, "test_verification.md")
        check(result.get("saved") is True,
              f"save_report: Saved to {result.get('filename')}",
              f"save_report failed: {result.get('error')}")

        # Test export_csv
        test_resources = [{"id": 1, "name": "Test Org", "category": "Test", "city": "Test City"}]
        result = export_csv(test_resources, "test_verification.csv")
        check(result.get("saved") is True,
              f"export_csv: Exported {result.get('records')} records",
              f"export_csv failed: {result.get('error')}")

    except Exception as e:
        fail(f"MCP tools failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 4: Security Features
    # ============================================
    header("4. Security Verification")

    try:
        from mcp_server.tools import validate_text_input, validate_path, get_safe_report_path

        # Test input validation - length limit
        try:
            validate_text_input("x" * 1000, "test", 500)
            fail("Length limit not enforced")
        except ValueError:
            success("Input length limit enforced (500 chars)")

        # Test input validation - empty string
        try:
            validate_text_input("", "test")
            fail("Empty input not rejected")
        except ValueError:
            success("Empty input rejected")

        # Test path traversal protection
        try:
            validate_path("../../etc/passwd")
            fail("Path traversal not blocked")
        except ValueError:
            success("Path traversal attempt blocked (../)")

        # Test null byte injection
        try:
            validate_path("file\x00.txt")
            fail("Null byte not blocked")
        except ValueError:
            success("Null byte injection blocked")

        # Test pipe character rejection
        try:
            validate_path("bad|file.md")
            fail("Pipe character not blocked")
        except ValueError:
            success("Dangerous pipe character blocked")

        # Test safe report path stays in reports dir
        try:
            safe_path = get_safe_report_path("safe_report.md")
            check("reports" in safe_path,
                  f"Safe path resolves within reports/: {os.path.basename(safe_path)}",
                  f"Path outside reports dir: {safe_path}")
        except Exception as e:
            fail(f"Safe report path failed: {e}")

        # Test filename sanitization
        safe_path = get_safe_report_path("my report file.md")
        check(os.path.basename(safe_path) == "my_report_file.md",
              "Filename sanitization works correctly",
              f"Unsanitized filename: {os.path.basename(safe_path)}")

    except Exception as e:
        fail(f"Security verification failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 5: Agent Initialization
    # ============================================
    header("5. Agent Initialization Verification")

    try:
        from agents.coordinator import CoordinatorAgent
        from agents.intent_agent import IntentAnalysisAgent
        from agents.search_agent import ResourceSearchAgent
        from agents.matching_agent import MatchingAgent
        from agents.guidance_agent import GuidanceAgent
        from agents.report_agent import ReportAgent

        mem = SharedMemory()

        agents = [
            ("CoordinatorAgent", CoordinatorAgent),
            ("IntentAnalysisAgent", lambda: IntentAnalysisAgent(mem)),
            ("ResourceSearchAgent", lambda: ResourceSearchAgent(mem)),
            ("MatchingAgent", lambda: MatchingAgent(mem)),
            ("GuidanceAgent", lambda: GuidanceAgent(mem)),
            ("ReportAgent", lambda: ReportAgent(mem)),
        ]

        for name, factory in agents:
            try:
                if name == "CoordinatorAgent":
                    agent = factory()
                else:
                    agent = factory()
                check(hasattr(agent, 'name'),
                      f"{name} initialized successfully",
                      f"{name} missing 'name' attribute")
            except Exception as e:
                fail(f"{name} initialization failed: {e}")

    except Exception as e:
        fail(f"Agent initialization failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 6: Full Pipeline Execution
    # ============================================
    header("6. Full Pipeline Execution")

    try:
        coordinator = CoordinatorAgent()

        test_queries = [
            "I lost my job and need food and rent assistance in Chicago",
            "Emergency shelter needed in Houston",
            "Mental health counseling in New York",
        ]

        for query in test_queries:
            info(f"Query: \"{query}\"")
            start = time.time()
            result = coordinator.run(query)
            elapsed = time.time() - start

            recs = result.get("recommendations", [])
            status = result.get("status", "unknown")

            check(
                status == "completed" and len(recs) > 0,
                f"  → {status}: {len(recs)} recommendations in {elapsed:.1f}s "
                f"(top: {recs[0]['name'] if recs else 'N/A'}, score: {recs[0].get('match_score', 0) if recs else 0})",
                f"  → Pipeline failed: status={status}, recs={len(recs)}"
            )

    except Exception as e:
        fail(f"Pipeline execution failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 7: Report Generation
    # ============================================
    header("7. Report Generation Verification")

    try:
        reports_dir = Path(__file__).parent / "reports"
        if reports_dir.exists():
            report_files = list(reports_dir.glob("*"))
            md_files = [f for f in report_files if f.suffix == '.md' and f.name != 'test_verification.md']
            csv_files = [f for f in report_files if f.suffix == '.csv' and f.name != 'test_verification.csv']
            json_files = [f for f in report_files if f.suffix == '.json']

            check(len(md_files) > 0, f"Markdown reports generated: {len(md_files)}", "No Markdown reports found")
            check(len(csv_files) > 0, f"CSV exports generated: {len(csv_files)}", "No CSV exports found")
            check(len(json_files) > 0, f"JSON reports generated: {len(json_files)}", "No JSON reports found")

            # Check content
            if md_files:
                content = md_files[0].read_text(encoding="utf-8")
                check(len(content) > 100,
                      f"Report content valid ({len(content)} chars)",
                      "Report content too short")
        else:
            fail("Reports directory not found")

    except Exception as e:
        fail(f"Report verification failed: {e}")
        traceback.print_exc()

    # ============================================
    # TEST 8: MCP Server Module
    # ============================================
    header("8. MCP Server Module Verification")

    try:
        from mcp_server.server import mcp_server
        check(mcp_server is not None, "FastMCP server instance created", "MCP server is None")
        check(mcp_server.name == "CommunityResourceNavigator",
              f"MCP server name: {mcp_server.name}",
              f"Unexpected MCP server name: {mcp_server.name}")
    except Exception as e:
        fail(f"MCP server verification failed: {e}")
        traceback.print_exc()

    # ============================================
    # FINAL SUMMARY
    # ============================================
    print(f"\n{'='*60}")
    total = passed + failed
    print(f"\n{Colors.BOLD}📊 Verification Summary{Colors.END}")
    print(f"   Total: {total}  |  {Colors.GREEN}Passed: {passed}{Colors.END}  |  {Colors.RED}Failed: {failed}{Colors.END}")

    if failed == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 ALL CHECKS PASSED! The system is fully operational.{Colors.END}")
        print(f"\n{Colors.CYAN}Next steps:{Colors.END}")
        print(f"  1. Run the Streamlit frontend:")
        print(f"     {Colors.YELLOW}streamlit run frontend/app.py{Colors.END}")
        print(f"  2. Or run the FastAPI backend:")
        print(f"     {Colors.YELLOW}uvicorn api.main:app --reload{Colors.END}")
        print(f"  3. Or use Docker:")
        print(f"     {Colors.YELLOW}docker-compose up{Colors.END}")
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}⚠️  {failed} check(s) failed. Review the output above.{Colors.END}")

    print()
    return failed == 0


if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
