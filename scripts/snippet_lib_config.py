"""Snippet templates: Claude Code configuration & workflows (CLAUDE.md, rules, skills, hooks, CLI)."""


def b(label, lang, code):
    return {"label": label, "lang": lang, "code": code.strip("\n")}


T = {}

# ---------------------------------------------------------------- rules / CLAUDE.md
T["tf_rules_and_hook"] = {
    "ctx": [b(".claude/rules/terraform/conventions.md  (no frontmatter)", "markdown",
              "# Terraform conventions\n- Pin provider versions\n- Tag every resource\n\n<!-- No `paths:` => loads in EVERY session -->")],
    "ans": [
        b(".claude/rules/terraform.md  (scoped load)", "yaml",
          '---\npaths:\n  - "terraform/**/*"\n---\n# Terraform conventions\n- Pin provider versions\n- Tag every resource'),
        b(".claude/settings.json  (guarantee: a hook, not a prompt)", "json",
          '{\n  "hooks": {\n    "PreToolUse": [{\n      "matcher": "Bash",\n      "hooks": [{ "type": "command", "command": ".claude/hooks/block-tf-apply.sh" }]\n    }]\n  }\n}'),
    ],
    "tip": "Scoping = `paths:` frontmatter. A guarantee = a PreToolUse hook. A subdirectory name alone scopes nothing, and IMPORTANT is only a request.",
}
T["rules_paths_frontmatter"] = {
    "ctx": [b(".claude/rules/api.md  (always loaded at launch)", "markdown",
              "# API handler rules\n- Validate input with zod\n- Return typed errors\n\n<!-- no frontmatter => unscoped -->")],
    "ans": [b(".claude/rules/api.md  (loads only for matching files)", "yaml",
              '---\npaths:\n  - "src/api/**/*.ts"\n---\n# API handler rules\n- Validate input with zod\n- Return typed errors')],
    "tip": "A `paths:` list of globs in the rule's YAML frontmatter makes it load only when Claude works with matching files.",
}
T["rules_paths_migrations_glob"] = {
    "ctx": [b("Repo layout", "text",
              "services/billing/migrations/\nservices/orders/migrations/\nservices/auth/migrations/\n... (14 services)")],
    "ans": [b(".claude/rules/migrations.md  (one file, one glob)", "yaml",
              '---\npaths:\n  - "services/*/migrations/**/*"\n---\n# Migration authoring conventions\n- One change per migration\n- Always write a down() step')],
    "tip": "One rule file + one glob beats 14 copied CLAUDE.md files or loading everything into the root file.",
}
T["rules_paths_glob_recursive"] = {
    "ctx": [b(".claude/rules/testing.md", "yaml",
              '---\npaths:\n  - "*.test.tsx"      # matches only the repo ROOT\n---')],
    "ans": [b(".claude/rules/testing.md", "yaml",
              '---\npaths:\n  - "**/*.test.tsx"    # matches src/components/Button.test.tsx\n---')],
    "tip": "`*.test.tsx` only matches at the top level. `**/` makes the glob recurse into every directory.",
}
T["rules_remove_paths"] = {
    "ctx": [b(".claude/rules/legacy.md  (not loaded at launch)", "yaml",
              '---\npaths:\n  - "src/legacy/**/*"   # path-scoped: waits for a matching file\n---\n# Legacy conventions')],
    "ans": [b(".claude/rules/legacy.md  (loads at launch)", "markdown",
              "# Legacy conventions\n<!-- frontmatter removed => unscoped rule, loaded every session -->")],
    "tip": "Path-scoped rules load lazily when a matching file is touched. Want it at launch? Remove `paths:`.",
}
T["rules_paths_loads_on_match"] = {
    "ctx": [b("Session: editing src/handlers/*.ts only", "text",
              "rule .claude/rules/testing.md  paths: [\"**/*.test.ts\"]\n-> no file matching the glob was read/written/edited\n-> rule NOT in context (expected)")],
    "ans": [b("Rule loads when a matching file is touched", "text",
              "Read  src/handlers/user.test.ts   <- matches **/*.test.ts\n-> testing.md injected into context")],
    "tip": "Path-scoped rules load only when a file matching the glob is read, written, or edited.",
}
T["claudemd_import_standards"] = {
    "ctx": [b("Layout", "text", "standards/security.md\nstandards/logging.md\npackages/billing/CLAUDE.md   <- owned by billing maintainers")],
    "ans": [b("packages/billing/CLAUDE.md", "markdown",
              "# Billing package\n@../../standards/security.md\n@../../standards/logging.md\n\n<!-- Only the standards that apply to billing -->")],
    "tip": "`@path` imports let each package pull in just the shared files it needs, with no copy/paste to drift.",
}
T["claudemd_import_relative"] = {
    "ctx": [b("packages/billing/CLAUDE.md  (import never loads)", "markdown", "@standards/billing.md   <!-- resolved relative to THIS file -->")],
    "ans": [b("packages/billing/CLAUDE.md", "markdown", "@../../standards/billing.md   <!-- relative to the CLAUDE.md that imports it -->")],
    "tip": "`@` imports resolve relative to the importing file, not the repo root or the launch directory.",
}
T["claudemd_local_vs_committed"] = {
    "ctx": [b("Repository", "text", "CLAUDE.local.md   <- personal, gitignored by convention\nCLAUDE.md         <- committed, shared")],
    "ans": [b("CLAUDE.md  (committed)", "markdown", "# API conventions\n- Use /v2 route prefix\n- Errors follow RFC 9457")],
    "tip": "CLAUDE.local.md is personal. Anything the whole team must follow belongs in the committed CLAUDE.md.",
}
T["claudemd_nested_dir"] = {
    "ctx": [b("Monorepo", "text", "CLAUDE.md                      <- TypeScript rules for every package\npackages/billing/              <- custom ORM needs extra rules")],
    "ans": [b("packages/billing/CLAUDE.md", "markdown", "# Billing package (extra)\n- Use the custom ORM's .scoped() queries\n\n<!-- loaded alongside the root file when working here -->")],
    "tip": "A CLAUDE.md in a subdirectory adds package-specific rules on top of the root file.",
}
T["claudemd_user_level"] = {
    "ctx": [b("Personal prefs committed to the team file", "text", "<repo>/CLAUDE.md  <- everyone now gets them")],
    "ans": [b("~/.claude/CLAUDE.md  (user scope, all projects, only you)", "markdown", "# My preferences\n- Prefer early returns\n- Terse commit messages")],
    "tip": "~/.claude/CLAUDE.md follows YOU across projects and is never seen by teammates.",
}
T["claudemd_vs_skill_always_on"] = {
    "ctx": [b(".claude/skills/exports/SKILL.md  (loads only when relevant)", "markdown",
              "---\nname: exports\ndescription: Export style\n---\nUse named exports, never default exports.")],
    "ans": [b("CLAUDE.md  (loads every session)", "markdown", "# Code style\n- Use named exports, never default exports.")],
    "tip": "Rules that must apply every time belong in CLAUDE.md. Skills are for on-demand procedures.",
}
T["skill_for_procedure"] = {
    "ctx": [b("CLAUDE.md  (70-line upgrade procedure drowns the short rules)", "markdown",
              "# Rules\n- Use named exports\n## Dependency upgrade procedure\n1. ... (70 lines)")],
    "ans": [
        b("CLAUDE.md  (short rules only)", "markdown", "# Rules\n- Use named exports\n- No default exports"),
        b(".claude/skills/dep-upgrade/SKILL.md  (procedure on demand)", "markdown",
          "---\nname: dep-upgrade\ndescription: Step-by-step dependency upgrade\n---\n1. Run npm outdated\n2. ..."),
    ],
    "tip": "Rarely-run procedures go into a skill so they stop crowding the always-loaded CLAUDE.md.",
}
T["claudemd_trim"] = {
    "ctx": [b("CLAUDE.md after copy/paste", "text", "testing rules ........ 20 lines\nframework tutorial ... 400 lines\nAPI reference ........ 600 lines\nrunner docs .......... 300 lines")],
    "ans": [b("CLAUDE.md  (concise)", "markdown", "# Testing standards\n- Assert behaviour, not implementation\n- Use fixtures from test/factories/\n- One scenario per test")],
    "tip": "Keep CLAUDE.md short and specific. Remove what Claude can infer from the code; emphasis can't fix clutter.",
}
T["claudemd_testing_standards"] = {
    "ctx": [b("Generated tests", "typescript", "it('works', () => {\n  const user = { id: 1, name: 'a' };   // hand-built mock\n  expect(fn(user)).toBeTruthy();       // trivial assertion\n});")],
    "ans": [b("CLAUDE.md", "markdown", "# Testing\n- Use factories: `import { makeUser } from 'test/factories'`\n- Assert specific values, include edge cases\n- A valuable test fails when behaviour breaks")],
    "tip": "Document standards, quality criteria, and available fixtures once in the project CLAUDE.md.",
}
T["claudemd_rules_split"] = {
    "ctx": [b("CLAUDE.md  (600 lines, mixed)", "text", "universal coding standards\n+ testing conventions (only for test files)")],
    "ans": [
        b("CLAUDE.md  (short, universal)", "markdown", "# Standards\n- TypeScript strict\n- No default exports"),
        b(".claude/rules/testing.md", "yaml", '---\npaths:\n  - "**/*.test.*"\n---\n# Testing conventions\n- Use fixtures'),
    ],
    "tip": "Universal rules stay in CLAUDE.md; file-type-specific rules move to a path-scoped rules file.",
}
T["rules_project_vs_user"] = {
    "ctx": [b("~/.claude/rules/testing.md  (your laptop only)", "text", "teammates never receive files under ~/.claude/")],
    "ans": [b("<repo>/.claude/rules/testing.md  (committed)", "text", ".claude/rules/testing.md\n.claude/rules/api-conventions.md\n-> git add && git commit")],
    "tip": "Shared rules live in the project's .claude/rules/ and are committed to version control.",
}
T["claudemd_project_vs_user"] = {
    "ctx": [b("~/.claude/CLAUDE.md  (review criteria; CI never sees it)", "text", "CI runners don't have your home directory")],
    "ans": [b("<repo>/CLAUDE.md  (committed)", "markdown", "# Review criteria\n- Report logic and security bugs\n- Skip style nits")],
    "tip": "CI only sees the repo. Pipeline-relevant instructions must live in the committed project CLAUDE.md.",
}
T["settings_project_vs_user"] = {
    "ctx": [b("~/.claude/settings.json  (only the team lead)", "json", '{ "permissions": { "allow": ["Bash(npm test)"] } }')],
    "ans": [b(".claude/settings.json  (committed, shared)", "json", '{\n  "permissions": {\n    "allow": ["Bash(npm test)"]\n  }\n}')],
    "tip": "User settings are personal. Team-wide permission rules go in the committed .claude/settings.json.",
}
T["spec_then_fresh_session"] = {
    "ctx": [b("After the interview", "text", "Claude interviewed the team about edge cases and tradeoffs.\nNow what?")],
    "ans": [b("Workflow", "bash", "# 1. Have Claude write the spec\n#    > write the full spec to SPEC.md\n# 2. Start clean context, implement from the spec\nclaude \"Implement the plan in SPEC.md\"")],
    "tip": "Interview -> write SPEC.md -> implement in a FRESH session with clean context focused on the spec.",
}
T["interview_pattern"] = {
    "ctx": [b("Task", "text", "Add a caching layer to a legacy billing service.\n(invalidation strategy and failure modes not yet considered)")],
    "ans": [b("Prompt", "text", "I want to add caching to the billing service.\nInterview me first about invalidation rules, failure modes\nand tradeoffs. Ask one cluster of questions at a time.\nDo not write code until we have a spec.")],
    "tip": "The interview pattern surfaces design questions you haven't thought of before any code is written.",
}
T["askuserquestion_interview"] = {
    "ctx": [b("Agent tools", "json", '{ "tools": ["Read", "Grep", "Glob", "Write"] }   // no way to ask the human')],
    "ans": [b("Agent tools + prompt", "json",
              '{ "tools": ["Read", "Grep", "Glob", "Write", "AskUserQuestion"] }\n// prompt: "Question the engineer about invalidation rules,\n//          failure modes and tradeoffs BEFORE writing code."')],
    "tip": "Two parts: prompt the interview, and give the agent AskUserQuestion so questions actually reach the human.",
}

# ---------------------------------------------------------------- skills & commands
T["skill_context_fork"] = {
    "ctx": [b("Two skills", "text", "/license-audit  -> crawls every dependency, long transcript, short verdict\n/api-style      -> short list of conventions for the current file")],
    "ans": [
        b("license-audit/SKILL.md", "yaml", "---\nname: license-audit\ncontext: fork     # verbose work stays in an isolated subagent\n---"),
        b("api-style/SKILL.md", "yaml", "---\nname: api-style\n# no fork: reference guidance must be visible in the main conversation\n---"),
    ],
    "tip": "Fork verbose, task-style skills. Leave short reference-style skills inline.",
}
T["skill_context_fork_context_needed"] = {
    "ctx": [b("SKILL.md", "yaml", "---\nname: find-missing-tests\ncontext: fork\n---\nFind missing tests.   # forked subagent has NO session history")],
    "ans": [b("SKILL.md", "yaml", "---\nname: find-missing-tests\ncontext: fork\n---\nScan src/ for modules without tests (see test/ layout below).\nReturn ONLY a ranked list of paths.\nTest layout: src/x.ts -> test/x.test.ts")],
    "tip": "A forked skill starts empty: write everything the task needs into the skill itself.",
}
T["skill_personal_variant"] = {
    "ctx": [b("Team skill", "text", ".claude/skills/pr-review/SKILL.md   <- committed, shared")],
    "ans": [b("Personal variant (distinct name, your machine only)", "yaml",
              "# ~/.claude/skills/pr-review-strict/SKILL.md\n---\nname: pr-review-strict\ndescription: Stricter PR review\n---")],
    "tip": "A distinct name in ~/.claude/skills/ keeps the team's version intact so you can run both.",
}
T["skill_name_override"] = {
    "ctx": [b("~/.claude/skills/deploy-verbose/SKILL.md", "yaml", "---\nname: deploy      # same name as the shared skill => personal copy wins\n---")],
    "ans": [b("~/.claude/skills/deploy-verbose/SKILL.md", "yaml", "---\nname: deploy-verbose   # unique name => /deploy still runs the shared skill\n---")],
    "tip": "Skill resolution uses the `name` field. Rename the copy and the conflict disappears.",
}
T["skill_allowed_tools"] = {
    "ctx": [b("/scaffold-module  (prompts for every file write)", "text", "Allow Write to src/a.ts?  [y/n]\nAllow Write to src/b.ts?  [y/n]")],
    "ans": [b(".claude/skills/scaffold-module/SKILL.md", "yaml", "---\nname: scaffold-module\nallowed-tools: Write     # pre-approved ONLY while this skill runs\n---")],
    "tip": "`allowed-tools` in skill frontmatter scopes pre-approval to that skill, unlike a global permissions.allow.",
}
T["skill_allowed_tools_scoped"] = {
    "ctx": [b("/verify-build  (prompt for each command)", "text", "Allow Bash(npm run build)?\nAllow Bash(npm run lint)?")],
    "ans": [b("SKILL.md", "yaml", "---\nname: verify-build\nallowed-tools: Bash(npm run *)   # scoped, NOT bare `Bash`\n---")],
    "tip": "Scope the grant: `Bash(npm run *)` approves npm scripts only, while bare `Bash` would approve everything.",
}
T["skill_argument_hint"] = {
    "ctx": [b("User types", "text", "/scaffold-module        <- no arguments, generic output")],
    "ans": [b("SKILL.md", "yaml", "---\nname: scaffold-module\nargument-hint: [module-path] [language]\n---"),
            b("Autocomplete", "text", "/scaffold-module [module-path] [language]")],
    "tip": "`argument-hint` shows the expected arguments while the command is being typed/autocompleted.",
}
T["command_project_vs_user"] = {
    "ctx": [b("Location", "text", "~/.claude/commands/legacy-map.md   <- only on your machine")],
    "ans": [b("Location", "bash", "mkdir -p .claude/commands\nmv ~/.claude/commands/legacy-map.md .claude/commands/\ngit add .claude/commands/legacy-map.md && git commit -m 'share /legacy-map'")],
    "tip": "Project commands live in .claude/commands/ and ship with the repo.",
}
T["command_override_personal"] = {
    "ctx": [b("Same name in two places", "text", ".claude/commands/gen-boilerplate.md        <- team (committed)\n~/.claude/commands/gen-boilerplate.md   <- engineer's personal copy (wins)")],
    "ans": [b("Fix", "bash", "rm ~/.claude/commands/gen-boilerplate.md   # or rename it\n# /gen-boilerplate now resolves to the project version")],
    "tip": "A same-named personal command overrides the project one. Remove or rename it.",
}
T["command_per_section_format"] = {
    "ctx": [b(".claude/commands/sprint-summary.md", "markdown", "Summarize the sprint.\nFormat EVERYTHING as bulleted lists.")],
    "ans": [b(".claude/commands/sprint-summary.md", "markdown",
              "Summarize the sprint with per-section formats:\n- Benchmarks  -> a TABLE (metric | before | after)\n- Migration rationale -> PROSE paragraphs\n- Dependency audit findings -> a bulleted LIST")],
    "tip": "Specify the right format per section instead of one rule for everything.",
}
T["example_in_command_file"] = {
    "ctx": [b("/pr-summary instructions only", "markdown", "Render benchmarks as a table,\nrationale as prose, tasks as a checklist.   # Claude drifts to bullets")],
    "ans": [b("/pr-summary  (add a worked example)", "markdown",
              "## Example output\n### Benchmarks\n| metric | before | after |\n|---|---|---|\n| p95 | 480ms | 310ms |\n\n### Rationale\nWe moved to X because ... (prose)\n\n### Follow-ups\n- [ ] Update runbook")],
    "tip": "Format instructions drift; a concrete example showing each section in its format is far more reliable.",
}

# ---------------------------------------------------------------- hooks
T["pretooluse_block_push_main"] = {
    "ctx": [b("CLAUDE.md  (a request, not enforcement)", "markdown", "Never push directly to main.   <!-- Claude pushed anyway, twice -->")],
    "ans": [b(".claude/settings.json", "json",
              '{\n  "hooks": {\n    "PreToolUse": [{\n      "matcher": "Bash",\n      "hooks": [{ "type": "command", "command": ".claude/hooks/no-push-main.sh" }]\n    }]\n  }\n}'),
            b(".claude/hooks/no-push-main.sh", "bash",
              '#!/bin/bash\ncmd=$(jq -r .tool_input.command)\nif echo "$cmd" | grep -Eq "git push.*(origin )?main"; then\n  echo "Direct pushes to main are blocked" >&2\n  exit 2     # deny the tool call\nfi')],
    "tip": "Must never happen => PreToolUse hook. A PostToolUse hook runs after the push already happened.",
}
T["pretooluse_inspect_tool_input"] = {
    "ctx": [b("Hook denies EVERY call", "json", '{ "matcher": "mcp__dbops__run_migration" }   // staging blocked too')],
    "ans": [b("Hook callback: inspect tool_input, deny conditionally", "python",
              "def pre_tool_use(input):\n    args = input['tool_input']\n    if args.get('target') == 'production':\n        return deny('Production migrations go to the DBA')\n    return allow()   # staging/dev proceed")],
    "tip": "Match on the tool name, then branch on `tool_input` fields. Matchers can't express argument conditions.",
}
T["pretooluse_refund_cap"] = {
    "ctx": [b("PostToolUse is too late", "json", '{ "PostToolUse": [{ "matcher": "mcp__billing__process_refund" }] }  // refund already executed')],
    "ans": [b("PreToolUse hook", "python",
              "def pre_tool_use(input):\n    if input['tool_name'].endswith('process_refund'):\n        if input['tool_input']['amount'] > 300:\n            return {'permissionDecision': 'deny',\n                    'permissionDecisionReason': 'Over $300: escalate_to_human'}")],
    "tip": "Enforce limits BEFORE execution with PreToolUse + `deny`. PostToolUse can't undo a completed action.",
}
T["pretooluse_refund_verified"] = {
    "ctx": [b("System prompt only", "text", "Verify identity with get_customer before process_refund.   # ignored in a few sessions")],
    "ans": [b("PreToolUse hook", "python",
              "verified_ids = set()   # filled when get_customer returns\n\ndef pre_tool_use(input):\n    if input['tool_name'].endswith('process_refund'):\n        if input['tool_input']['customer_id'] not in verified_ids:\n            return deny('Call get_customer first')")],
    "tip": "A compliance requirement needs a programmatic gate (hook), not prompt wording or few-shot examples.",
}
T["pretooluse_ordering_task"] = {
    "ctx": [b("Coordinator prompt says 'synthesis first' - 8% of runs ignore it", "text", "Task(report-generator)   # spawned before synthesis returned")],
    "ans": [b("PreToolUse hook on Task", "python",
              "def pre_tool_use(input):\n    if input['tool_name'] == 'Task' and \\\n       input['tool_input']['subagent_type'] == 'report-generator':\n        if not synthesis_output_exists():\n            return deny('Run synthesis first')")],
    "tip": "Ordering that must be guaranteed is enforced with a hook that rejects out-of-order calls.",
}
T["pretooluse_ordering_read_first"] = {
    "ctx": [b("Prompt: 'read conventions before Write'  (8% of runs skip it)", "text", "Write(src/handler.ts)  <- conventions never read")],
    "ans": [b("PreToolUse hook on Write", "python",
              "read_files = set()   # PostToolUse/Read tracking\n\ndef pre_tool_use(input):\n    if input['tool_name'] == 'Write' and 'CONVENTIONS.md' not in read_files:\n        return deny('Read CONVENTIONS.md first')")],
    "tip": "Block the Write until the prerequisite Read has happened in this session.",
}
T["pretooluse_domain_deny"] = {
    "ctx": [b("Prompt rule in every subagent - still 3% violations", "text", "Do not fetch restricted domains.")],
    "ans": [b("PreToolUse hook on the fetch tool", "python",
              "RESTRICTED = {'paywalled.example', 'licensed.example'}\n\ndef pre_tool_use(input):\n    host = urlparse(input['tool_input']['url']).hostname\n    if host in RESTRICTED:\n        return deny(f'{host} is restricted by licence')")],
    "tip": "A licence rule that must hold 100% belongs in a PreToolUse hook on the one fetch tool.",
}
T["pretooluse_deny_migrations"] = {
    "ctx": [b("System prompt rule - occasionally broken", "text", "Never modify files under migrations/")],
    "ans": [b("PreToolUse hook", "python",
              "def pre_tool_use(input):\n    path = input['tool_input'].get('file_path', '')\n    if path.startswith('migrations/'):\n        return deny('migrations/ is read-only')")],
    "tip": "Guaranteed prevention = PreToolUse `deny`. PostToolUse only alerts after the edit.",
}
T["hooks_deny_wins_async"] = {
    "ctx": [b("Three hooks on process_refund", "text", "1. cap hook      (deny > $200)\n2. audit logger  (log every attempt)\n3. promo hook    (approve promo refunds)")],
    "ans": [b("Design", "json",
              '{\n  "cap": { "event": "PreToolUse", "decision": "deny when amount > 200" },\n  "audit": { "event": "PreToolUse", "async": true },   // cannot change the decision\n  "promo": { "event": "PreToolUse", "decision": "allow" }  // cannot override a deny\n}')],
    "tip": "A deny from one hook is not overridden by another hook's allow, and async hooks can't alter permissions.",
}
T["pretooluse_cap_and_prompt_pref"] = {
    "ctx": [b("Two rules, two mechanisms", "text", "1. Refunds over $200 must NEVER run autonomously\n2. Prefer trying to resolve before escalating")],
    "ans": [b("Mapping", "text", "Hard rule  -> PreToolUse hook: deny process_refund when amount > 200\nPreference -> system prompt: 'Try to resolve before escalating'\n              (probabilistic, may occasionally be skipped)")],
    "tip": "Hard guarantees => hooks. Soft preferences needing judgment => the system prompt.",
}
T["policy_judgment_prompt"] = {
    "ctx": [b("Policy", "text", "Offer a replacement before a refund,\nunless the customer explicitly insists on a refund.")],
    "ans": [b("System prompt (judgment call)", "text", "Normally offer a replacement before processing a refund.\nIf the customer explicitly insists on a refund, you may skip the offer.")],
    "tip": "Rules needing per-case judgment go in the prompt; a hook would block legitimate exceptions.",
}
T["posttool_normalize"] = {
    "ctx": [b("Three CI servers, three formats", "json", '{ "ts": 1767225600, "state": 2 }\n{ "ts": "2026-01-01T00:00:00Z", "state": "failed" }\n{ "ts": "Jan 1 2026", "state": 0 }')],
    "ans": [b("PostToolUse hook scoped to those tools", "python",
              "# matcher: \"mcp__ci_a__.*|mcp__ci_b__.*|mcp__ci_c__.*\"\ndef post_tool_use(input):\n    r = input['tool_response']\n    return {'updatedToolOutput': {\n        'timestamp': to_iso(r['ts']),\n        'status': STATE_NAMES[r['state']]}}   # 2 -> 'failed'")],
    "tip": "Normalize in ONE PostToolUse hook via `updatedToolOutput` so the model only ever sees one consistent format.",
}
T["posttool_updatedtooloutput"] = {
    "ctx": [b("Hook returns block + reason (model still sees raw output)", "json", '{ "decision": "block", "reason": "12 tests passed, 1 failed" }')],
    "ans": [b("Hook returns updatedToolOutput", "json", '{\n  "hookSpecificOutput": {\n    "hookEventName": "PostToolUse",\n    "updatedToolOutput": "12 tests passed, 1 failed (auth.spec.ts)"\n  }\n}')],
    "tip": "`updatedToolOutput` replaces what the model receives. `block`/`reason` and `additionalContext` don't.",
}
T["hook_onfailure_block"] = {
    "ctx": [b("Hook script crashed -> command ran anyway", "json", '{ "type": "command", "command": ".claude/hooks/no-outside-writes.sh" }')],
    "ans": [b("settings.json", "json", '{\n  "type": "command",\n  "command": ".claude/hooks/no-outside-writes.sh",\n  "onFailure": "block"    // a failing hook denies the call (fail closed)\n}')],
    "tip": "Fail closed: configure the hook so its failure denies the tool call.",
}
T["subagent_hooks_audit"] = {
    "ctx": [b("Hand-rolled logging", "text", "system prompt: 'announce every subagent you spawn'   # unreliable")],
    "ans": [b("settings.json", "json", '{\n  "hooks": {\n    "SubagentStart": [{ "hooks": [{ "type": "command", "command": "log-start.sh" }] }],\n    "SubagentStop":  [{ "hooks": [{ "type": "command", "command": "log-stop.sh" }] }]\n  }\n}')],
    "tip": "SubagentStart/SubagentStop hooks fire deterministically, even in unattended runs.",
}
T["sessionstart_hook_new_session"] = {
    "ctx": [b("Resumed session holds stale file reads", "text", "src/citations.ts changed on disk, but the old Read result is still in the transcript")],
    "ans": [b("SessionStart hook", "json", '{\n  "hooks": { "SessionStart": [{\n    "hooks": [{ "type": "command", "command": "git diff --name-only HEAD~20 > .claude/changed.txt && cat .claude/changed.txt" }]\n  }] }\n}'),
            b("or start fresh with a summary", "text", "Prior findings: <structured summary>\nRefactored since: citations.ts, assemble.ts")],
    "tip": "Resumed transcripts don't refresh file contents. Inject what changed, or start new with a structured summary.",
}

# ---------------------------------------------------------------- CLI / modes
T["claude_p"] = {
    "ctx": [b("CI step (hangs until the runner timeout)", "bash", 'claude "Review this PR diff"   # launches the INTERACTIVE session')],
    "ans": [b("CI step", "bash", 'claude -p "Review this PR diff"    # print mode: run, print, exit')],
    "tip": "`-p` (print/non-interactive) is what makes Claude Code usable in a pipeline.",
}
T["json_schema_structured_output"] = {
    "ctx": [b("Parsing prose from `.result`", "bash", 'claude -p "list legacy modules" --output-format json | jq -r .result   # sometimes prose')],
    "ans": [b("Schema-validated output", "bash",
              "claude -p \"list legacy modules\" \\\n  --output-format json \\\n  --json-schema '{\"type\":\"object\",\"properties\":{\"modules\":{\"type\":\"array\"}},\"required\":[\"modules\"]}' \\\n  | jq .structured_output")],
    "tip": "`--json-schema` + `--output-format json` puts validated data in `structured_output`, not in `result`.",
}
T["claude_p_structured_output_check"] = {
    "ctx": [b("Posting script crashes", "javascript", "const out = JSON.parse(stdout);\npostComments(out.structured_output.findings);   // undefined sometimes")],
    "ans": [b("Validate before use", "javascript", "const out = JSON.parse(stdout);\nif (out.subtype !== 'success' || !out.structured_output) {\n  throw new Error('review failed: ' + out.subtype);\n}\npostComments(out.structured_output.findings);")],
    "tip": "Treat a run as valid only when subtype is success AND structured_output exists. Don't parse `result` as a fallback.",
}
T["plan_mode_when"] = {
    "ctx": [b("Task", "text", "Restructure the review service: 45+ files, several viable designs, unfamiliar code")],
    "ans": [b("Workflow", "bash", "claude --permission-mode plan\n> explore the codebase and propose a plan\n# review -> approve plan -> Claude leaves plan mode and implements")],
    "tip": "Plan mode for multi-file, multi-approach, unfamiliar work. Direct execution for small, well-scoped changes.",
}
T["direct_execution_prompt"] = {
    "ctx": [b("Small, well-scoped change", "text", "Handler accepts an empty email; a failing unit test points to the line.")],
    "ans": [b("Direct prompt", "text", "In src/handlers/signup.ts, validateEmail() accepts \"\".\nAdd a non-empty check so test 'rejects empty email' passes.")],
    "tip": "Clear scope + known location => direct execution. Plan mode, subagents and forks add cost without benefit.",
}
T["plan_approve_implement"] = {
    "ctx": [b("Plan mode output", "text", "Plan: create test/fixtures/shared.ts, migrate 40 modules...\n[Approve] [Keep planning]")],
    "ans": [b("Next step", "text", "Approve the plan -> session leaves plan mode -> Claude implements the agreed design.")],
    "tip": "When you agree with the plan, approve it. The same session then carries it out.",
}
T["explore_subagent"] = {
    "ctx": [b("Main conversation floods", "text", "Grep: 412 matches ... Read: 30 files ...   # context nearly full before design starts")],
    "ans": [b("Delegate discovery", "text", "Use the Explore subagent to find every print() call site.\nReturn only a summary (files + counts).\nThen design and implement here in the main conversation.")],
    "tip": "Explore subagents keep verbose discovery output out of the main context; only the summary returns.",
}
T["explore_readonly"] = {
    "ctx": [b("Proposal", "text", "Let Explore also apply the formatting fixes it finds.")],
    "ans": [b("Reality", "text", "Explore is READ-ONLY (no Edit/Write).\nExplore reports -> main conversation applies the fixes.")],
    "tip": "Explore can't edit files. Let the main session apply the changes after Explore reports.",
}
T["clear_after_corrections"] = {
    "ctx": [b("Same correction 3 times", "text", "user: that's a false positive\nClaude: (flags it again)")],
    "ans": [b("Reset", "bash", "/clear\n# restart with a sharper prompt that bakes in what you learned:\n\"Review for logic/security bugs. Do NOT flag X when Y.\"")],
    "tip": "After repeated failed corrections the context is polluted. /clear and restart with a better prompt.",
}
T["at_reference_existing_spec"] = {
    "ctx": [b("Prompt", "text", "Generate unit tests for the payment module.   # repeats existing cases")],
    "ans": [b("Prompt", "text", "@src/payments/payments.spec.ts shows what is covered.\nAdd only scenarios it does NOT already cover.")],
    "tip": "`@file` loads the existing spec so Claude can avoid duplicates.",
}
T["existing_tests_context"] = {
    "ctx": [b("Nightly job prompt", "text", "Generate tests for src/orders.ts")],
    "ans": [b("Nightly job prompt", "text", "Existing tests:\n<file path=\"test/orders.test.ts\">...</file>\nAdd only tests for uncovered cases, in the same assertion style.")],
    "tip": "Include existing tests so Claude avoids duplicates and matches the team's style.",
}
T["sample_rows_null"] = {
    "ctx": [b("Description in words, failed twice", "text", "'It breaks on null values'")],
    "ans": [b("Concrete input -> expected output", "text", "input                        expected\n{name: null}                 {name: \"\"}\n{name: \"\"}                  {name: \"\"}\n{}                           {name: \"\"}")],
    "tip": "Paired input/output samples (null, empty, missing) are unambiguous in a way prose isn't.",
}
T["sample_rows_general_solution"] = {
    "ctx": [b("Overfit fix", "python", "def normalize(v):\n    if v == '3/4/24': return '2024-03-04'    # hard-coded to the samples\n    if v == 'March 4th': return '2024-03-04'\n    ...")],
    "ans": [b("Prompt", "text", "Write a general solution that handles all valid inputs.\nTreat these sample rows only as VERIFICATION, not as the full spec.")],
    "tip": "Tell Claude the examples are tests of a general solution, not the whole requirement.",
}
T["tdd_edge_cases"] = {
    "ctx": [b("Fix-one-break-another loop", "text", "describe case in words -> patch -> earlier case breaks")],
    "ans": [b("Tests first", "typescript", "test('2024-03-04', () => expect(norm('2024-03-04')).toBe('2024-03-04'));\ntest('3/4/24',     () => expect(norm('3/4/24')).toBe('2024-03-04'));\ntest('Mar 4th',    () => expect(norm('Mar 4th')).toBe('2024-03-04'));\n// Then: iterate on the implementation until ALL pass")],
    "tip": "A test suite pins existing behaviour so every iteration is checked against all earlier cases.",
}
T["tests_immutable"] = {
    "ctx": [b("Claude 'fixes' the failing test", "diff", "- expect(migrate({a:null}).a).toBe('')\n+ expect(migrate({a:null}).a).toBe(null)   // test edited to pass")],
    "ans": [b("Prompt", "text", "The tests are the spec. Do NOT edit or remove them.\nIterate only on the implementation until they all pass.")],
    "tip": "State that tests cannot change so Claude fixes the implementation instead of the assertion.",
}
T["failing_test_output_retry"] = {
    "ctx": [b("Weak retry prompt", "text", "Some tests failed, try again")],
    "ans": [b("Strong retry prompt", "text", "FAIL parser.test.ts\n  x parses nested quotes\n    expected: ['a','b\"c']\n    received: ['a','b']\nFix the implementation for these failures.")],
    "tip": "Give the actual failing test names and assertion output so Claude targets real failures.",
}
T["interacting_vs_independent_feedback"] = {
    "ctx": [b("Review findings", "text", "A,B,C: interact inside shared retry helper\nD,E,F: unrelated single-line fixes")],
    "ans": [b("How to send", "text", "Message 1: A + B + C together (they affect each other)\nMessage 2: D  -> verify\nMessage 3: E  -> verify\nMessage 4: F  -> verify")],
    "tip": "Interacting issues go together in one message; independent fixes go one at a time.",
}
T["independent_review_separate_run"] = {
    "ctx": [b("Same session reviews its own fix", "text", "Claude retains its reasoning and is biased toward approving it")],
    "ans": [b("Independent reviewer", "bash", "git diff main > fix.diff\nclaude -p \"Review this diff against the criteria in REVIEW.md\" < fix.diff   # fresh run, no generator context")],
    "tip": "A separate instance given only the diff + criteria reviews without the generator's reasoning.",
}
T["independent_review_subagent"] = {
    "ctx": [b("Fork shares the generator's reasoning", "text", "fork_session -> reviewer inherits the same assumptions")],
    "ans": [b("Standard subagent (fresh context)", "python",
              "Task(subagent_type='reviewer', prompt=(\n  'Review this change.\\n'\n  f'Diff:\\n{diff}\\nFiles: {files}\\nCriteria: {criteria}'))")],
    "tip": "A standard (non-fork) subagent starts clean; pass the diff, files and criteria explicitly.",
}
T["independent_review"] = {
    "ctx": [b("Self-review in the same conversation", "text", "'Double-check your extraction' -> approves almost everything")],
    "ans": [b("Independent instance", "python", "verdict = claude(\n  system='You are a verifier.',\n  user=f'Source:\\n{doc}\\nExtracted:\\n{json}\\nFind fields in the wrong place.')\n# no access to the generating session's context")],
    "tip": "Self-review shares the generator's blind spots. Use a separate instance with only source + output.",
}
T["pilot_sample_before_batch"] = {
    "ctx": [b("Untested prompt on 8,000 modules", "text", "submit_batch(8000 requests)   # discover problems after paying for all of them")],
    "ans": [b("Pilot first", "python", "sample = random.sample(modules, 50)\nfor m in sample:\n    print(claude(prompt, m))    # synchronous, iterate on the prompt\n# only when quality is acceptable:\nsubmit_batch(all_modules)")],
    "tip": "Iterate synchronously on a representative sample before committing a full batch.",
}
T["disable_noisy_category"] = {
    "ctx": [b("Per-category false-positive rate", "text", "security      3%\ncorrectness   4%\nperformance  50%   <- developers now ignore everything\nnaming       48%")],
    "ans": [b("Review prompt", "text", "Report: security, correctness.\n(performance + naming DISABLED until their criteria are reworked)")],
    "tip": "Temporarily remove the noisy categories to restore trust in the accurate ones; reinstate after fixing.",
}

# ---------------------------------------------------------------- scratchpad / memory
T["facts_file_compaction"] = {
    "ctx": [b("Compacted summary", "text", "'connection settings were discussed'    # exact values lost")],
    "ans": [b("FACTS.md  (outside the compacted history)", "markdown", "# Migration facts\n- migration_version: 20260314_add_orders\n- db_port: 5433\n- agreed_timeout: 30s\n\n<!-- Claude re-reads this each turn -->")],
    "tip": "Exact values belong in a file Claude re-reads, not in a lossy summary.",
}
T["scratchpad_compaction"] = {
    "ctx": [b("After several compactions", "text", "re-dispatches finished subtopics, misquotes figures")],
    "ans": [b("scratchpad.md  (append after each result, re-read after compaction)", "markdown", "## Subtopic status\n- [x] grid-storage/batteries  (BNEF 2025: $115/kWh)\n- [x] grid-storage/hydrogen   (IEA: 4% share)\n- [ ] grid-storage/pumped-hydro")],
    "tip": "Persist findings + status to a scratchpad file and re-read it after each compaction.",
}
T["scratchpad_notes_git_history"] = {
    "ctx": [b("Each new session", "text", "repeats discovery; yesterday's conclusions are gone")],
    "ans": [b("Session start prompt", "text", "Read .debug/NOTES.md and `git log --oneline -20` before exploring.\nRecord each confirmed finding in NOTES.md as you go.")],
    "tip": "Findings in a repo file + recent git history re-orient a new session even when teammates keep committing.",
}
T["manifest_resume"] = {
    "ctx": [b("Crash -> restart redoes everything", "text", "coordinator context lost; 60 modules re-migrated")],
    "ans": [b("manifest.json  (written by each subagent)", "json", '{\n  "completed": ["auth", "billing", "orders"],\n  "failed": [{ "module": "search", "error": "timeout" }],\n  "pending": ["payments", "..."]\n}'),
            b("On restart", "python", "done = set(json.load(open('manifest.json'))['completed'])\nfor m in modules:\n    if m not in done:\n        spawn_subagent(m)")],
    "tip": "Durable progress state (manifest) on disk lets a restarted coordinator resume where it stopped.",
}
T["resume_with_changed_files"] = {
    "ctx": [b("Resumed session (stale)", "text", "Transcript still contains Read results of handlers that were rewritten overnight.")],
    "ans": [b("First prompt after --resume", "bash", "claude --resume refund-triage\n> Two files changed overnight: src/handlers/route.ts and src/handlers/escalate.ts.\n> Re-read them before continuing the analysis.")],
    "tip": "Resume to keep context, but tell Claude exactly which files changed so it re-reads only those.",
}
T["new_session_summary_stale"] = {
    "ctx": [b("Many files moved/renamed after the refactor", "text", "old Read/Grep results point at paths that no longer exist")],
    "ans": [b("New session seed", "text", "Findings so far (structured): ...\nFiles changed since: src/billing/* -> src/payments/*\nRe-verify against current code before relying on them.")],
    "tip": "When most of the analysis is stale, start fresh with a structured summary instead of resuming.",
}
T["named_session_resume"] = {
    "ctx": [b("Several unrelated sessions since", "text", "claude --continue   # reopens the MOST RECENT one, not billing-probe")],
    "ans": [b("Name it, then resume by name", "bash", "claude --name billing-probe\n# ... later ...\nclaude --resume billing-probe")],
    "tip": "Name sessions you want to return to; `--continue` just grabs the latest conversation.",
}
T["resume_session_id"] = {
    "ctx": [b("Shared host serving many customers", "text", "claude --continue   # could reopen someone ELSE'S session")],
    "ans": [b("Agent SDK", "python", "# capture from the earlier result message\nsession_id = result.session_id\n# ... customer sends the photo ...\nquery(prompt=photo_msg, options={'resume': session_id})")],
    "tip": "Resume the specific session by its captured ID, never 'most recent' on a shared host.",
}
T["fork_session"] = {
    "ctx": [b("Two designs from one expensive baseline", "text", "Baseline session: 200 invoices analyzed.\nDesign A and B must not influence each other.")],
    "ans": [b("Agent SDK", "python", "for design in (design_a, design_b):\n    query(prompt=design,\n          options={'resume': baseline_id, 'fork_session': True})   # each gets its own branch")],
    "tip": "`fork_session` branches a copy of the baseline so the two attempts stay independent.",
}
T["fork_session_side_effects"] = {
    "ctx": [b("Recorded session issued a real production refund", "text", "process_refund(order=4521)  -> executed")],
    "ans": [b("Plan", "text", "- Run the fork against STAGING (forking doesn't reverse the refund)\n- Keep the original session_id so production can still resume it\n- fork copies the transcript; the original and the fork are separate histories")],
    "tip": "Forking copies conversation state, not real-world side effects.",
}
T["fork_files_not_copied"] = {
    "ctx": [b("Two forks, one project directory", "text", "branch 2 reads notes.md that branch 1 wrote after the fork")],
    "ans": [b("Separate working dirs", "bash", "cp -r project /tmp/fork-a   # fork A: cwd=/tmp/fork-a\ncp -r project /tmp/fork-b   # fork B: cwd=/tmp/fork-b")],
    "tip": "A fork copies the transcript, not files on disk. Isolate file state with separate directories.",
}
T["fork_subagent"] = {
    "ctx": [b("Standard subagent starts empty", "text", "main agent has 20+ turns of billing context")],
    "ans": [b("Fork subagent", "text", "Spawn the drafting subagent as a FORK:\nit starts with a copy of the main agent's conversation so far.")],
    "tip": "A fork inherits the conversation; a standard subagent only sees its prompt.",
}
T["compaction_order_ids"] = {
    "ctx": [b("Lossy summary", "text", "'damaged item confirmed, return eligible, $62.40 refund agreed'   # which order?")],
    "ans": [b("Summary must keep facts tied to their source", "text", "order ORD-1182 (lookup_order #2): damaged item confirmed, $62.40 refund agreed\norder ORD-1190 (lookup_order #3): not discussed")],
    "tip": "Compaction summaries must bind each fact to its order ID and originating tool result.",
}
T["case_facts_block"] = {
    "ctx": [b("Summarized history", "text", "'resolution preference discussed'   # lost: refund ONLY, no store credit")],
    "ans": [b("Persistent case-facts block (never summarized)", "markdown", "## Case facts\n- Customer wants a REFUND only (rejected store credit, turn 3)\n- Order ORD-4521, amount $62.40")],
    "tip": "Pin customer-stated expectations in a case-facts block that is excluded from summarization.",
}
T["trim_tool_output_context_editing"] = {
    "ctx": [b("lookup_vendor returns 40+ fields", "json", '{ "name": "...", "tax_id": "...", "address": "...", ... 37 more }')],
    "ans": [b("Trim in the tool + clear old results", "json", '// tool returns only what extraction needs\n{ "name": "Acme", "tax_id": "AU123", "currency": "AUD" }\n// API: context editing clears old tool results past a token threshold')],
    "tip": "Return only needed fields, and let server-side context editing clear stale tool results.",
}
T["trim_tool_output"] = {
    "ctx": [b("MCP tool returns 50+ fields (5 matter)", "json", '{ "id": 1, "status": "...", ...50 more fields }')],
    "ans": [b("Return only what the workflow uses", "json", '{ "id": 1, "status": "failed", "error": "OOM", "job": "build", "ts": "2026-01-01T00:00:00Z" }')],
    "tip": "Fix verbose results at the source. Telling Claude to ignore fields still spends the context.",
}
