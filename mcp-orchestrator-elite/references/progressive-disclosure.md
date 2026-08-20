# Progressive Disclosure & Context Bloat Defense

## The Context Bloat Problem
When interacting with massive MCP servers (e.g., enterprise SQL databases, GitHub, Slack, or Jira), loading all tool schemas simultaneously can consume hundreds of thousands of tokens before a single action is taken. This leads to severe context bloat, high latency, increased API costs, and degraded reasoning capabilities.

## The Progressive Disclosure Pattern

To defend against context bloat, you MUST use Progressive Disclosure when dealing with large or unfamiliar MCP servers. This pattern reduces token usage by up to 90%.

### Step 1: The Meta-Query (Search)
Do NOT blindly call tools or ask for full schemas immediately. Instead, use the MCP gateway or `mcp tool.search` functionality to query the available tools based on semantic intent.

```json
// Example intent
"Find tools related to user authentication or login"
```

### Step 2: Selective Schema Retrieval
Once you have identified the 1-3 specific tools that match your intent, use `mcp tool.get` to retrieve ONLY the schemas for those specific tools. Do not retrieve schemas for tools you do not intend to use in the immediate next step.

### Step 3: Just-In-Time Invocation
Invoke the tool (`mcp tool.call`) using the precisely retrieved schema. 

### Step 4: Context Flushing (The "Forget" Protocol)
If you are moving to a completely different phase of the task that requires a different MCP server or capability class:
1. Explicitly note in your reasoning that you are dropping the previous tool schemas from your active working memory focus.
2. Do not carry large JSON responses from previous tools into the new context unless absolutely necessary. Summarize the data or write it to a file.
3. Repeat Step 1 for the new server.

## Schema Drift Defense
Trust the columns/fields actually returned by a tool, NEVER your assumption of the documented schema. 
- The same capability class served by different providers can shift naming styles (`snake_case` vs `camelCase`) or units (cents vs dollars).
- **Rule:** Read the real headers or a sample record before computing, filtering, or chaining data to the next step in the pipeline.
