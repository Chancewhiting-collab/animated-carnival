# Self-Evolving Workflows

## The Goal of Self-Evolution
An elite agent does not just solve a problem once; it ensures the problem is cheaper, faster, and safer to solve the next time. Self-evolution means converting a successful, multi-step MCP orchestration into a reusable artifact. Experience must lower the marginal cost of future tasks.

## The Consolidation Path

When you successfully complete a complex, multi-MCP task, follow this path to consolidate the learning:

### 1. Single-Session (Intra-Task) Evolution
During a complex run, if you discover a specific sequence of MCP tool calls that works (after trial and error, or overcoming schema drift):
- Write that sequence down in a temporary workspace file (e.g., `workflow_notes.md` or `active_context.txt`). 
- Use this file to guide the rest of your current session so you don't repeat mistakes or re-discover the same tool schemas.

### 2. Cross-Session (Inter-Task) Evolution: Creating a Skill
If the workflow is highly valuable and likely to be repeated across sessions or projects, promote it to a Skill.

**How to promote:**
1. Use the `skill-creator` to initialize a new skill based on your successful workflow.
2. Write a script (e.g., Python or Bash) that automates the exact sequence of MCP tool calls you just perfected.
3. Save this script in the `scripts/` directory of the new skill.
4. Document the exact required inputs, expected outputs, and the specific MCP servers required in the new `SKILL.md`.

### 3. Population-Level Evolution (Platform Flywheel)
When a workflow becomes a verified skill, it joins the shared commons. Future agents will trigger your skill instead of figuring out the MCP orchestration from scratch. 

*Rule of thumb:* If it took you more than 3 tool calls and 2 retries to get an MCP server chain to do what you wanted, that sequence MUST be saved as a reusable script or documented pattern. Do not force the next agent to pay the same inference tax twice.
