"""Snippet templates: subagents, coordinator design, MCP tools/config, built-in file tools."""
from snippet_lib_config import b

T = {}

# ---------------------------------------------------------------- subagent definition
T["subagent_tools_least_privilege"] = {
    "ctx": [b(".claude/agents/docs-writer.md", "yaml", "---\nname: docs-writer\ntools: Write     # asks main agent for signatures and test runs\n---")],
    "ans": [b(".claude/agents/docs-writer.md", "yaml", "---\nname: docs-writer\ntools: Write, Read, Grep    # can look up signatures itself\n# no Bash: rare test-suite runs stay with the main agent\n---")],
    "tip": "Grant exactly the access needed: Read+Grep for lookups. Don't add Bash or inherit everything for a rare need.",
}
T["subagent_tools_allowlist"] = {
    "ctx": [b("Subagents inherit every tool", "python", "AgentDefinition(description='Explores code', prompt='...')   # no tools => all tools")],
    "ans": [b("Restrict by role", "python", "AgentDefinition(\n    description='Read-only code exploration',\n    prompt='...',\n    tools=['Read', 'Grep', 'Glob'],      # cannot write or run shell\n)")],
    "tip": "Set `tools` in the AgentDefinition. System-prompt prohibitions are advisory; the allowlist is enforced.",
}
T["subagent_tools_allowlist_disallowed"] = {
    "ctx": [b("Both subagents inherit all tools", "text", "explorer writes files; boilerplate agent calls GitHub MCP tools")],
    "ans": [b("Per-agent configuration", "python", "explorer = AgentDefinition(tools=['Read', 'Grep', 'Glob'], ...)\nboilerplate = AgentDefinition(\n    disallowedTools=['mcp__github__*'], ...)   # removes that server's tools")],
    "tip": "`tools` allowlists what an agent may use; `disallowedTools` removes specific (e.g. MCP) tools.",
}
T["subagent_tools_allowlist_refund"] = {
    "ctx": [b("Billing investigator inherits all tools", "text", "get_customer, lookup_order, process_refund, escalate_to_human")],
    "ans": [b("Billing investigator definition", "python", "AgentDefinition(\n    description='Investigate billing disputes. Never issues refunds.',\n    prompt='Gather evidence...',\n    tools=['get_customer', 'lookup_order'],   # process_refund absent\n)")],
    "tip": "If a tool must never be called, leave it out of the subagent's `tools`. A prompt rule isn't a guarantee.",
}
T["subagent_tools_description"] = {
    "ctx": [b("Weak definition", "python", "AgentDefinition(\n    prompt='You investigate disputes. Never call process_refund.',\n    # tools unset => inherits process_refund\n    # description omitted)")],
    "ans": [b("Allowlist + a delegation-ready description", "python", "AgentDefinition(\n    description='Delegate here when a billing dispute needs evidence gathered '\n                '(duplicate charges, missing credits). Read-only.',\n    prompt='...',\n    tools=['get_customer', 'lookup_order'])")],
    "tip": "`tools` enforces the restriction; `description` is what the coordinator uses to decide to delegate.",
}
T["subagent_description_boundary"] = {
    "ctx": [b("Vague descriptions -> misrouting", "python", "AgentDefinition(description='Analyzes content and extracts key findings.')\nAgentDefinition(description='Handles research content')")],
    "ans": [b("State what it handles and when", "python", "AgentDefinition(\n    description='Use ONLY when source documents (PDF/uploads) are supplied. '\n                'Extracts claims with page citations. Not for web-only questions.')")],
    "tip": "Delegation is driven by the description: make it distinct, with when-to-use and when-not-to-use.",
}
T["agentdefinition_prompt"] = {
    "ctx": [b("Rules only in the coordinator's prompt", "text", "coordinator system prompt: 'cite sources as [Author, Year, p.N]'   # subagents don't inherit it")],
    "ans": [b("Put the rules in the subagent's own prompt", "python", "AgentDefinition(\n    description='Writes the final report',\n    prompt='Cite every claim as [Author, Year, p.N]. Template: ...')")],
    "tip": "Subagents don't inherit the coordinator's system prompt; put their rules in their own AgentDefinition.prompt.",
}
T["agent_task_allowedtools"] = {
    "ctx": [b("Coordinator never delegates", "python", "options = {'allowedTools': ['Read', 'Grep', 'Glob', 'Bash'],\n           'agents': {'codebase-explorer': ..., 'boilerplate-writer': ...}}")],
    "ans": [b("Allow the delegation tool", "python", "options = {'allowedTools': ['Read', 'Grep', 'Glob', 'Bash', 'Task'],   # 'Agent' in newer SDKs\n           'agents': {...}}")],
    "tip": "Delegation is a tool call. If Task/Agent isn't in allowedTools, unattended runs deny it.",
}
T["subagent_context_isolation"] = {
    "ctx": [b("Subagent replies it has no data", "python", "Task(prompt='Analyze the duplicate charge claim.')   # subagent can't see parent history")],
    "ans": [b("Pass what it needs in the prompt", "python", "Task(prompt=f'''Analyze the duplicate charge claim.\nCustomer: {customer_json}\nOrders: {orders_json}\nReturn: disputed charges + evidence.''')")],
    "tip": "Subagents start with only their prompt. Include the data they need, and ask for a report back.",
}
T["subagent_context_what_is_inherited"] = {
    "ctx": [b("What does a standard subagent get?", "text", "main agent: 25 turns of reading a module")],
    "ans": [b("Mental model", "text", "Inherits:   project CLAUDE.md (loaded automatically)\nDoes NOT:   main agent's system prompt, conversation, tool results\nSo: put its instructions in its own prompt; pass prior findings in the delegation prompt.")],
    "tip": "Standard subagents get fresh context: their own system prompt + CLAUDE.md + the delegation prompt.",
}
T["subagent_isolation_summary"] = {
    "ctx": [b("Verbose subagent work", "text", "50 Grep calls and 30 file reads inside the subagent")],
    "ans": [b("Isolation benefit", "text", "Subagent context stays separate.\nOnly its final report returns -> include the evidence the coordinator needs there.")],
    "tip": "Context isolation keeps the coordinator lean; the final report is the only thing that crosses back.",
}
T["delegate_to_subagent_summary"] = {
    "ctx": [b("Multi-order investigation in the main thread", "text", "dozens of lookup_order results bury the original complaint")],
    "ans": [b("Delegate, get a summary", "python", "report = Task(prompt='Investigate all 14 orders for disputed charges. '\n                    'Return only a summary of disputed charges.')")],
    "tip": "Delegate bulky investigation so the main agent keeps coordinating with a small summary.",
}
T["shared_core_explore_once"] = {
    "ctx": [b("Four parallel mappers", "text", "each re-reads core/ and summarizes it")],
    "ans": [b("Explore shared core once, share the summary", "python", "core = Task(prompt='Summarize packages in core/')\nfor m in modules:\n    Task(prompt=f'Map module {m}. Shared core context:\\n{core}')   # in parallel")],
    "tip": "Do shared work once and pass it down in each delegation prompt; parallelism stays.",
}
T["subagent_error_report"] = {
    "ctx": [b("Useless failure report", "json", '{ "status": "tests could not be run" }')],
    "ans": [b("Actionable failure report", "json", '{ "status": "partial",\n  "failure_type": "timeout",\n  "command": "pytest -x tests/ --timeout=60",\n  "completed": { "passed": 212, "failed": 3 },\n  "suggested_rerun": "pytest tests/billing" }')],
    "tip": "Name the failure type and command, include partial results, and suggest a narrower rerun.",
}
T["subagent_error_not_zero"] = {
    "ctx": [b("Search errors out -> reported as zero matches", "json", '{ "call_sites": [] }   // deletion proceeds!')],
    "ans": [b("Distinct error", "json", '{ "error": true,\n  "message": "grep failed on services/legacy: permission denied",\n  "partial_results": ["services/a.ts:12"] }')],
    "tip": "A failed search is not 'zero matches'. Return an error with the failure message.",
}
T["subagent_partial_results"] = {
    "ctx": [b("One timeout kills the batch", "text", "fetch(file 31) times out -> subagent returns 'batch failed' -> coordinator re-runs all 50")],
    "ans": [b("Retry locally, return partial + context", "json", '{ "completed": 49, "extractions": [ ... ],\n  "failures": [{ "file": "inv-031.pdf", "error": "timeout",\n                 "retried": 3, "retryable": true }] }')],
    "tip": "Local retry with backoff, then return finished work plus structured failure context.",
}

# ---------------------------------------------------------------- coordinator design
T["hub_and_spoke"] = {
    "ctx": [b("Direct handoff", "text", "analysis -> synthesis   (no coordinator, no visibility)")],
    "ans": [b("Hub-and-spoke", "text", "coordinator --> analysis --> (results to coordinator)\ncoordinator --> synthesis   (prompt includes the results explicitly)\n- errors handled in ONE place (coordinator)\n- no implicit history inheritance")],
    "tip": "All communication flows through the coordinator, which passes context explicitly and owns error handling.",
}
T["coordinator_dynamic_routing"] = {
    "ctx": [b("Fixed pipeline", "python", "search(); analyze(); synthesize(); report()   # same steps for every request")],
    "ans": [b("Goal-driven delegation", "text", "System prompt: research goal + available subagents.\nCoordinator picks the next subagent from intermediate results\n(e.g. analysis reveals a gap -> another search round).")],
    "tip": "Let the coordinator decide each next step when needs vary; hard-code only when stages are always identical.",
}
T["coordinator_selective_delegation"] = {
    "ctx": [b("Always three subagents", "text", "'where are the tests for billing?' -> mapper + locator + summarizer")],
    "ans": [b("Coordinator chooses", "text", "Request needs test location only -> delegate to test-locator only.")],
    "tip": "The coordinator decides which subagents a request actually needs.",
}
T["coordinator_gap_loop"] = {
    "ctx": [b("Thin section", "text", "hydrogen: 2 sentences, batteries: 4 pages")],
    "ans": [b("Coordinator closes gaps", "python", "report = synthesize(findings)\ngaps = coordinator.find_gaps(report)\nif gaps:\n    findings += search_subagents(gaps)      # targeted re-delegation\n    report = synthesize(findings)")],
    "tip": "The coordinator evaluates the synthesis for gaps, re-delegates targeted searches, then re-runs synthesis.",
}
T["coordinator_scope_mapping"] = {
    "ctx": [b("Narrow decomposition", "text", "'autonomous vehicle regulation' -> 3 subtasks, all US federal")],
    "ans": [b("Map the full scope first", "text", "Subtasks: US federal | US state | EU | China | liability/insurance | safety standards\nThen delegate one distinct subtask per subagent.")],
    "tip": "If coverage gaps persist although subagents succeed, the coordinator's decomposition was too narrow.",
}
T["partition_subtopics"] = {
    "ctx": [b("Both subagents cover everything", "text", "duplicate searches, ~2x tokens")],
    "ans": [b("Distinct assignments + exclusions", "python", "Task(subagent='web', prompt='Cover: costs, policy. Do NOT cover: safety, supply chain.')\nTask(subagent='docs', prompt='Cover: safety, supply chain. Do NOT cover: costs, policy.')")],
    "tip": "Split the topic into distinct subtopics and state exclusions in each delegation prompt.",
}
T["dynamic_decomposition"] = {
    "ctx": [b("Fixed plan for an unknown module", "text", "coverage gaps/mocks unknown until the code is explored")],
    "ans": [b("Map first, then generate subtasks", "text", "1. Broad scoping pass: map main areas\n2. Spawn subtasks from what the pass found\n3. New discoveries -> new subtasks (not a fixed list up front)")],
    "tip": "Open-ended work needs dynamic decomposition: scope first, then follow what you discover.",
}
T["goal_not_script"] = {
    "ctx": [b("Rigid numbered steps", "text", "1. glob src/** 2. grep each import 3. read files in order   # unusual layouts break it")],
    "ans": [b("Goal + quality criteria", "text", "Goal: understand the architecture of this legacy system.\nReturn: component map, key dependencies, risks, and confidence per claim.\nChoose your own investigation path.")],
    "tip": "Describe the goal and quality bar; let the subagent choose the steps.",
}
T["predefined_path_vs_loop"] = {
    "ctx": [b("Two request types", "text", "status questions: always get_customer -> lookup_order\nreturns/disputes: highly variable")],
    "ans": [b("Hybrid", "python", "if intent == 'order_status':\n    c = get_customer(...); o = lookup_order(...)   # fixed, cheap, consistent\nelse:\n    agent_loop(...)                                # model-driven")],
    "tip": "Fixed code path for predictable sequences; model-driven loop for variable work.",
}

# ---------------------------------------------------------------- MCP tools & errors
T["mcp_iserror_search"] = {
    "ctx": [b("Timeout looks like 'no results'", "json", '{ "content": [{ "type": "text", "text": "No results" }] }   // same for timeout AND no match')],
    "ans": [b("Distinguish the two", "json", '// backend timeout\n{ "isError": true,\n  "content": [{ "type": "text", "text": "Search timed out after 10s; retry later" }] }\n\n// genuine no match\n{ "content": [{ "type": "text", "text": "[]" }] }')],
    "tip": "isError: true for failures, a normal empty result for a real no-match, so Claude retries only when it should.",
}
T["mcp_empty_not_error"] = {
    "ctx": [b("Zero matches flagged as error", "json", '{ "isError": true, "content": [{ "text": "no sources" }] }   // coordinator retries forever')],
    "ans": [b("Valid empty result", "json", '{ "isError": false,\n  "content": [{ "type": "text", "text": "No sources matched the query \\"x\\"." }] }')],
    "tip": "No match is a successful answer. Reserve isError for actual failures.",
}
T["vendor_lookup_iserror"] = {
    "ctx": [b("Same empty result for both", "json", '{ "vendor": null }   // DB timeout AND no matching vendor')],
    "ans": [b("Different shapes", "json", '// timeout\n{ "is_error": true, "content": "vendor DB timed out" }\n// no match\n{ "content": "" }    // plain empty')],
    "tip": "Timeouts => error. No-match => empty success. Then records aren't finalized on outages.",
}
T["mcp_iserror_category"] = {
    "ctx": [b("Everything is 'Operation failed'", "text", "timeout, invalid ID, missing record: identical message")],
    "ans": [b("Structured error", "json", '{ "isError": true,\n  "errorCategory": "transient",       // transient | validation | permission | not_found\n  "isRetryable": true,\n  "content": [{ "type": "text", "text": "Tracker timed out; retry in 5s" }] }')],
    "tip": "Return the failure category, retryability, and a readable message so Claude can pick the right recovery.",
}
T["error_metadata_retryable"] = T["mcp_iserror_category"]
T["permission_error_nonretryable"] = {
    "ctx": [b("Permission denied mislabeled as transient", "json", '{ "isError": true, "errorCategory": "transient", "isRetryable": true }   // retries forever')],
    "ans": [b("Correct metadata", "json", '{ "isError": true,\n  "errorCategory": "permission",\n  "isRetryable": false,\n  "content": [{ "type": "text", "text": "Service account cannot read repo X; escalate for access" }] }')],
    "tip": "A permission failure is non-retryable: say so, and the agent escalates instead of looping.",
}
T["error_validation_retryable"] = {
    "ctx": [b("Bare 'Not found' error", "json", '{ "isError": true, "content": "Not found" }   // agent: "no such order"')],
    "ans": [b("Actionable validation error", "json", '{ "isError": true,\n  "errorCategory": "validation",\n  "isRetryable": true,\n  "content": "order_id must look like ORD-12345 (you sent 12345)" }')],
    "tip": "A message stating the expected format lets the agent fix the input and retry on its own.",
}
T["mcp_iserror_exception_handler"] = {
    "ctx": [b("Unhandled exception -> JSON-RPC protocol error", "text", "-32603 Internal error   // agent only learns 'call failed'")],
    "ans": [b("Catch and return a tool result", "python", "try:\n    return refund(order, amount)\nexcept AmountExceedsTotal as e:\n    return {'isError': True,\n            'content': [{'type': 'text',\n                         'text': f'Refund {amount} exceeds order total {e.total}'}]}")],
    "tip": "Business-rule failures should be isError tool results with the violated rule, not protocol errors.",
}
T["mcp_iserror_partial_results"] = {
    "ctx": [b("Failure discards what was found", "json", '{ "isError": true, "content": "registry unreachable" }')],
    "ans": [b("Partial matches + distinct error", "json", '{ "isError": true,\n  "errorCategory": "timeout",\n  "content": "Registry timed out after 3 of 5 shards",\n  "partial_results": [ { "pkg": "left-pad", "version": "1.3.0" } ] }')],
    "tip": "Keep distinct errors and include any matches retrieved before the failure.",
}
T["empty_result_not_error"] = {
    "ctx": [b("Subagent search succeeded with 0 passages", "text", "coordinator retries 3x, then writes 'source unavailable'")],
    "ans": [b("Treat as a valid finding", "text", "Result: no matching passages (success).\nCoordinator: broaden the query OR annotate 'no evidence found in corpus' in the report.")],
    "tip": "A successful empty result is information, not an outage. Don't retry it as if it were an error.",
}
T["tool_description_format_empty"] = {
    "ctx": [b("Agent passes emails; says 'system down' on empty", "json", '{ "name": "lookup_order", "description": "Looks up an order." }')],
    "ans": [b("Document format + empty semantics", "json", '{ "name": "lookup_order",\n  "description": "Look up one order by order number, e.g. ORD-48213 (NOT email). Returns the order, or an empty result when no order matches - empty means no such order, not an outage." }')],
    "tip": "Descriptions should state accepted inputs (with an example) and what an empty result means.",
}
T["mcp_tool_description"] = {
    "ctx": [b("Thin description -> agent prefers built-ins", "json", '{ "name": "search_corpus", "description": "Searches research documents." }')],
    "ans": [b("Say what it returns and when to use it", "json", '{ "name": "search_corpus",\n  "description": "Use INSTEAD of Grep for research documents. Returns ranked passages with source citations and page numbers (Grep returns raw lines without either). Takes a natural-language query." }')],
    "tip": "Agents pick tools from descriptions: state unique outputs and when to prefer it over the built-in.",
}
T["tool_description_boundary"] = {
    "ctx": [b("Rule forces one tool for everything", "text", "system: always use code_search instead of Grep   # now used for single-file lookups")],
    "ans": [b("Boundary language in the description", "json", '{ "name": "code_search",\n  "description": "Symbol search across ALL repositories (prebuilt index). Use for cross-repo questions. For a string in the current checkout, use Grep." }')],
    "tip": "State when each tool applies; blanket 'always use X' rules cause over-use.",
}
T["tool_name_description_disambiguate"] = {
    "ctx": [b("Two near-identical tools", "json", '{ "name": "summarize_source",   "description": "summarizes a source and returns key points" }\n{ "name": "summarize_document", "description": "summarizes a source and returns key points" }')],
    "ans": [b("Distinct names and descriptions", "json", '{ "name": "summarize_web_page", "description": "Summarize a fetched URL (web search results)." }\n{ "name": "summarize_document", "description": "Summarize an UPLOADED file (PDF/whitepaper)." }')],
    "tip": "Rename for distinct function and write when-to-use boundaries. Overlapping text creates misrouting.",
}
T["tool_descriptions_routing"] = {
    "ctx": [b("Log failures routed to the diff tool 1 in 5", "text", "tools: extract_diff / extract_ci_log / extract_manifest   (tool_choice any)")],
    "ans": [b("Describe what each artifact looks like", "json", '{ "name": "extract_ci_log",\n  "description": "Use for CI failure logs: timestamps, stack traces, \\"FAILED\\" lines. Not for diffs (those start with @@ / +++) or manifests." }')],
    "tip": "With tool_choice any, descriptions drive WHICH tool is picked; spell out what each input looks like.",
}
T["prompt_wording_vs_tool_description"] = {
    "ctx": [b("Over-eager directives in the system prompt", "text", "CRITICAL: You MUST call a tool before responding.\nsearch for relevant context before answering   # 'search' == search_tickets' name")],
    "ans": [b("Calm, goal-focused wording", "text", "Use Grep to find code in this repository when a question depends on it.\nUse search_tickets only for issue-tracker tickets.\nAnswer follow-ups from the conversation without tools.")],
    "tip": "Loud absolute rules over-trigger tools. Describe the behaviour you want in plain words.",
}
T["prompt_audit_conflicts"] = {
    "ctx": [b("System prompt", "text", "Always call a tool first before responding.\n## Section A: code search -> ALWAYS use search_a\n## Section B: code search -> ALWAYS use search_b")],
    "ans": [b("What to flag in review", "text", "FLAG: 'always call a tool first' (over-triggers on chat)\nFLAG: two sections mandate different tools for the same task")],
    "tip": "Check system prompts for blanket tool mandates and conflicting instructions before touching descriptions.",
}
T["mcp_resources"] = {
    "ctx": [b("Agent burns turns on discovery", "text", "SELECT * FROM information_schema ...; list wiki pages ...")],
    "ans": [b("Publish catalogs as MCP resources", "json", '{ "resources": [\n  { "uri": "db://schema", "name": "Database schema" },\n  { "uri": "wiki://index", "name": "Wiki page index" },\n  { "uri": "policy://returns", "name": "Returns policy" }\n] }')],
    "tip": "Resources expose read-only reference data without a tool call or a pasted prompt.",
}
T["mcp_scope_user"] = {
    "ctx": [b("Experimental server", "text", "unstable, must stay private, available across YOUR projects")],
    "ans": [b("User scope -> ~/.claude.json", "bash", "claude mcp add --scope user mock-refund-ledger -- node ./ledger-server.js\n# stored in ~/.claude.json (private to you); not in the repo")],
    "tip": "User scope = private, all your projects. Project scope (.mcp.json) is shared via git.",
}
T["mcp_scope_split"] = {
    "ctx": [b("Two needs", "text", "shared GitHub server for all engineers; one private experimental server")],
    "ans": [b(".mcp.json  (committed, shared)", "json", '{ "mcpServers": { "github": { "type": "http", "url": "https://api.githubcopilot.com/mcp/" } } }'),
            b("Private server", "bash", "claude mcp add --scope user log-parser -- node ./parser.js   # ~/.claude.json")],
    "tip": "Shared => .mcp.json in the repo; private/experimental => user scope.",
}
T["mcp_env_expansion"] = {
    "ctx": [b("Secrets committed", "json", '{ "env": { "SEARCH_API_KEY": "sk-live-9f3a..." } }   // never')],
    "ans": [b(".mcp.json", "json", '{\n  "mcpServers": {\n    "search": {\n      "command": "node", "args": ["search-server.js"],\n      "env": { "SEARCH_API_KEY": "${SEARCH_API_KEY}" }\n    },\n    "docs": {\n      "type": "http", "url": "https://docs.example.com/mcp",\n      "headers": { "Authorization": "Bearer ${DOCS_API_TOKEN}" }\n    }\n  }\n}')],
    "tip": "Reference `${VAR}` in env/headers; each developer sets the real value in their shell. Never a literal or default secret.",
}
T["mcp_existing_vs_custom"] = {
    "ctx": [b("Needs", "text", "GitHub issues/PRs + Jira + internal on-call catalog (proprietary API)")],
    "ans": [b("Decision", "text", "GitHub  -> existing MCP server\nJira    -> existing MCP server\nOn-call catalog -> custom MCP server (nothing exists for it)")],
    "tip": "Reuse existing MCP servers for standard services; build custom only for proprietary systems.",
}

# ---------------------------------------------------------------- built-in file tools
T["grep_glob_explore"] = {
    "ctx": [b("Read every file under src/", "text", "context exhausted before tracing begins")],
    "ans": [b("Grep -> Read -> follow imports", "text", "1. Grep \"citation|Citation\"  (find entry points / call sites)\n2. Read only the files returned\n3. Follow their imports to the next files\n4. Repeat; wrapper found? Grep ITS name too")],
    "tip": "Search narrowly first, read what matched, then follow the trail. Never read the whole tree.",
}
T["glob_pattern"] = {
    "ctx": [b("Find files by NAME", "text", "NAME.handler.ts across all packages")],
    "ans": [b("Glob, not Grep", "text", 'Glob  pattern: "**/*.handler.ts"     (matches paths)\nGrep  searches file CONTENTS - wrong tool here')],
    "tip": "Glob matches file names/paths; Grep matches contents.",
}
T["grep_escape_braces"] = {
    "ctx": [b("Grep error", "text", 'Grep pattern: interface{}   -> regex error (unescaped braces)')],
    "ans": [b("Escape regex metacharacters", "text", 'Grep pattern: interface\\{\\}')],
    "tip": "Grep uses regular expressions: escape literal braces and other metacharacters.",
}
T["grep_output_mode"] = {
    "ctx": [b("Grep returns only paths", "text", "default output_mode: files_with_matches")],
    "ans": [b("Ask for the lines", "json", '{ "pattern": "47% of respondents", "output_mode": "content", "-n": true }')],
    "tip": 'output_mode "content" returns matching lines (with line numbers); "files_with_matches" returns paths only.',
}
T["edit_unique_old_string"] = {
    "ctx": [b("Write with only the changed line wipes the file", "text", "Write(notes.md, 'refund_amount: 62.40')   # rest of the file gone\nEdit(old_string='Source: pending')   # matches 9 places -> error")],
    "ans": [b("Edit with a unique old_string", "json", '{ "tool": "Edit",\n  "old_string": "## Batteries\\nSource: pending",\n  "new_string": "## Batteries\\nSource: BNEF 2025" }'),
            b("If still not unique: Read -> modify -> Write whole file", "text", "Read report.md -> change ONLY the intended marker -> Write the complete file")],
    "tip": "Edit for targeted changes (extend old_string to be unique). Fall back to Read + full Write; never partial Write.",
}
