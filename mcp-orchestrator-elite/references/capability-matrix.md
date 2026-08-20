# MCP Capability Matrix & Real-World Orchestration

Do not orchestrate by guessing server names. Orchestrate by mapping the user's intent to a Capability Class, then discovering tools that fulfill that class.

## Capability Matrix

| Capability Class | Typical Intent | Expected Tool Types | Orchestration Strategy |
| :--- | :--- | :--- | :--- |
| **Communication** | Send messages, emails, alerts | `send_message`, `create_draft` | **Audit Gate Required**. Draft first, ask user to confirm, then send. |
| **Knowledge/Search** | Find docs, tickets, wiki pages | `search_confluence`, `query_jira` | **Data Firehose Defense**. Use strict filters, limit results to top 3-5. |
| **Data Manipulation** | Update CRM, change ticket status | `update_record`, `transition_issue` | **Schema Drift Defense**. Fetch the record first to get the exact schema, then update. |
| **System Execution** | Run scripts, manage infrastructure | `execute_bash`, `deploy_service` | **Circuit Breaker**. If it fails, do not retry blindly. Check logs. |
| **Financial/Commerce** | Invoices, payments, procurement | `create_invoice`, `approve_po` | **Strict Handoff**. Ensure exact ID matching between retrieval and execution. |

## Real-World Orchestration Examples

### 1. Intelligent Help Desk (ITSM)
**Workflow:** User reports a lost device -> Agent gathers context -> Agent creates a ticket.
**Orchestration Pattern:** *Sequential Pipeline*
1. Use `search` (Knowledge capability) to find the company policy on lost devices.
2. Use `ask` (Communication capability) to get the required form details from the user.
3. Use `create_ticket` (Data Manipulation capability) in the ITSM MCP server.

### 2. Financial Negotiation Agent
**Workflow:** Start vendor renewal -> Retrieve past emails -> Retrieve contract terms -> Recommend action.
**Orchestration Pattern:** *Dynamic Graph (Parallel Fan-out)*
1. Fan-out: Call Email MCP to fetch communication history AND call ERP MCP to fetch contract terms simultaneously.
2. Aggregation: Synthesize both data streams.
3. Handoff: Pass synthesized data to a reasoning prompt to generate a recommendation.
4. Execution: Draft an email using the Email MCP (Audit Gate: wait for user approval).

### 3. Automated Expense Review
**Workflow:** Transaction occurs -> Check policy -> Check budget -> Approve/Reject.
**Orchestration Pattern:** *Delegation Handoff*
1. Fetch transaction details.
2. Call HRIS MCP to verify employee status.
3. Call Accounting MCP to check category budget.
4. If valid, call Corporate Card MCP to approve. If invalid, call Slack MCP to alert Finance.
