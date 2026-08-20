#!/usr/bin/env python3
"""
production_pipeline_harness.py

Production-grade test harness for the MCP Orchestrator Elite skill.
This script is designed to be executed by a Manus scheduled task.
It runs the full 4-server Cross-Platform Intelligence Pipeline,
validates each stage, and reports results to Slack and Notion.

Usage:
  This script is NOT run directly. It is referenced in the scheduled
  task's --detail playbook, which instructs Manus to execute the
  pipeline using MCP tool calls and report the results.
  
  The script below serves as the REFERENCE IMPLEMENTATION and
  validation logic that the agent follows during each scheduled run.
"""

import json
import os
from datetime import datetime, timezone

# ============================================================
# PIPELINE CONFIGURATION
# ============================================================
PIPELINE_CONFIG = {
    "name": "Cross-Platform Intelligence Pipeline",
    "version": "1.0.0",
    "topology": "Sequential Pipeline with Parallel Fan-out",
    "servers_required": ["slack", "linear", "calendly", "notion"],
    "stages": [
        {
            "id": 1,
            "name": "Slack Intelligence Gathering",
            "server": "slack",
            "tool": "slack_search_public_and_private",
            "params": {"query": "project update", "count": 5},
            "capability_class": "Knowledge/Search",
            "expected_output": "messages",
            "circuit_breaker_threshold": 2
        },
        {
            "id": 2,
            "name": "Linear Issue Discovery",
            "server": "linear",
            "tool": "list_issues",
            "params": {"query": "project update", "limit": 5},
            "capability_class": "Knowledge/Search",
            "expected_output": "issues",
            "circuit_breaker_threshold": 2,
            "schema_notes": "Tool name is list_issues NOT search_issues"
        },
        {
            "id": 3,
            "name": "Calendly User Resolution",
            "server": "calendly",
            "tool": "users-get_current_user",
            "params": {},
            "capability_class": "Knowledge/Search",
            "expected_output": "resource.uri",
            "circuit_breaker_threshold": 2,
            "schema_notes": "MUST call before meetings-list_events"
        },
        {
            "id": 4,
            "name": "Calendly Schedule Check",
            "server": "calendly",
            "tool": "meetings-list_events",
            "params": {"user": "<from_stage_3>", "status": "active", "count": 5},
            "capability_class": "Knowledge/Search",
            "expected_output": "collection",
            "circuit_breaker_threshold": 2,
            "schema_notes": "Requires user URI from Stage 3"
        },
        {
            "id": 5,
            "name": "Notion Summary Page Creation",
            "server": "notion",
            "tool": "notion-create-pages",
            "params": {
                "pages": [{
                    "properties": {"title": "<generated_title>"},
                    "content": "<aggregated_markdown>"
                }]
            },
            "capability_class": "Data Manipulation",
            "expected_output": "pages[0].url",
            "circuit_breaker_threshold": 2,
            "schema_notes": "Use properties.title NOT top-level title"
        }
    ]
}

# ============================================================
# VALIDATION FUNCTIONS
# ============================================================

def validate_stage_result(stage_id, result):
    """Validate that a stage produced the expected output."""
    stage = PIPELINE_CONFIG["stages"][stage_id - 1]
    
    if result is None:
        return {
            "stage": stage["name"],
            "status": "FAILED",
            "reason": "No result returned"
        }
    
    if isinstance(result, dict) and "error" in str(result).lower():
        return {
            "stage": stage["name"],
            "status": "FAILED",
            "reason": f"Error in response: {str(result)[:200]}"
        }
    
    return {
        "stage": stage["name"],
        "status": "PASSED",
        "reason": "Result validated successfully"
    }


def generate_health_report(stage_results, start_time, end_time):
    """Generate a structured health report for the pipeline run."""
    passed = sum(1 for r in stage_results if r["status"] == "PASSED")
    failed = sum(1 for r in stage_results if r["status"] == "FAILED")
    total = len(stage_results)
    
    duration = (end_time - start_time).total_seconds()
    
    report = {
        "pipeline": PIPELINE_CONFIG["name"],
        "version": PIPELINE_CONFIG["version"],
        "run_timestamp": start_time.isoformat(),
        "duration_seconds": round(duration, 2),
        "overall_status": "HEALTHY" if failed == 0 else "DEGRADED" if failed < total else "DOWN",
        "stages_passed": passed,
        "stages_failed": failed,
        "stages_total": total,
        "health_score": round((passed / total) * 100, 1),
        "stage_results": stage_results,
        "topology": PIPELINE_CONFIG["topology"],
        "servers_tested": PIPELINE_CONFIG["servers_required"]
    }
    
    return report


def format_slack_report(report):
    """Format the health report as a Slack message."""
    status_emoji = {
        "HEALTHY": "white_check_mark",
        "DEGRADED": "warning",
        "DOWN": "x"
    }
    
    emoji = status_emoji.get(report["overall_status"], "question")
    
    lines = [
        f"*MCP Orchestrator Elite - Pipeline Health Report*",
        f"",
        f"*Status:* :{emoji}: {report['overall_status']}",
        f"*Health Score:* {report['health_score']}%",
        f"*Duration:* {report['duration_seconds']}s",
        f"*Timestamp:* {report['run_timestamp']}",
        f"",
        f"*Stage Results:*"
    ]
    
    for stage in report["stage_results"]:
        stage_emoji = "white_check_mark" if stage["status"] == "PASSED" else "x"
        lines.append(f"  :{stage_emoji}: {stage['stage']} - {stage['status']}")
    
    lines.append(f"")
    lines.append(f"*Servers Tested:* {', '.join(report['servers_tested'])}")
    
    return "\n".join(lines)


def format_notion_report(report):
    """Format the health report as Notion-flavored Markdown."""
    status_icon = {
        "HEALTHY": "HEALTHY",
        "DEGRADED": "DEGRADED",
        "DOWN": "DOWN"
    }
    
    lines = [
        f"## Pipeline Health Report",
        f"",
        f"**Status:** {status_icon.get(report['overall_status'], 'UNKNOWN')}",
        f"**Health Score:** {report['health_score']}%",
        f"**Duration:** {report['duration_seconds']}s",
        f"**Timestamp:** {report['run_timestamp']}",
        f"**Topology:** {report['topology']}",
        f"",
        f"## Stage Results",
        f""
    ]
    
    for stage in report["stage_results"]:
        icon = "PASS" if stage["status"] == "PASSED" else "FAIL"
        lines.append(f"- **{icon}** {stage['stage']}: {stage['reason']}")
    
    lines.append(f"")
    lines.append(f"## Servers Tested")
    lines.append(f"")
    for server in report["servers_tested"]:
        lines.append(f"- {server}")
    
    return "\n".join(lines)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    print("=== MCP Orchestrator Elite - Production Pipeline Harness ===")
    print(f"Pipeline: {PIPELINE_CONFIG['name']} v{PIPELINE_CONFIG['version']}")
    print(f"Topology: {PIPELINE_CONFIG['topology']}")
    print(f"Servers: {', '.join(PIPELINE_CONFIG['servers_required'])}")
    print(f"Stages: {len(PIPELINE_CONFIG['stages'])}")
    print()
    print("This script defines the pipeline configuration and validation logic.")
    print("It is executed by the Manus scheduled task, which uses MCP tool calls")
    print("to run each stage and validate the results.")
    print()
    
    # Demo: Generate a sample health report
    sample_results = [
        {"stage": "Slack Intelligence Gathering", "status": "PASSED", "reason": "1 message found"},
        {"stage": "Linear Issue Discovery", "status": "PASSED", "reason": "1 issue found"},
        {"stage": "Calendly User Resolution", "status": "PASSED", "reason": "User URI resolved"},
        {"stage": "Calendly Schedule Check", "status": "PASSED", "reason": "0 active meetings"},
        {"stage": "Notion Summary Page Creation", "status": "PASSED", "reason": "Page created"}
    ]
    
    start = datetime.now(timezone.utc)
    end = datetime.now(timezone.utc)
    
    report = generate_health_report(sample_results, start, end)
    print("=== Sample Health Report ===")
    print(json.dumps(report, indent=2))
    print()
    print("=== Sample Slack Message ===")
    print(format_slack_report(report))
    print()
    print("=== Sample Notion Content ===")
    print(format_notion_report(report))
