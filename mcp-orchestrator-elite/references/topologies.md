# MCP Multi-Server Topologies

When executing complex tasks that require multiple MCP servers, do not treat them as isolated tools. Instead, orchestrate them using one of these advanced architectural patterns.

## 1. The Delegation Handoff (Single Agent to Specialized Sub-Agents)

**Use when:** A complex task can be cleanly divided into distinct domain expertise.
**Concept:** You act as the Project Manager. You use one MCP server to generate an artifact, and hand that artifact directly to another MCP server.

**Execution Pattern:**
1. **Analyze:** Break the task into sub-components.
2. **Execute Stage 1:** Call Server A (e.g., `research_mcp` to gather data).
3. **Handoff:** Take the exact output from Server A and format it as the input schema for Server B.
4. **Execute Stage 2:** Call Server B (e.g., `document_generator_mcp` to write the report).

## 2. The Sequential Pipeline (Chaining)

**Use when:** Data must be transformed linearly through multiple stages (like an assembly line).
**Concept:** Outputs become inputs in a strict sequence.

**Execution Pattern:**
```text
Data Source MCP -> Processing MCP -> Formatting MCP -> Publishing MCP
```
*Crucial Rule:* Maintain strict context transfer. Ensure the metadata or task ID is preserved if required by the downstream servers. If a stage fails, do not restart the whole pipeline; retry only the failed stage.

## 3. The Dynamic Graph (Complex Topologies)

**Use when:** Tasks require bi-directional communication, feedback loops, or parallel execution.
**Concept:** Non-linear workflows where agents form a graph.

**Execution Pattern:**
1. **Parallel Fan-out:** Use the `map` tool or parallel function calling (if available) to hit multiple MCPs simultaneously (e.g., querying 3 different database MCPs at once).
2. **Aggregation:** Collect the responses.
3. **Feedback Loop:** If the aggregated data is insufficient, dynamically route back to a specific MCP with refined parameters.

## 4. The Hybrid MCP Architecture (Client Orchestrator + Server Agents)

**Use when:** You need to balance strict protocol adherence with dynamic logic.
**Concept:** Treat yourself (the LLM client) as the orchestrator holding the high-level logic and state. Treat the MCP servers as stateless, specialized microservices. Keep the heavy reasoning on your side, and delegate specific, bounded operations to the MCPs.
