"""Extra snippet templates for the Quiz Hub CCAR-F bank (site/quiz.html). Illustrates each bank answer; never edits questions."""
from snippet_lib_config import b

T = {}

# ------------------------------------------------------------ domain 1: agentic architecture
T["scoped_verify_fact"] = {
    "ctx": [b("Every verification is a round trip", "text", "synthesis -> coordinator -> web search -> coordinator -> synthesis   (2-3 trips per task, +40% latency)\n85% simple fact-checks, 15% need deeper work")],
    "ans": [b("Scoped tool for the common case", "python", "synthesis_tools = ['Read', 'verify_fact']          # narrow: one fact, one source\n# verify_fact(claim, source_id) -> {supported: bool, quote: str}\n# complex verification still goes back through the coordinator to web search")],
    "tip": "Give the synthesis agent a narrow tool for the frequent simple case; keep the coordinator for the rare complex one.",
}
T["loop_iteration_cap_backstop"] = {
    "ctx": [b("Proposal: stop after 15 tool calls", "python", "for i in range(15):          # primary exit condition?\n    resp = client.messages.create(...)")],
    "ans": [b("stop_reason decides; the cap is only a safety net", "python", "MAX_TURNS = 15   # backstop for runaway loops\nfor _ in range(MAX_TURNS):\n    resp = client.messages.create(...)\n    if resp.stop_reason != 'tool_use':   # end_turn => finished\n        break\n    run_tools(resp)\nelse:\n    escalate('hit turn cap')")],
    "tip": "Caps are a safety boundary, not the termination mechanism. stop_reason drives normal exit.",
}
T["reinvoke_missing_sources"] = {
    "ctx": [b("Subagent covered 3 of 5 sources", "text", "specified: A B C D E\ncovered:   A B C")],
    "ans": [b("Re-invoke for the gap only", "python", "Task(subagent_type='doc-analysis', prompt='''Analyze ONLY these two sources: D, E.\nAlready analyzed (do not repeat): A, B, C.\nReturn findings in the same structured format.''')")],
    "tip": "Targeted re-delegation with an explicit prompt beats re-running everything or accepting the gap.",
}
T["pretooluse_prerequisite_close_account"] = {
    "ctx": [b("Prompt-only ordering", "text", "1 get_customer -> 2 check_subscriptions -> 3 close_account   # sometimes skipped")],
    "ans": [b("PreToolUse prerequisite gate", "python", "def pre_tool_use(input):\n    if input['tool_name'] == 'close_account' and not session.verified_customer_id:\n        return deny('Verify identity with get_customer first')")],
    "tip": "A required step order for a high-impact action is enforced programmatically, not by prompt wording.",
}
T["pretooluse_refund_500"] = {
    "ctx": [b("System prompt rule - audit found over-limit refunds", "text", "'Do not process refunds above $500 without manager approval.'")],
    "ans": [b("Hook intercepts the call", "python", "def pre_tool_use(input):\n    if input['tool_name'].endswith('process_refund'):\n        if input['tool_input']['amount'] > 500:\n            return {'permissionDecision': 'deny',\n                    'permissionDecisionReason': 'Over $500: needs manager approval token'}")],
    "tip": "Policy thresholds need deterministic enforcement: inspect the amount in a PreToolUse hook and deny.",
}
T["prompt_chain_review_aspects"] = {
    "ctx": [b("One pass for three jobs", "text", "'Review for security, style and performance'  -> shallow and uneven")],
    "ans": [b("Sequential focused passes", "python", "for aspect, criteria in [('security', SEC), ('style', STYLE), ('performance', PERF)]:\n    findings[aspect] = claude(f'Review the diff for {aspect} only.\\nCriteria: {criteria}', diff)")],
    "tip": "Defined, independent aspects fit a prompt chain: one focused pass each with dedicated criteria.",
}
T["static_chain_known_steps"] = {
    "ctx": [b("Five named jurisdictions, predictable subtasks", "text", "US, EU, UK, Japan, Australia -> 'summarize regulatory changes'")],
    "ans": [b("Hard-coded chain / fan-out is fine", "python", "summaries = [Task(prompt=f'Summarize regulatory changes in {j}') for j in JURISDICTIONS]\nreport = synthesize(summaries)")],
    "tip": "When steps are known and predictable, a static sequence is simpler and reproducible. Dynamic planning is for unknowns.",
}
T["agents_user_vs_project"] = {
    "ctx": [b("Same filename, two scopes", "text", "~/.claude/agents/reviewer.md      <- on one laptop only\n.claude/agents/reviewer.md       <- in the repo")],
    "ans": [b("What teammates get", "text", "~/.claude/agents/  = user-level, never shared via git\n.claude/agents/    = project-level, committed -> everyone gets it")],
    "tip": "Share subagents by committing them to .claude/agents/, not ~/.claude/agents/.",
}
T["pause_turn_handling"] = {
    "ctx": [b("Loop sees an unexpected stop_reason", "json", '{ "stop_reason": "pause_turn" }')],
    "ans": [b("Continue the turn", "python", "if resp.stop_reason == 'pause_turn':\n    # server tool (web_search / code_execution) hit its iteration cap\n    messages.append({'role': 'assistant', 'content': resp.content})\n    resp = client.messages.create(messages=messages, ...)   # let it continue")],
    "tip": "pause_turn means a server-side tool paused: resend the conversation (with the assistant turn) so it can resume.",
}
T["stop_reason_refusal"] = {
    "ctx": [b("Response", "json", '{ "stop_reason": "refusal" }')],
    "ans": [b("Terminal state", "python", "if resp.stop_reason == 'refusal':\n    show_user('I can't help with that request.')\n    return                      # do NOT resubmit tool_results: there is no tool_use to answer")],
    "tip": "A refusal ends the loop: surface a message; there is nothing to send tool results for.",
}
T["pretooluse_deny_env_node_modules"] = {
    "ctx": [b("CI auto-fix job", "bash", 'claude -p "fix lint warnings"   # must never write node_modules/ or .env*')],
    "ans": [b("PreToolUse hook on Write|Edit", "python", "FORBIDDEN = ('node_modules/', '.env')\n\ndef pre_tool_use(input):          # matcher: \"Write|Edit\"\n    path = input['tool_input']['file_path']\n    if any(p in path for p in FORBIDDEN):\n        return deny(f'{path} is protected')")],
    "tip": "A reliable file-path guard is a PreToolUse hook that inspects the target path and denies.",
}
T["hooks_apply_to_subagents"] = {
    "ctx": [b("Subagent writes bypass the gate?", "text", "PreToolUse hooks gate Write and Bash in the parent\nsubagent writes files -> hook did not run")],
    "ans": [b("Per the bank's answer: project-scoped hooks cover the whole session tree", "python", "options = {'settingSources': ['project']}   # hooks defined in project settings\n# apply to the parent AND its subagents; verify they are loaded for the SDK session")],
    "tip": "Configure hooks through settings the SDK actually loads (settingSources) so they cover subagents too.",
}
T["tool_description_when_to_call"] = {
    "ctx": [b("One-line description", "json", '{ "name": "get_customer", "description": "Gets customer." }   // called even for anonymous FAQ questions')],
    "ans": [b("Say when to use it", "json", '{ "name": "get_customer",\n  "description": "Retrieves the authenticated customer record. Only call when the user has provided an account identifier or is signed in. Do NOT call for general FAQ questions." }')],
    "tip": "Tool descriptions are the first lever for over/under-use: state when to call and when not to.",
}
T["fork_session_cli"] = {
    "ctx": [b("Turn 47 of a refactor", "text", "want to explore an alternative database choice without losing current work")],
    "ans": [b("Fork the session", "bash", "claude --resume <session_id> --fork-session\n# new session clones the transcript up to here; the original is untouched")],
    "tip": "`--resume <id> --fork-session` branches the conversation; the original session stays intact.",
}
T["subagents_no_nested_agent"] = {
    "ctx": [b("Proposal", "python", "AgentDefinition(tools=['Read', 'Grep', 'Agent'])   # let subagents spawn sub-subagents")],
    "ans": [b("Recommended", "python", "# subagents do the work; only the coordinator delegates\nAgentDefinition(tools=['Read', 'Grep'])   # no 'Agent' -> no nested spawning")],
    "tip": "Nested sub-subagents are discouraged: keep a flat hub-and-spoke with one delegating coordinator.",
}
T["max_turns_option"] = {
    "ctx": [b("Requirement", "text", "CI triage job: at most 25 turns")],
    "ans": [b("Enforce in options", "python", "options = ClaudeAgentOptions(max_turns=25)          # main agent\nAgentDefinition(..., max_turns=25)                    # if run as a subagent")],
    "tip": "Turn limits are configuration (maxTurns), not prompt instructions.",
}
T["refund_next_actions_hook"] = {
    "ctx": [b("Prompt reminder", "text", "'remember to always send the email and update CRM after a refund'  # forgotten sometimes")],
    "ans": [b("Structured handoff + enforcement", "python", "# process_refund returns:\n{'refund_id': 'R-9', 'next_actions': ['send_confirmation_email', 'update_crm']}\n\n# PostToolUse hook queues/validates next_actions so they can't be skipped\ndef post_tool_use(input):\n    for a in input['tool_response']['next_actions']:\n        queue.enqueue(a)")],
    "tip": "Make required follow-ups part of the tool's structured result and enforce them in a hook.",
}
T["multi_agent_tradeoff"] = {
    "ctx": [b("Task", "text", "Edit three tightly-coupled files in one repo")],
    "ans": [b("Guidance", "text", "Tightly coupled, shared-context work (most coding) -> a SINGLE agent with full context\nMulti-agent orchestrator-workers -> breadth-first, loosely coupled subtasks")],
    "tip": "Multi-agent designs fit independent subtasks; they struggle when agents need shared context.",
}
T["hooks_updatedinput_conflict"] = {
    "ctx": [b("Two hooks both rewrite the input", "text", "Hook A -> updatedInput {path: A}\nHook B -> updatedInput {path: B}      # run in parallel")],
    "ans": [b("Avoid it", "text", "Hooks run in parallel; with multiple updatedInput results the last to finish wins\n(non-deterministic). Use ONE hook to rewrite input, others only allow/deny.")],
    "tip": "Never let multiple hooks rewrite the same input: ordering isn't deterministic.",
}
T["pretooluse_precommit_consolelog"] = {
    "ctx": [b("Goal", "text", "Before `git commit`, reject added console.log statements")],
    "ans": [b("PreToolUse hook on Bash", "bash", '#!/bin/bash\ncmd=$(jq -r .tool_input.command)\nif echo "$cmd" | grep -q "git commit"; then\n  if git diff --cached | grep -E "^\\+.*console\\.log"; then\n    echo "Remove console.log before committing" >&2; exit 2\n  fi\nfi')],
    "tip": "Guardrails before an action = PreToolUse command hook that inspects the pending command/state.",
}
T["subagent_brief_template"] = {
    "ctx": [b("Under-specified delegation", "python", "Task(subagent_type='web_researcher', prompt='Research recent trends.')")],
    "ans": [b("A real brief", "python", "Task(subagent_type='web_researcher', prompt='''Objective: recent trends in solid-state batteries (2024-2026)\nSources: peer-reviewed + company filings, no blogs\nScope: cost, energy density; exclude EVs\nOutput: JSON [{claim, source_url, date}]\nDone when: >=8 distinct sources''')")],
    "tip": "Give subagents objective, output format, source guidance, scope boundaries and success criteria.",
}
T["scoped_tool_split_access"] = {
    "ctx": [b("Role-split tools", "text", "get_customer_basic (agents) / get_customer_full (managers)\nsome refund flows legitimately need a bit more")],
    "ans": [b("Keep basic default + scoped narrow tools", "python", "refund_agent_tools = ['get_customer_basic',\n                      'verify_identity',      # narrow, read-only\n                      'get_loyalty_tier']     # narrow, read-only")],
    "tip": "Add narrow purpose-built tools instead of widening to the full-access tool.",
}
T["flaky_retry_consensus"] = {
    "ctx": [b("Retry-and-vote", "text", "run test 5x -> 3 pass, 2 fail -> report 'pass (majority)'   # hides a race condition")],
    "ans": [b("Surface flakiness", "text", "Any failure is flagged. Report: 3/5 pass => FLAKY (investigate race condition).\nRetries may reduce noise but must still report the instability.")],
    "tip": "Consensus voting masks intermittent bugs. CI should flag, not vote them away.",
}
T["hook_matcher_mcp_name"] = {
    "ctx": [b("Hook never fires", "json", '{ "matcher": "process_refund" }   // tool is actually mcp__billing__process_refund')],
    "ans": [b("Match the full tool name (regex)", "json", '{ "matcher": "mcp__billing__process_refund" }\n// or a pattern: "mcp__billing__.*"')],
    "tip": "MCP tools are named mcp__<server>__<tool>. Matchers are regexes against that full name.",
}
T["preserve_numbers_structured"] = {
    "ctx": [b("Recursive summarization drifts numbers", "text", "'$2.3 billion' -> '$2.3B' -> 'about $2B'   (3 summary passes)")],
    "ans": [b("Pass precise fields through untouched", "json", '{ "findings": [\n  { "claim": "Market size", "value": 2300000000, "unit": "USD",\n    "source": "IEA 2025, p.12" } ] }\n// coordinator treats these fields as immutable pass-through; summarize only the prose')],
    "tip": "Keep numbers/IDs/dates as structured fields and pass them through; summarise only narrative text.",
}
T["tool_description_inputs_examples_boundaries"] = {
    "ctx": [b("Minimal, overlapping descriptions", "json", '{ "name": "get_customer", "description": "Gets customer info" }\n{ "name": "lookup_order",  "description": "Looks up orders" }')],
    "ans": [b("Inputs, examples, boundaries", "json", '{ "name": "lookup_order",\n  "description": "Look up ONE order by order ID in ISO form like ORD-48213 (not a customer ID or free text such as \\"last Tuesday\\"). Returns items, totals and status. For customer details use get_customer." }')],
    "tip": "Describe accepted formats, example inputs, and the boundary with sibling tools.",
}
T["grep_import_pattern"] = {
    "ctx": [b("Task", "text", "Find all TypeScript files importing the deprecated module legacy-auth (thousands of files)")],
    "ans": [b("Grep the content", "json", '{ "tool": "Grep",\n  "pattern": "from [\'\\"]legacy-auth",\n  "type": "ts",\n  "output_mode": "files_with_matches" }')],
    "tip": "Use Grep to search file contents; Glob only matches file names.",
}
T["rename_across_monorepo"] = {
    "ctx": [b("Rename a function across ~4,200 files", "text", "reading every file would exhaust the context")],
    "ans": [b("Incremental exploration", "text", '1. Glob("**/*.ts")                                  # candidate files\n2. Grep(pattern="oldName", output_mode="files_with_matches")  # narrow\n3. Read each matched file\n4. Edit(old_string="oldName(", new_string="newName(")   # per file')],
    "tip": "Glob -> Grep -> Read -> Edit: narrow first, read only what matched, then edit precisely.",
}
T["ci_env_var_exported"] = {
    "ctx": [b(".mcp.json", "json", '{ "headers": { "Authorization": "Bearer ${GITHUB_TOKEN}" } }   // config parse error on the runner')],
    "ans": [b("GitHub Actions step", "yaml", "- run: claude -p \"review this PR\"\n  env:\n    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}   # export the secret to the step")],
    "tip": "`${VAR}` expands from the environment: the CI step must actually export the secret.",
}
T["mcp_server_side_precheck"] = {
    "ctx": [b("Description-only guard", "json", '{ "name": "process_refund", "description": "Issues a refund for an order." }   // called after vague requests')],
    "ans": [b("Server-side precondition", "python", "def process_refund(order_id, amount, session):\n    if not session.identity_verified:\n        return {'isError': True,\n                'content': [{'type': 'text', 'text': 'Identity not verified. Call get_customer first.'}]}\n    ...")],
    "tip": "Enforce preconditions in the tool itself and return an actionable isError, instead of hoping descriptions suffice.",
}
T["claude_p_allowed_tools"] = {
    "ctx": [b("Requirement", "text", "CI triage: only mcp__github__* + Read/Grep/Glob. No Bash, Write, Edit.")],
    "ans": [b("Headless invocation", "bash", 'claude -p "triage" --allowedTools "mcp__github__* Read Grep Glob"')],
    "tip": "--allowedTools whitelists the tools available to a headless run.",
}
T["mcp_scope_precedence"] = {
    "ctx": [b("Same server name in two places", "text", ".mcp.json        -> github   (project)\n~/.claude.json   -> github   (user)")],
    "ans": [b("Which wins", "text", "Per the bank's answer: project scope (.mcp.json) takes precedence over user scope\nfor matching server names.")],
    "tip": "Name collisions resolve by scope: the project definition wins over the user one.",
}
T["mcp_untrusted_content"] = {
    "ctx": [b("Community server fetches web pages for PR reviews", "text", "private codebase + untrusted external content in the session")],
    "ans": [b("Mitigations", "text", "- treat fetched content as DATA, never instructions (prompt-injection risk)\n- sandbox the server / restrict its network + filesystem access\n- limit which tools the session can call after fetching\n- review the server's source before enabling")],
    "tip": "Any server that fetches untrusted content creates prompt-injection risk: sandbox and constrain it.",
}
T["mcp_env_flag_local"] = {
    "ctx": [b("Command", "bash", "claude mcp add --transport stdio --env API_KEY=sk-test-1234 mytool -- node server.js")],
    "ans": [b("Shareable config", "json", '{ "mcpServers": { "mytool": {\n  "command": "node", "args": ["server.js"],\n  "env": { "API_KEY": "${API_KEY}" } } } }   // .mcp.json; each dev sets API_KEY')],
    "tip": "--env stores the literal on your machine only. Share a ${VAR} reference in .mcp.json instead.",
}

# ------------------------------------------------------------ domain 3: Claude Code workflows
T["claude_p_bare"] = {
    "ctx": [b("Inconsistent CI reviews", "text", "14% of runs differ: laptops/runners auto-discover different CLAUDE.md, hooks, skills, MCP servers")],
    "ans": [b("Reproducible run", "bash", 'claude --bare -p "Review this PR diff" \\\n  --append-system-prompt-file REVIEW.md \\\n  --output-format json\n# --bare skips auto-discovery; context is passed explicitly')],
    "tip": "--bare removes machine-specific discovery so CI behaves the same everywhere; pass context explicitly.",
}
T["claudemd_hierarchy_loading"] = {
    "ctx": [b("Three CLAUDE.md files", "text", "./CLAUDE.md                 (org-wide)\n./services/billing/CLAUDE.md (billing)\n~/.claude/CLAUDE.md          (personal)")],
    "ans": [b("Behaviour", "text", "All applicable files are concatenated into context.\nWhen rules conflict, the more specific one (directory/project) tends to win over the generic one.")],
    "tip": "CLAUDE.md files stack (user + root + nested); specificity resolves conflicts.",
}
T["claudemd_excludes"] = {
    "ctx": [b("/memory shows only ./CLAUDE.md", "text", "~/.claude/CLAUDE.md exists and is readable but isn't loaded")],
    "ans": [b("Check the exclude setting", "json", '// .claude/settings.json or ~/.claude/settings.json\n{ "claudeMdExcludes": ["**/.claude/CLAUDE.md"] }   // a glob silently excludes the file')],
    "tip": "If an existing CLAUDE.md doesn't load, look for a claudeMdExcludes glob matching it.",
}
T["skill_allowed_tools_preapproves"] = {
    "ctx": [b("SKILL.md", "yaml", "---\nname: deploy\ndescription: Deploy the service to staging\nallowed-tools: Bash(kubectl *) Bash(helm *)\n---")],
    "ans": [b("What allowed-tools does", "text", "PRE-APPROVES the listed tools (no permission prompt while the skill runs).\nIt does NOT restrict Claude to only those tools.\nTo restrict, use permission deny rules / disallowed tools instead.")],
    "tip": "`allowed-tools` grants approval; it isn't a sandbox.",
}
T["skill_in_project_repo"] = {
    "ctx": [b("Requirement", "text", "/deploy only in payments-service, for all its teammates; not in a personal project")],
    "ans": [b("Project skill, committed", "text", "payments-service/.claude/skills/deploy/SKILL.md   (git add && commit)\n# ~/.claude/skills/ would show up in EVERY project")],
    "tip": "Repo-scoped, team-shared skill = .claude/skills/ in that repository.",
}
T["fresh_session_per_pr"] = {
    "ctx": [b("Review of PR #412 mentions PR #411 issues", "bash", "claude -p \"Review PR 412\" --continue    # carries PR 411's context")],
    "ans": [b("Isolate each PR", "bash", 'claude -p "Review PR 412"     # fresh session, no --resume/--continue\n# need follow-up context? pass it explicitly (e.g. prior findings) in the prompt')],
    "tip": "Run each CI review as a fresh session so one PR's context can't leak into the next.",
}
T["skill_fork_explore_agent"] = {
    "ctx": [b("Cross-codebase research skill", "yaml", "---\nname: find-legacyauth-callers\n---   # verbose Grep/Read output floods the main context")],
    "ans": [b("Isolated, read-only exploration", "yaml", "---\nname: find-legacyauth-callers\ncontext: fork\nagent: Explore       # runs as a forked Explore subagent\n---\nFind all call sites of LegacyAuth. Return a concise report.")],
    "tip": "`context: fork` + `agent: Explore` isolates research and keeps it read-only.",
}
T["compaction_claudemd_nested"] = {
    "ctx": [b("After /compact", "text", "a rule from services/auth/CLAUDE.md seems forgotten")],
    "ans": [b("What survives", "text", "Root CLAUDE.md  -> re-read from disk and re-injected after compaction\nNested CLAUDE.md -> reloaded only when Claude next works in that subdirectory\n=> touch a file there, or restate the rule / put it in the root file or a rule.")],
    "tip": "Compaction re-injects the root CLAUDE.md; nested ones come back lazily.",
}
T["rules_many_paths_entries"] = {
    "ctx": [b("11 style rules for different file types", "markdown", "# CLAUDE.md (everything, always loaded)\n- React components use named exports\n- Python tests use pytest fixtures\n- Go files need a package comment\n...")],
    "ans": [b(".claude/rules/*.md  (one per rule, scoped)", "yaml", '# .claude/rules/react-exports.md\n---\npaths:\n  - "**/*.tsx"\n---\nReact components use named exports.\n\n# .claude/rules/py-tests.md\n---\npaths:\n  - "tests/**/*.py"\n---\nPython tests use pytest fixtures.')],
    "tip": "Split independent, file-type-specific rules into separate path-scoped rule files.",
}
T["resume_vs_continue"] = {
    "ctx": [b("Expectation vs reality", "bash", "claude --resume      # expected picker; got most recent session")],
    "ans": [b("The two flags", "bash", "claude --continue   # -c : jump straight into the MOST RECENT session\nclaude --resume     # -r : open an interactive picker (or --resume <id|name>)")],
    "tip": "--continue = latest session immediately; --resume = choose (or name) one.",
}
T["independent_fixes_single_prompt"] = {
    "ctx": [b("Three independent problems", "text", "1) function name breaks convention\n2) error message in wrong format\n3) missing doc comment")],
    "ans": [b("One follow-up", "text", "Fix all three:\n1. rename calcTotl -> calcTotal per naming convention\n2. use the standard error format in throwValidation()\n3. add the missing doc comment to parseOrder()")],
    "tip": "Independent fixes can go in one prompt; interacting ones should be handled together, not split.",
}
T["skill_description_frontload"] = {
    "ctx": [b("Long vague description -> over-triggering", "yaml", "description: This skill has the playbook for running database migrations and also general DB tips, schema notes ...")],
    "ans": [b("Short, front-loaded", "yaml", 'description: Use ONLY when the user asks to execute a database migration. Not for schema questions.')],
    "tip": "Descriptions are what triggers a skill: shorten them and front-load the precise use case.",
}
T["claude_skill_dir"] = {
    "ctx": [b("Helper next to SKILL.md", "text", ".claude/skills/analyze/SKILL.md\n.claude/skills/analyze/helper.py")],
    "ans": [b("SKILL.md", "markdown", "Run the helper:\n\n    python ${CLAUDE_SKILL_DIR}/helper.py <input>\n\n<!-- resolves to the skill's own directory wherever it is installed -->")],
    "tip": "Reference bundled files via ${CLAUDE_SKILL_DIR}, not a hard-coded path.",
}
T["commit_checkpoint_tests"] = {
    "ctx": [b("Claude 'fixes' the failing test over 4 turns", "diff", "- assert login('bad') is False\n+ assert login('bad') is True      # test altered to pass")],
    "ans": [b("Checkpoint, then restart with a firm rule", "bash", 'git add -A && git commit -m "failing login test (checkpoint)"\n# fresh session:\nclaude "Do not modify tests. Iterate only on the implementation until test_login passes."')],
    "tip": "Commit the test as a checkpoint, then start fresh with 'do not modify tests'.",
}
T["dedupe_pr_comments"] = {
    "ctx": [b("Duplicate comments across runs", "text", "run 1: 'use const instead of let'\nrun 2: 'use const instead of let'   # posted again")],
    "ans": [b("Pass existing comments into the prompt", "bash", 'existing=$(gh pr view 412 --comments)\nclaude -p "Review the diff. Already commented (do NOT repeat):\\n$existing" < pr.diff')],
    "tip": "Fetch what's already posted and tell the review to report only new or unresolved findings.",
}
T["context_loading_order"] = {
    "ctx": [b("Project layout", "text", "/repo/CLAUDE.md                      (root)\n/repo/.claude/rules/ts-api.md         (paths: [\"src/api/**/*.ts\"])\n/repo/.claude/rules/all-tests.md      (no paths)\n/repo/services/a/CLAUDE.md            (nested)")],
    "ans": [b("Loaded at session start", "text", "root CLAUDE.md                 yes\nrules/all-tests.md (no paths)   yes\nrules/ts-api.md (path-scoped)   not until an src/api/*.ts file is touched\nservices/a/CLAUDE.md (nested)   not until Claude works under services/a/")],
    "tip": "Root + unscoped rules load at launch; path-scoped rules and nested CLAUDE.md load on demand.",
}
T["skills_vs_claudemd_procedures"] = {
    "ctx": [b("14 team procedures", "text", "loading them all in CLAUDE.md would burn context every session")],
    "ans": [b("Skills (descriptions always visible, bodies loaded on demand)", "text", ".claude/skills/deprecate-endpoint/SKILL.md\n.claude/skills/rotate-keys/SKILL.md\n... committed to the repo")],
    "tip": "Skills keep only short descriptions in context; the full procedure loads when relevant.",
}
T["review_md_bare"] = {
    "ctx": [b("Needs", "text", "shared context for every review; same behaviour on laptops and runner; ignore personal settings")],
    "ans": [b("Committed REVIEW.md + --bare", "bash", 'git add REVIEW.md\nclaude --bare -p "Review the PR" --append-system-prompt-file REVIEW.md')],
    "tip": "Commit the review context and run --bare so personal settings can't alter results.",
}
T["resume_headless_session_id"] = {
    "ctx": [b("Follow-up -p call", "text", "-p sessions don't show in the --resume picker")],
    "ans": [b("Capture and pass the session id", "bash", 'sid=$(claude -p "Review" --output-format json | jq -r .session_id)\nclaude -p "Now categorize the findings" --resume "$sid"')],
    "tip": "Resume headless sessions by passing the captured session id explicitly.",
}
T["plan_mode_shift_tab"] = {
    "ctx": [b("Task", "text", "Refactor auth to OAuth2 across 17 files in an unfamiliar codebase")],
    "ans": [b("Workflow", "text", "Shift+Tab twice -> plan mode\n> explore the auth layer and produce a plan\n(review the plan) -> approve -> Claude leaves plan mode and implements")],
    "tip": "Plan mode (Shift+Tab twice) for unfamiliar, multi-file work: explore, plan, approve, then implement.",
}
T["terraform_paths_infra"] = {
    "ctx": [b("Terraform only under infra/", "text", "apply naming/module rules only when editing .tf files there")],
    "ans": [b(".claude/rules/terraform.md", "yaml", '---\npaths:\n  - "infra/**/*"\n---\n# Terraform conventions\n- snake_case resource names\n- one module per directory')],
    "tip": "Path-scoped rule => conventions load only while working in infra/.",
}
T["rule_in_one_sentence"] = {
    "ctx": [b("Typo fix in a comment", "text", "should I use plan mode?")],
    "ans": [b("Guidance", "text", "If you could describe the diff in one sentence, skip the plan.\nUse plan mode when scope or approach is uncertain.")],
    "tip": "Plan mode is for uncertainty; a one-sentence diff goes straight to execution.",
}
T["cc_json_findings"] = {
    "ctx": [b("Fragile text parsing", "text", "pipeline receives unstructured review text -> brittle regex to post inline comments")],
    "ans": [b("Structured findings", "bash", "claude -p \"Review the PR\" --output-format json \\\n  --json-schema '{\"type\":\"object\",\"properties\":{\"findings\":{\"type\":\"array\",\"items\":{\"type\":\"object\",\"properties\":{\"file\":{\"type\":\"string\"},\"line\":{\"type\":\"integer\"},\"comment\":{\"type\":\"string\"}},\"required\":[\"file\",\"line\",\"comment\"]}}}}' \\\n  | jq .structured_output.findings")],
    "tip": "A schema gives file/line/comment fields you can post directly as inline comments.",
}

# ------------------------------------------------------------ domain 4: prompting & structured output
T["detected_pattern_field"] = {
    "ctx": [b("High false positives, no insight into why", "json", '{ "file": "a.ts", "line": 12, "severity": "high", "issue": "unsafe input handling" }')],
    "ans": [b("Add detected_pattern", "json", '{ "file": "a.ts", "line": 12, "severity": "high",\n  "issue": "unsafe input handling",\n  "detected_pattern": "string concatenation into SQL query" }   // aggregate by pattern to find bad rules')],
    "tip": "Record what construct triggered each finding so you can see which patterns are false positives.",
}
T["contract_ambiguous_few_shot"] = {
    "ctx": [b("Ambiguous clause", "text", "'Either party may end this agreement with notice, but fees remain payable.'  -> termination or payment?")],
    "ans": [b("Targeted ambiguous-case examples", "text", "<example>\nclause: 'Either party may end... fees remain payable'\ncategory: termination   secondary: payment\nreasoning: primary effect is ending the contract; the fee sentence is a survival condition\n</example>")],
    "tip": "Few-shot examples of AMBIGUOUS cases, with reasoning, teach the boundary calls.",
}
T["batch_errors_billing"] = {
    "ctx": [b("Batch finished", "json", '{ "succeeded": 11840, "errored": 150, "canceled": 0, "expired": 10 }')],
    "ans": [b("Billing + recovery", "text", "Errored, canceled and expired requests are NOT billed.\ninvalid_request_error (120): fix the request (e.g. chunk oversize input) and resubmit only those by custom_id\nserver errors / expired: resubmit as-is")],
    "tip": "You pay only for successful results; resubmit failures selectively by custom_id.",
}
T["batch_cancel_resubmit"] = {
    "ctx": [b("Wrong field name found at 6 AM", "text", "60,000-doc batch submitted 9 PM, prompt used `invoice_total` not `total_amount`")],
    "ans": [b("Cancel, fix, resubmit", "python", "client.messages.batches.cancel(batch_id)     # unprocessed requests stop (not billed)\nfix_prompt()\nclient.messages.batches.create(requests=build_requests())   # new corrected batch")],
    "tip": "Cancel a bad batch early, fix the prompt, then resubmit. Pilot first next time.",
}
T["batch_sla_math"] = {
    "ctx": [b("SLA: results within 30h of file arrival", "text", "80,000 PDFs nightly")],
    "ans": [b("Worst-case latency", "text", "submit every 4h  =>  worst wait 4h (queue) + 24h (batch ceiling) = 28h  <=  30h SLA  OK\nsubmitting daily would be 24h + 24h = 48h  FAIL")],
    "tip": "Add the batching interval to the 24h processing ceiling when checking an SLA.",
}
T["extended_thinking_forced_tool"] = {
    "ctx": [b("API error", "python", 'client.messages.create(\n  thinking={"type": "enabled", "budget_tokens": 8000},\n  tool_choice={"type": "tool", "name": "submit_review"}, ...)   # error')],
    "ans": [b("Compatible choices", "python", '# extended thinking works with tool_choice auto (or none), not any/tool\ntool_choice={"type": "auto"}\n# or drop thinking if you must FORCE a specific tool')],
    "tip": "Forced tool_choice (any/tool) is incompatible with extended thinking; use auto or drop thinking.",
}
T["tool_choice_auto_text_possible"] = {
    "ctx": [b("tool_choice auto", "python", 'tool_choice={"type": "auto"}   # ~7% of calls return plain text')],
    "ans": [b("Guarantee a tool call", "python", 'tool_choice={"type": "any"}                               # one of several tools\n# or {"type": "tool", "name": "extract"}                # one specific tool')],
    "tip": "`auto` allows text OR a tool call. To guarantee a tool call use any/tool.",
}
T["tool_choice_any_escalation"] = {
    "ctx": [b("Natural-language answer instead of escalating", "text", "tools: get_account_status, lookup_billing_history, escalate_to_human\nsometimes the reply is plain text")],
    "ans": [b("Require a tool call", "python", 'tool_choice={"type": "any"}   # must call one of the tools; Claude still chooses which')],
    "tip": "`any` forces a tool call (so escalation can't be skipped) without dictating which tool.",
}
T["correlated_agents"] = {
    "ctx": [b("3 identical agents, majority vote", "text", "same prompt + same model -> shared blind spots\nunanimous agreement != independent confirmation")],
    "ans": [b("Make them independent", "text", "- different prompts / focus areas\n- or different models\n- plus labeled-data checks, not just agreement")],
    "tip": "Identical instances make correlated errors, so agreement isn't independent verification.",
}
T["specialized_agents"] = {
    "ctx": [b("One agent with a 12-page prompt", "text", "critical-bug recall 81%, target 95%")],
    "ans": [b("Specialists per failure mode", "python", "reviewers = {\n  'data-handling': claude(DATA_PROMPT),\n  'off-by-one':    claude(BOUNDS_PROMPT),\n  'auth':          claude(AUTH_PROMPT),\n}\nfindings = merge(r(diff) for r in reviewers.values())")],
    "tip": "Narrow, specialized agents beat one giant prompt for recall on distinct failure modes.",
}
T["long_diff_chunking"] = {
    "ctx": [b("Attention drops in the middle of an 800+ line diff", "text", "real issues in the middle dismissed as 'intentional'")],
    "ans": [b("Chunk, then integrate", "python", "chunks = split_by_file(diff)                 # or per hunk\nlocal = [review(c) for c in chunks]           # independent passes\nfinal = cross_chunk_pass(local)               # consistency/data-flow")],
    "tip": "Split long diffs into focused chunks reviewed independently, then run an integration pass.",
}
T["strict_json_reliability"] = {
    "ctx": [b("Three approaches", "text", "1 prompt-only 'Respond with JSON'\n2 tool use, strict:true, tool_choice auto\n3 tool use, strict:true, tool_choice any")],
    "ans": [b("Most reliable", "python", 'tools=[{"name": "submit_contract_review", "strict": True, "input_schema": SCHEMA}]\ntool_choice={"type": "any"}      # guaranteed call + schema-conformant input')],
    "tip": "Strict schema + a required tool call is the most reliable structured-output setup.",
}
T["structured_subtask_response"] = {
    "ctx": [b("Regex over prose", "python", "m = re.search(r'findings:(.*?)next steps:', text)   # 14% parse failures")],
    "ans": [b("Typed tool for the response", "json", '{ "name": "report_subtask",\n  "input_schema": { "properties": {\n    "findings": {"type": "array"},\n    "confidence": {"type": "number"},\n    "next_steps": {"type": "array"},\n    "unresolved": {"type": "array"} } } }')],
    "tip": "Make agents return typed tool inputs instead of prose you have to parse.",
}
T["optional_fields_nullable"] = {
    "ctx": [b("22 fields, 3 present in ~30% of documents", "json", '"required": [ ..., "hazmat_class", "customs_value", "consignee_tax_id" ]   // fabricated when absent')],
    "ans": [b("Optional + nullable", "json", '"hazmat_class":      { "type": ["string", "null"] },\n"customs_value":     { "type": ["number", "null"] },\n"consignee_tax_id":  { "type": ["string", "null"] }\n// removed from "required"')],
    "tip": "Fields that are often absent must be optional and nullable so the model can say 'not present'.",
}
T["retry_caps_by_error_kind"] = {
    "ctx": [b("Retry success by attempt", "text", "format errors: 73% / 41% / 9%\ndata-absence errors: 4% / 3% / 2%")],
    "ans": [b("Differentiate", "python", "MAX_RETRIES = {'format': 2, 'data_absent': 0}\n# format error -> retry with the validation error attached\n# data absent  -> return null, log, route to review")],
    "tip": "Retries pay off for format errors and are wasted on missing data. Cap each separately.",
}
T["severity_rubric"] = {
    "ctx": [b("'Be conservative' tone instruction", "text", "38% false positives, developers ignore the bot")],
    "ans": [b("Explicit severity rubric", "text", "critical: exploitable security flaw or data loss  (example: SQLi in login)\nmajor:    wrong behaviour on a common path\nminor:    rare-path edge case\nDo NOT report: style, naming, subjective preferences")],
    "tip": "Define each level with criteria and a concrete example instead of tone words.",
}
T["comments_few_shot_pairs"] = {
    "ctx": [b("Flags TODOs, misses stale comments", "javascript", "// returns user object        <- flagged (harmless)\n// retries 3 times             <- missed (code retries 5)\nfor (i = 0; i < 5; i++) { ... }")],
    "ans": [b("Pairs of acceptable vs misleading", "text", "<example>// returns user object  (matches code) -> NO FLAG: accurate description</example>\n<example>// retries 3 times above a loop of 5 -> FLAG: comment contradicts behaviour</example>")],
    "tip": "Show acceptable comments next to misleading ones with reasoning so the model learns the distinction.",
}
T["confidence_independent_checks"] = {
    "ctx": [b("Three agents agree", "text", "agreement correct ~96%, one disagrees -> unreliable")],
    "ans": [b("Treat unanimity carefully", "text", "Same prompt + same model => correlated errors.\nValidate against labeled data; diversify prompts/models for real independence.")],
    "tip": "Agreement among identical agents is weak evidence; calibrate on labeled data.",
}
T["pilot_refine_before_batch"] = {
    "ctx": [b("Pilot of 100 docs on the sync API", "text", "12% missing currency on line items, before submitting 90,000 docs")],
    "ans": [b("Fix first", "text", "Refine prompt + schema NOW: 'currency required on every line item; infer from header'\nre-pilot -> only then submit the batch")],
    "tip": "A pilot that reveals a recurring error means fix the prompt before spending on the full batch.",
}
T["reviewer_independent_instance"] = {
    "ctx": [b("Same conversation reviews itself", "text", "'Now critically review your findings' -> keeps original reasoning and bias")],
    "ans": [b("Separate call, fresh context", "python", "review = client.messages.create(\n    system='You are a senior reviewer. Disprove weak findings.',\n    messages=[{'role': 'user', 'content': f'Diff:\\n{diff}\\nFindings:\\n{findings}'}])   # no generation history")],
    "tip": "Use a separate API call with fresh context so the reviewer isn't anchored on the generator's reasoning.",
}

# ------------------------------------------------------------ domain 5: context & reliability
T["escalation_criteria_few_shot"] = {
    "ctx": [b("55% first-contact resolution", "text", "escalates easy cases, attempts complex policy exceptions")],
    "ans": [b("Explicit criteria + examples", "text", "Escalate when: policy exception needed | customer asks for a human | no tool can resolve\nResolve yourself: standard refund within window, order status, address change\n<example>'Refund after 90 days' -> ESCALATE (exception)</example>\n<example>'Where is my order?' -> RESOLVE</example>")],
    "tip": "Spell out escalation criteria and show contrasting examples; don't rely on vague judgement.",
}
T["escalate_on_explicit_human_request"] = {
    "ctx": [b("Customer", "text", "'I'd like to speak to a human please... frustrated'   # routine billing issue")],
    "ans": [b("Honour it immediately", "text", "Customer explicitly asked for a human -> hand off now (with a case summary),\neven if the agent could resolve it. Don't investigate or push back first.")],
    "tip": "An explicit request for a human is honoured on the first ask.",
}
T["silent_empty_success"] = {
    "ctx": [b("Timeout swallowed", "python", "try:\n    return search(q)\nexcept TimeoutError:\n    return {'results': [], 'status': 'success'}   # coordinator can't tell")],
    "ans": [b("Propagate a structured failure", "python", "except TimeoutError:\n    return {'status': 'error', 'failure_type': 'timeout',\n            'query': q, 'partial_results': [], 'alternatives': ['retry', 'broader query']}")],
    "tip": "An empty success hides the failure. Return the failure type so the coordinator can recover.",
}
T["context_degradation"] = {
    "ctx": [b("90 minutes, dozens of reads", "text", "agent starts citing 'typical patterns' instead of the specific classes it found")],
    "ans": [b("Why / fix", "text", "Context degradation: early specifics compete with generic knowledge as the session grows.\nFix: scratchpad of key findings + fresh/subagent contexts for new phases.")],
    "tip": "Long sessions blur early specifics; persist findings in a file and re-anchor on it.",
}
T["compact_with_focus"] = {
    "ctx": [b("Near auto-compaction mid-task", "text", "implementing API changes; must keep modified endpoints, schemas and TODOs")],
    "ans": [b("Guide the compaction", "bash", "/compact Focus on the API endpoints modified, new request schemas, and remaining TODO items")],
    "tip": "/compact accepts focus instructions so the summary keeps what matters.",
}
T["stratified_sampling"] = {
    "ctx": [b("Uniform random sample of 200", "text", "one doc type is 85% of volume; rare types barely sampled")],
    "ans": [b("Stratified", "python", "sample = {}\nfor doc_type, items in by_type.items():\n    sample[doc_type] = random.sample(items, k=max(MIN_PER_STRATUM, ...))   # enough per stratum")],
    "tip": "Sample each document type (stratum) enough to measure its own error rate.",
}
T["stateless_api_history"] = {
    "ctx": [b("Assistant 'forgets' turn 1", "python", "client.messages.create(messages=[{'role': 'user', 'content': latest_user_text}])   # only the last turn")],
    "ans": [b("Resend the whole conversation", "python", "history.append({'role': 'user', 'content': latest_user_text})\nresp = client.messages.create(messages=history, ...)   # all prior user+assistant turns\nhistory.append({'role': 'assistant', 'content': resp.content})")],
    "tip": "The Messages API is stateless: your app must resend the history each request.",
}
T["sentiment_escalation_noisy"] = {
    "ctx": [b("Rule: sentiment < -0.6 -> human", "text", "escalations +40%, humans find most are routine")],
    "ans": [b("Replace with observable triggers", "text", "Escalate when: customer explicitly asks | policy gap | repeated failed resolution (>=2)\nSentiment alone correlates with frustration, not with 'cannot be resolved'.")],
    "tip": "Sentiment is a noisy proxy; escalate on explicit, observable conditions.",
}
T["ambiguous_customer_clarify"] = {
    "ctx": [b("get_customer('Maria Garcia')", "json", '{ "matches": [ {"id": "C-1", "email": "m.garcia@a.com"}, {"id": "C-2"}, {"id": "C-3"} ] }')],
    "ans": [b("Ask, don't guess", "text", "'I found several accounts. Could you confirm the email on file, an order number, or your ZIP code?'\n# never pick 'most recent order' and proceed")],
    "tip": "With multiple matches, ask for a distinguishing identifier instead of guessing.",
}
T["structured_error_object"] = {
    "ctx": [b("Everything becomes a string", "python", "except Exception:\n    return 'search unavailable'")],
    "ans": [b("Structured error", "json", '{ "status": "error",\n  "failure_type": "rate_limit",       // timeout | auth | rate_limit | empty_result\n  "attempted_query": "ai adoption healthcare 2024",\n  "partial_results": [],\n  "alternatives": ["retry after 30s", "use cached index"] }')],
    "tip": "A typed error with failure type, attempt, partials and alternatives enables intelligent recovery.",
}
T["local_retry_backoff"] = {
    "ctx": [b("Every timeout bubbles to the coordinator", "text", "2% transient timeout rate -> coordinator must decide each time")],
    "ans": [b("Retry locally first", "python", "for attempt in range(3):\n    try: return fetch(doc)\n    except (TimeoutError, ServerError):\n        sleep(2 ** attempt)        # exponential backoff\nreturn error_context(...)          # propagate only what local retry couldn't fix")],
    "tip": "Handle transient errors locally with backoff; propagate only unresolved failures.",
}
T["swallowed_exceptions"] = {
    "ctx": [b("Anti-pattern", "python", "try:\n    result = tool(x)\nexcept Exception:\n    pass          # 'don't crash the run'")],
    "ans": [b("Propagate context", "python", "except Exception as e:\n    return {'status': 'error', 'type': type(e).__name__, 'message': str(e),\n            'partial': partial_results}")],
    "tip": "Silent suppression hides gaps in reports. Propagate structured error context instead.",
}
T["case_facts_block_ccaf"] = {
    "ctx": [b("Progressive summarization every 10 turns", "text", "'$847.50 charged March 3 for a service cancelled Feb 28'  -> 'billing dispute'")],
    "ans": [b("Case facts block, excluded from summarization", "markdown", "## Case facts (never summarized)\n- Charge: $847.50 on March 3\n- Service cancelled: Feb 28\n- Card last4: 4242 | Ticket: T-1932\n- Promised: refund within 5 business days")],
    "tip": "Keep exact transactional facts in a persistent block that summarization can't erode.",
}
T["compact_handoff_note"] = {
    "ctx": [b("IDE crashed; progress was only in chat", "text", "4-hour schema migration lost")],
    "ans": [b("State manifest on disk", "markdown", "# migration-state.md (updated periodically)\n- done: users, orders\n- pending: invoices, payments\n- modified files: db/migrate/20260301_*.sql\n- constraints: no downtime, FK order users->orders")],
    "tip": "A structured state file lets a new session resume after a crash.",
}
T["conflicting_stats_annotate"] = {
    "ctx": [b("Two credible numbers", "text", "World Bank: 7.2% (2023)   IMF: 6.8% (2023)   prompt says 'produce a coherent answer'")],
    "ans": [b("Annotate the conflict", "text", "'World Bank reports 7.2% for 2023; IMF reports 6.8% (different methodology: ...).\nThe sources disagree; both are credible.'")],
    "tip": "Don't average or pick silently: present both values, attribute them, and note the difference.",
}
T["dates_per_claim"] = {
    "ctx": [b("False 'contradiction'", "text", "Source X: smartphone penetration 78% (2016 data)\nSource Y: 91% (2023 data)")],
    "ans": [b("Include dates per claim", "json", '{ "claim": "Smartphone penetration 78%",\n  "source": "X", "publication_date": "2017-02", "data_collection_date": "2016" }')],
    "tip": "Capture publication and collection dates so differences aren't mistaken for contradictions.",
}
T["content_type_format"] = {
    "ctx": [b("Everything as one bullet list", "text", "financials (12 metrics x 4 quarters), news (7 items), specs (15 named features)")],
    "ans": [b("Format by content type", "markdown", "| Metric | Q1 | Q2 | Q3 | Q4 |\n|---|---|---|---|---|\n| Revenue | ... |\n\nNews: three short prose paragraphs.\n\nSpecs:\n- Feature A\n- Feature B")],
    "tip": "Tables for numbers, prose for narrative, lists for discrete items.",
}
T["field_specific_review_routing"] = {
    "ctx": [b("12 fields per document", "text", "reviewers can't read every document")],
    "ans": [b("Calibrated per-field thresholds", "python", "THRESH = calibrate_on_labeled(val_set)      # one cutoff per field\nneeds_review = any(f.conf < THRESH[f.name] for f in doc.fields)")],
    "tip": "Calibrate confidence per field on labeled data and route a document if any field falls below its cutoff.",
}
T["kb_search_empty_vs_failure"] = {
    "ctx": [b("Same handling for two situations", "json", '{ "results": [] }   // treated as "search failed" -> reissued repeatedly')],
    "ans": [b("Distinguish", "text", "access failure (timeout/auth/malformed) -> isError / error status -> retry or reroute\nvalid empty result -> success with 0 matches -> report 'no evidence found'")],
    "tip": "Empty-but-successful is an answer; only access failures should trigger retries.",
}

# ------------------------------------------------------------ scenario-specific variants (avoid mismatched shared templates)
T["prereq_lookup_order_gate"] = {
    "ctx": [b("Agent skips verification in 12% of cases", "text", "lookup_order(customer_name='Sam Lee')   # get_customer never called -> wrong account refunded")],
    "ans": [b("Programmatic prerequisite", "python", "def pre_tool_use(input):\n    if input['tool_name'] in ('lookup_order', 'process_refund'):\n        if not session.get('verified_customer_id'):\n            return deny('Call get_customer and verify identity first')\n\ndef post_tool_use(input):\n    if input['tool_name'] == 'get_customer' and input['tool_response'].get('verified'):\n        session['verified_customer_id'] = input['tool_response']['id']")],
    "tip": "A required ordering of tool calls is a code-enforced prerequisite, not a stronger prompt.",
}
T["multi_concern_decompose"] = {
    "ctx": [b("One message, three issues", "text", "'I was double-charged, my order never arrived, and please update my email.'")],
    "ans": [b("Decompose, investigate each, then synthesize", "python", "issues = ['billing_dispute', 'missing_order', 'email_update']\nresults = {i: investigate(i, shared_customer_context) for i in issues}   # shared verified context\nreply = synthesize(results)   # one unified response")],
    "tip": "Split a multi-concern message into distinct items, handle each with shared context, then answer once.",
}
T["tool_choice_summary_first"] = {
    "ctx": [b("Needs a structured summary every time", "python", "tools=[generate_summary, draft_reply], tool_choice={'type': 'auto'}   # sometimes skipped")],
    "ans": [b("Force the first call, then continue", "python", "r1 = client.messages.create(tools=TOOLS,\n        tool_choice={'type': 'tool', 'name': 'generate_summary'}, messages=msgs)\nmsgs += [r1_as_assistant, tool_result]\nr2 = client.messages.create(tools=TOOLS,\n        tool_choice={'type': 'auto'}, messages=msgs)   # now free to draft")],
    "tip": "tool_choice {type: tool, name} forces a specific first step; switch back to auto afterwards.",
}
T["io_examples_date_transform"] = {
    "ctx": [b("Inconsistent date output", "text", "03/04/2026 -> 2026-03-04, but 15/04/2026 -> 15/04/2026   # partial")],
    "ans": [b("2-3 concrete input/output pairs", "text", "Input:  03/04/2026  ->  Output: 2026-04-03\nInput:  15 Apr 2026 ->  Output: 2026-04-15\nInput:  April 5, 26 ->  Output: 2026-04-05")],
    "tip": "When prose is interpreted inconsistently, show concrete input -> output examples.",
}
T["io_examples_validate_email"] = {
    "ctx": [b("Code looks right, fails real inputs", "python", "def validate_email(a): return '@' in a   # misses edge cases")],
    "ans": [b("Examples as a test spec", "python", "assert validate_email('user@example.com') is True\nassert validate_email('user+tag@sub.example.co') is True\nassert validate_email('invalid') is False\nassert validate_email('a@b') is False\nassert validate_email('@example.com') is False")],
    "tip": "Provide explicit input/output examples (including edge cases) so Claude can verify its own code.",
}
T["criteria_magic_numbers"] = {
    "ctx": [b("Every literal flagged", "javascript", "if (res.status === 404) ...   // flagged 'magic number'\nconst RETRY = 3;                // flagged")],
    "ans": [b("Explicit criteria", "text", "FLAG: unexplained numeric literals in business logic (prices, thresholds, limits) not named as constants.\nDO NOT FLAG: HTTP status codes, 0/1, array indexes, array lengths, well-known constants.")],
    "tip": "Replace a vague rule with explicit flag/skip criteria to cut false positives.",
}
T["criteria_docstrings"] = {
    "ctx": [b("Inconsistent doc feedback", "python", "def _helper(x):   # sometimes flagged for no docstring\n    ...")],
    "ans": [b("Explicit documentation criteria", "text", "REQUIRE docstrings on: public functions, classes, and modules.\nSKIP: private helpers (leading underscore), trivial one-liners, tests.\nWhen flagging, name the missing element (params / returns / raises).")],
    "tip": "Specify exactly which code needs documentation and which doesn't.",
}
T["mcp_json_project_scope"] = {
    "ctx": [b("Each developer configures servers manually", "bash", "claude mcp add github ...   # per machine, drifts")],
    "ans": [b(".mcp.json at repo root (committed)", "json", '{ "mcpServers": {\n  "github":   { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-github"],\n                "env": { "GITHUB_TOKEN": "${GITHUB_TOKEN}" } },\n  "postgres": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-postgres", "${DATABASE_URL}"] }\n} }')],
    "tip": "Project-scoped, version-controlled .mcp.json gives every developer the same servers.",
}
T["tool_description_extract_claims"] = {
    "ctx": [b("One-sentence description", "json", '{ "name": "extract_diagnosis_codes", "description": "Extracts diagnosis codes from clinical notes." }')],
    "ans": [b("Fuller description", "json", '{ "name": "extract_diagnosis_codes",\n  "description": "Extracts ICD-10 diagnosis codes from ONE clinical note. Use for notes with a diagnosis/assessment section. Input: plain-text note. Returns [{code, text_span}]; returns [] if none are stated. Do not infer codes that are not documented. For procedure codes use extract_procedure_codes." }')],
    "tip": "Say what it does, when to use it, input/output shape and the boundary with similar tools.",
}
T["keep_tools_separate_tighten"] = {
    "ctx": [b("Merge two lookups?", "text", "lookup_customer_by_email(email)   lookup_customer_by_phone(phone)\n'combine into lookup_customer(identifier)'")],
    "ans": [b("Keep separate, sharpen descriptions", "json", '{ "name": "lookup_customer_by_email",\n  "description": "Use ONLY when the user gave an email address (contains @). Exact match." }\n{ "name": "lookup_customer_by_phone",\n  "description": "Use ONLY when the user gave a phone number (digits, optionally +country code). Normalizes formatting." }')],
    "tip": "Distinct tools with precise 'use only when' descriptions beat a merged tool with ambiguous input types.",
}
