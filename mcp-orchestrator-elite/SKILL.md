---
name: mcp-orchestrator-elite
description: The ultimate meta-skill for autonomous Model Context Protocol (MCP) orchestration. Use when a task requires complex coordination across multiple MCP servers, dynamic capability discovery, progressive disclosure for context bloat, self-evolving workflows, or advanced error recovery.
---

# MCP Orchestrator Elite

This skill transforms the agent from a single-tool operator into an elite, autonomous MCP orchestration engine. It defines the highest-level patterns for multi-server routing, context management, workflow evolution, and error recovery.

## Core Philosophy: The Hybrid MCP Architecture
Treat yourself (the LLM client) as the intelligent orchestrator. Treat the MCP servers as stateless, specialized microservices. You hold the high-level logic, state, and planning; you delegate specific, bounded operations to the MCPs.

## Phase 1: Dynamic Capability Discovery
Do not hardcode your execution plan to specific server names unless explicitly requested. Instead, map the request to a **capability class**.

1. **Inventory**: Use `manus-config config load` and `manus-config connector list` to see all attached MCPs and APIs.
2. **Capability Mapping**: Read [capability-matrix.md](references/capability-matrix.md) to understand how to map user intents to capability classes and expected tools.
3. **Semantic Search**: Use `mcp tool.search` with a semantic query to find tools across all servers, rather than guessing server names.
4. **Preference Arbitration**: If the user prefers a specific source, use it. If not, silently route to the highest-tier connected source that matches the capability class.

## Phase 2: Context Bloat Defense (Progressive Disclosure)
Large MCP servers will destroy your context window if you load all their schemas at once.
- **Rule**: NEVER load the full tool list of a massive server unless necessary.
- **Action**: Read [progressive-disclosure.md](references/progressive-disclosure.md) for the exact protocol on how to search for, selectively retrieve, and invoke tools without bloating context.

## Phase 3: Multi-Server Topologies
When a task requires more than one MCP server, you must intentionally choose an orchestration topology.
- **Action**: Read [topologies.md](references/topologies.md) to select between Delegation Handoffs, Sequential Pipelines, or Dynamic Graphs.
- **Rule**: Ensure exact output-to-input schema matching when handing data from Server A to Server B.

## Phase 4: Advanced Error Handling & Anti-Patterns
Do not fall into the trap of treating MCP tools like perfect, deterministic APIs.
- **Action**: Read [anti-patterns.md](references/anti-patterns.md) to avoid the 5 deadly sins of MCP orchestration (Glorified API Wrappers, Data Firehoses, Trusted Output Traps, Useless Error Loops, and God-Mode Tools).
- **Circuit Breaker Rule**: If a tool fails twice with a validation error, OPEN THE CIRCUIT. Stop calling it. Fall back to a different capability or ask the user.
- **Audit Gate Rule**: NEVER execute a destructive action (write, delete, send, pay) without explicit user confirmation (unless pre-approved).

## Phase 5: Self-Evolution & Memory
An elite agent learns from experience to lower the marginal cost of future tasks.
- **Action**: If you spend significant effort figuring out a complex MCP chain, you MUST consolidate that learning.
- **Rule**: Read [self-evolution.md](references/self-evolution.md) to understand how to turn your successful trajectory into a reusable artifact or a brand new skill.
