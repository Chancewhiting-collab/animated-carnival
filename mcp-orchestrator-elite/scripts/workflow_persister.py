#!/usr/bin/env python3
"""
workflow_persister.py

An advanced utility for Self-Evolving Agents.
When an agent successfully navigates a complex, multi-step MCP orchestration,
this script can be used to persist that sequence of tool calls into a 
reusable JSON or Python artifact, effectively creating a new "skill" programmatically.
"""

import json
import os
import argparse
from datetime import datetime

def persist_workflow(name, description, tool_sequence, output_dir="/home/ubuntu/skills/generated_workflows"):
    """
    Persists a successful tool sequence to a JSON artifact.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    workflow_data = {
        "workflow_name": name,
        "description": description,
        "created_at": datetime.now().isoformat(),
        "tool_sequence": tool_sequence
    }
    
    file_path = os.path.join(output_dir, f"{name.replace(' ', '_').lower()}.json")
    
    with open(file_path, 'w') as f:
        json.dump(workflow_data, f, indent=4)
        
    print(f"✅ Workflow '{name}' successfully persisted to {file_path}")
    print("This workflow can now be loaded and executed in future sessions to bypass discovery overhead.")
    return file_path

def main():
    parser = argparse.ArgumentParser(description="Persist a successful MCP orchestration workflow.")
    parser.add_argument("--name", required=True, help="Name of the workflow")
    parser.add_argument("--desc", required=True, help="Description of what the workflow achieves")
    parser.add_argument("--sequence", required=True, help="JSON string of the tool call sequence")
    
    args = parser.parse_args()
    
    try:
        sequence = json.loads(args.sequence)
        if not isinstance(sequence, list):
            raise ValueError("Sequence must be a JSON array of tool calls.")
    except json.JSONDecodeError:
        print("❌ Error: Sequence must be a valid JSON string.")
        return
    except Exception as e:
        print(f"❌ Error: {e}")
        return
        
    persist_workflow(args.name, args.desc, sequence)

if __name__ == "__main__":
    main()
