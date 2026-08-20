#!/usr/bin/env python3
"""
mcp_capability_scanner.py

This script simulates a capability scanner for MCP orchestration.
In a real environment, it would interact with the MCP gateway or manus-config
to dynamically map attached MCP servers and their tools, allowing the agent
to route tasks based on semantic capability rather than hardcoded server names.
"""

import json
import subprocess
import sys

def get_attached_connectors():
    """Retrieve all attached connectors via manus-config."""
    try:
        # Load config to ensure baseline is fresh
        subprocess.run(["manus-config", "config", "load"], check=True, capture_output=True)
        
        # Get list of connectors
        result = subprocess.run(["manus-config", "connector", "list"], 
                                check=True, capture_output=True, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error fetching connectors: {e}")
        return None

def semantic_search(query):
    """
    Instructions for the Agent:
    Do not run this function directly. Instead, use the built-in MCP tool search:
    
    mcp tool.search '{"query": "your semantic intent here", "limit": 5}'
    
    This allows you to find tools across all servers dynamically.
    """
    print(f"To perform semantic search for '{query}', use the MCP tool.search primitive.")
    print("Example: mcp tool.search '{\"query\": \"" + query + "\", \"limit\": 5}'")

def main():
    print("=== MCP Capability Scanner ===")
    print("This script helps you discover capabilities across all attached MCP servers.\n")
    
    print("1. Inventorying Attached Connectors...")
    connectors = get_attached_connectors()
    if connectors:
        print("Attached Connectors found. Use 'manus-config connector list' to view them.")
    else:
        print("Could not retrieve connectors.")
        
    print("\n2. To find specific tools, DO NOT load full server schemas.")
    print("   Instead, use the progressive disclosure pattern:")
    print("   mcp tool.search '{\"query\": \"<your intent>\"}'")
    print("\n   Then, retrieve only the specific tool schema:")
    print("   mcp tool.get <tool_name>")

if __name__ == "__main__":
    main()
