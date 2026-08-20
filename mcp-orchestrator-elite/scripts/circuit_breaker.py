#!/usr/bin/env python3
"""
circuit_breaker.py

Implements the Circuit Breaker Pattern for MCP tool invocations.
Tracks tool call failures per server and prevents runaway retries
that burn tokens and API credits.

Usage by the Agent:
  This is a reference implementation. The agent should internalize
  the logic and apply it mentally during orchestration:
  
  1. CLOSED state (default): Tool calls proceed normally.
  2. After 2 consecutive failures on the same tool: state -> OPEN.
     Stop calling that tool. Fall back to alternative or ask user.
  3. After a cooldown period: state -> HALF-OPEN.
     Allow ONE test call. If it succeeds -> CLOSED. If it fails -> OPEN.
"""

import json
import os
from datetime import datetime, timedelta

# In-memory state (for single-session use)
_breaker_state = {}

FAILURE_THRESHOLD = 2
COOLDOWN_SECONDS = 60

class CircuitState:
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

def get_state(tool_key):
    """Get the current circuit state for a tool."""
    if tool_key not in _breaker_state:
        _breaker_state[tool_key] = {
            "state": CircuitState.CLOSED,
            "failures": 0,
            "last_failure": None,
            "last_success": None
        }
    
    entry = _breaker_state[tool_key]
    
    # Check if cooldown has elapsed for OPEN circuits
    if entry["state"] == CircuitState.OPEN and entry["last_failure"]:
        last_fail_time = datetime.fromisoformat(entry["last_failure"])
        if datetime.now() - last_fail_time > timedelta(seconds=COOLDOWN_SECONDS):
            entry["state"] = CircuitState.HALF_OPEN
            
    return entry["state"]

def record_success(tool_key):
    """Record a successful tool call. Resets the circuit to CLOSED."""
    if tool_key not in _breaker_state:
        _breaker_state[tool_key] = {}
    
    _breaker_state[tool_key] = {
        "state": CircuitState.CLOSED,
        "failures": 0,
        "last_failure": None,
        "last_success": datetime.now().isoformat()
    }
    return CircuitState.CLOSED

def record_failure(tool_key):
    """Record a failed tool call. May trip the circuit to OPEN."""
    if tool_key not in _breaker_state:
        _breaker_state[tool_key] = {
            "state": CircuitState.CLOSED,
            "failures": 0,
            "last_failure": None,
            "last_success": None
        }
    
    entry = _breaker_state[tool_key]
    entry["failures"] += 1
    entry["last_failure"] = datetime.now().isoformat()
    
    if entry["failures"] >= FAILURE_THRESHOLD:
        entry["state"] = CircuitState.OPEN
        
    return entry["state"]

def should_call(tool_key):
    """
    Decision function: Should the agent attempt to call this tool?
    Returns (bool, str) -> (allowed, reason)
    """
    state = get_state(tool_key)
    
    if state == CircuitState.CLOSED:
        return True, "Circuit CLOSED. Proceed normally."
    elif state == CircuitState.HALF_OPEN:
        return True, "Circuit HALF-OPEN. This is a test call. If it fails, the circuit will re-open."
    else:
        return False, f"Circuit OPEN for '{tool_key}'. Do NOT call this tool. Fall back to an alternative capability or ask the user for guidance."

def get_report():
    """Generate a status report of all tracked circuits."""
    report = []
    for key, entry in _breaker_state.items():
        state = get_state(key)
        report.append({
            "tool": key,
            "state": state,
            "consecutive_failures": entry.get("failures", 0),
            "last_failure": entry.get("last_failure"),
            "last_success": entry.get("last_success")
        })
    return report

if __name__ == "__main__":
    # Demo
    print("=== Circuit Breaker Demo ===")
    
    tool = "slack::send_message"
    
    print(f"\n1. Initial state for '{tool}':")
    allowed, reason = should_call(tool)
    print(f"   Allowed: {allowed} | Reason: {reason}")
    
    print(f"\n2. Recording first failure...")
    state = record_failure(tool)
    print(f"   State: {state}")
    
    print(f"\n3. Recording second failure (threshold reached)...")
    state = record_failure(tool)
    print(f"   State: {state}")
    
    print(f"\n4. Attempting to call after circuit opened:")
    allowed, reason = should_call(tool)
    print(f"   Allowed: {allowed} | Reason: {reason}")
    
    print(f"\n5. Full report:")
    print(json.dumps(get_report(), indent=2))
