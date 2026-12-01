"""Snippet templates: Messages API, tool_choice, structured output, extraction, batches, prompting."""
from snippet_lib_config import b

T = {}

# ---------------------------------------------------------------- tool_choice / tool use
T["tool_choice_any"] = {
    "ctx": [b("tool_choice left at auto", "python", 'client.messages.create(\n    tools=[invoice_tool, receipt_tool, po_tool],\n    tool_choice={"type": "auto"},   # ~1 in 20 replies is plain text\n    ...)')],
    "ans": [b("Require a tool call; Claude still picks WHICH tool", "python", 'client.messages.create(\n    tools=[invoice_tool, receipt_tool, po_tool],\n    tool_choice={"type": "any"},    # must call one of them\n    ...)')],
    "tip": '`{"type":"any"}` guarantees a tool call while leaving the choice of schema to Claude.',
}
T["tool_choice_forced_tool"] = {
    "ctx": [b("Sometimes enrich_citations runs first", "text", "enrich_citations -> citations with missing dates")],
    "ans": [b("First request per document", "python", 'client.messages.create(\n    tools=[extract_metadata, enrich_citations, summarize_section],\n    tool_choice={"type": "tool", "name": "extract_metadata"},\n    ...)\n# later requests: switch back to {"type": "auto"}')],
    "tip": 'Force a specific first call with `{"type":"tool","name":...}`. A prompt rule or strict:true does not order calls.',
}
T["tool_choice_forced_then_auto"] = {
    "ctx": [b("Forced on EVERY request -> loops forever", "python", 'tool_choice={"type": "tool", "name": "extract_metadata"}   # same on every turn')],
    "ans": [b("Force once, then auto", "python", '# turn 1\ntool_choice={"type": "tool", "name": "extract_metadata"}\n# follow-up turns carrying the tool_result\ntool_choice={"type": "auto"}')],
    "tip": "A forced tool_choice repeats every turn. Switch to auto after the guaranteed first call.",
}
T["tool_choice_forced_disable_parallel"] = {
    "ctx": [b("Runs return other tools, prose, or parallel calls", "python", 'tools=[report_review_findings, suggest_test_cases]\ntool_choice={"type": "auto"}')],
    "ans": [b("Exactly one, specific call", "python", 'tool_choice={\n    "type": "tool",\n    "name": "report_review_findings",\n    "disable_parallel_tool_use": True,\n}')],
    "tip": "Forced `tool` picks the tool; `disable_parallel_tool_use: true` limits it to a single call.",
}
T["tool_choice_disable_parallel"] = {
    "ctx": [b("tool_choice any -> multiple tool_use blocks", "python", 'tool_choice={"type": "any"}   # harness handles one call per turn')],
    "ans": [b("One call per response", "python", 'tool_choice={"type": "any", "disable_parallel_tool_use": True}')],
    "tip": "`disable_parallel_tool_use` lives inside the tool_choice object. Prompts and strict don't limit call count.",
}
T["tool_choice_auto_text_note"] = {
    "ctx": [b("tool_choice any -> no text before the tool call", "python", 'tool_choice={"type": "any"}   # Claude goes straight to the tool, note never written')],
    "ans": [b("Auto + prompt", "python", 'tool_choice={"type": "auto"}\n# system: "First write a brief note on ambiguities, THEN call extract_invoice."')],
    "tip": "`any`/`tool` suppress text before the call. Use `auto` when you want an explanatory note first.",
}
T["tool_use_block_parse"] = {
    "ctx": [b("Parsing the first block as text", "javascript", "const data = JSON.parse(response.content[0].text);   // fails when Claude adds prose")],
    "ans": [b("Read the tool_use block's input", "javascript", "const block = response.content.find(b => b.type === 'tool_use');\nconst data = block.input;   // already an object matching input_schema")],
    "tip": "With a tool + input_schema the structured data is in the `tool_use` block's `input`, not in text.",
}
T["strict_tool_for_json"] = {
    "ctx": [b("Prefill / 'respond with JSON'", "python", 'messages=[{"role":"user","content":doc},\n          {"role":"assistant","content":"{"}]   # still breaks: missing fields, wrong types')],
    "ans": [b("Tool with schema + strict", "python", 'tools=[{\n  "name": "extract_invoice",\n  "strict": True,\n  "input_schema": {"type":"object",\n     "properties": {"total": {"type":"number"}, "vendor": {"type":"string"}},\n     "required": ["total","vendor"]}\n}]\n# read block.input from the tool_use block')],
    "tip": "strict + input_schema removes syntax failures (malformed JSON, missing required fields, wrong types).",
}
T["strict_semantic_limits"] = {
    "ctx": [b("Schema-valid but wrong", "json", '{ "line_items": [{"amount": 40}, {"amount": 60}],\n  "stated_total": 150,   // sums to 100\n  "customer": "Acme Pty Ltd" }   // vendor name in customer field')],
    "ans": [b("Strict removes syntax errors; code checks meaning", "python", "assert sum(i['amount'] for i in d['line_items']) == d['stated_total']\n# + business rules (field placement, ranges, cross-field consistency)")],
    "tip": "Strict guarantees structure, not correctness. Semantic checks stay in application code.",
}
T["business_rule_validation"] = {
    "ctx": [b("Parses fine, totals disagree", "json", '{ "line_items_sum": 145.00, "stated_total": 150.00 }')],
    "ans": [b("Validate in code, retry with the specific error", "python", "calc = sum(i['amount'] for i in d['line_items'])\nif calc != d['stated_total']:\n    retry(error=f'Line items sum to {calc}, stated_total is {d[\"stated_total\"]}')")],
    "tip": "Schemas can't express 'field A equals sum of B'. Compute it in code and feed the exact error back.",
}
T["tool_result_roundtrip"] = {
    "ctx": [b("Service fetched the file; how to return it?", "text", "assistant: tool_use(id=toolu_01, name=fetch_file, input={path: 'a.py'})")],
    "ans": [b("Append assistant turn + user tool_result, resend full history", "python", 'messages += [\n  {"role": "assistant", "content": response.content},     # includes the tool_use\n  {"role": "user", "content": [{\n     "type": "tool_result",\n     "tool_use_id": "toolu_01",       # must match the tool_use id\n     "content": file_text}]},\n]\nresponse = client.messages.create(messages=messages, ...)')],
    "tip": "Tool results go in a USER message as `tool_result` blocks matching each `tool_use_id`. The API is stateless.",
}
T["tool_result_parallel_error"] = {
    "ctx": [b("Two tool_use blocks, one backend timed out", "text", "tool_use toolu_A get_customer  -> ok\ntool_use toolu_B lookup_order  -> timeout")],
    "ans": [b("One tool_result per call, together, errors flagged", "json", '{ "role": "user", "content": [\n  { "type": "tool_result", "tool_use_id": "toolu_A", "content": "{...customer...}" },\n  { "type": "tool_result", "tool_use_id": "toolu_B", "is_error": true,\n    "content": "lookup_order timed out" }\n] }')],
    "tip": "Every tool_use needs a matching tool_result in the same user message; flag failures with is_error: true.",
}
T["tool_result_order_text"] = {
    "ctx": [b("400 formatting error", "json", '{ "role": "user", "content": [\n  { "type": "text", "text": "Here is the order:" },       // text first = rejected\n  { "type": "tool_result", "tool_use_id": "toolu_01", "content": "..." }\n] }')],
    "ans": [b("tool_result blocks first", "json", '{ "role": "user", "content": [\n  { "type": "tool_result", "tool_use_id": "toolu_01", "content": "..." },\n  { "type": "text", "text": "Here is the order:" }\n] }')],
    "tip": "In the user message, tool_result blocks must come before any text content.",
}
T["tool_result_missing_assistant"] = {
    "ctx": [b("Formatting error: history lacks the tool_use turn", "python", 'messages = [user_msg, {"role":"user","content":[tool_result]}]')],
    "ans": [b("Include the assistant message with tool_use", "python", 'messages = [user_msg,\n            {"role":"assistant","content": response.content},   # contains tool_use\n            {"role":"user","content":[tool_result]}]')],
    "tip": "A tool_result must follow the assistant message containing the matching tool_use.",
}
T["agent_loop_stop_reason"] = {
    "ctx": [b("Brittle termination", "python", 'if "Final report complete" in text:   # mid-task summary triggers it\n    break')],
    "ans": [b("Drive the loop with stop_reason", "python", 'while True:\n    resp = client.messages.create(...)\n    if resp.stop_reason == "tool_use":\n        run_tools(resp)               # continue\n    elif resp.stop_reason == "end_turn":\n        break                         # complete\n    elif resp.stop_reason == "max_tokens":\n        handle_truncation(resp)       # NOT complete')],
    "tip": "tool_use => keep going; end_turn => done; max_tokens => truncated. Never parse text for completion.",
}
T["agent_loop_adaptive"] = {
    "ctx": [b("Pre-enumerated plan can't handle surprises", "text", "step 1..N fixed in advance; hidden API dependency not in the list")],
    "ans": [b("Feed each result back so the model picks the next action", "python", "while resp.stop_reason == 'tool_use':\n    results = run_tools(resp)\n    messages += [assistant(resp), user(results)]   # next action chosen from what was found\n    resp = client.messages.create(messages=messages, ...)")],
    "tip": "Model-driven loops adapt because each tool result informs the next decision.",
}
T["tool_result_is_error_bash"] = {
    "ctx": [b("Bash call was denied", "text", "bash: permission denied")],
    "ans": [b("Report it and keep looping", "json", '{ "type": "tool_result", "tool_use_id": "toolu_07",\n  "is_error": true, "content": "Permission denied: /etc/shadow" }')],
    "tip": "Return failures as tool_result with is_error true so Claude can adapt; don't end the loop or retry blindly.",
}
T["parallel_task_calls"] = {
    "ctx": [b("Two independent investigations", "text", "billing dispute + separate return")],
    "ans": [b("Both Task calls in ONE assistant message; results back together", "python", "# assistant turn contains 2 tool_use blocks (Task, Task)\nmessages.append({'role':'user','content':[\n    tool_result(id_a, billing_report),\n    tool_result(id_b, return_report)]})")],
    "tip": "Emit multiple Task calls in a single response to run in parallel, and return all results in one message.",
}

# ---------------------------------------------------------------- schema design
T["nullable_field"] = {
    "ctx": [b("Required string -> fabricated values", "json", '"related_ticket": { "type": "string" },\n"required": ["related_ticket"]    // PR mentions no ticket => model invents "PROJ-123"')],
    "ans": [b("Nullable so 'absent' is a legal answer", "json", '"related_ticket": { "type": ["string", "null"] }\n// required may stay, but null is allowed -> {"related_ticket": null}')],
    "tip": "If a value can be absent, let the schema say so. Required fields push the model to invent plausible values.",
}
T["explicit_null_rules"] = {
    "ctx": [b("Vague instruction", "text", "'Skip any field you are not confident about'   # same fields appear/vanish across runs")],
    "ans": [b("Explicit extract-vs-null rules", "text", "Extract `vendor` when it appears in the header OR footer table.\nReturn null for `po_number` only if no PO label or number exists anywhere.\nNever omit a field: return the key with null.")],
    "tip": "Replace a fuzzy confidence instruction with concrete rules for when to extract vs return null.",
}
T["enum_other"] = {
    "ctx": [b("Closed enum forces bad fits", "json", '"category": { "enum": ["bug","security","performance","style"] }   // licensing -> "style"')],
    "ans": [b("Add 'other' + detail", "json", '"category": { "enum": ["bug","security","performance","style","other"] },\n"category_detail": { "type": ["string","null"],\n   "description": "Required when category = other, e.g. licensing, accessibility" }')],
    "tip": 'An "other" value + free-text detail preserves out-of-list items without losing the enum structure.',
}
T["split_tool_purpose_specific"] = {
    "ctx": [b("One tool, free-text instruction", "json", '{ "name": "manage_account", "input_schema": { "properties": { "instruction": { "type": "string" } } } }')],
    "ans": [b("Purpose-specific tools with schemas", "json", '[ { "name": "update_address",  "input_schema": {"properties":{"customer_id":{},"address":{}}} },\n  { "name": "apply_credit",    "input_schema": {"properties":{"customer_id":{},"amount":{}}} },\n  { "name": "cancel_plan",     "input_schema": {"properties":{"customer_id":{},"reason":{}}} } ]')],
    "tip": "Narrow tools with typed inputs and clear outputs beat one tool that interprets free text.",
}
T["constrain_tool_input"] = {
    "ctx": [b("Generic fetch_url", "json", '{ "name": "fetch_url", "input_schema": { "properties": { "url": { "type": "string" } } } }   // fetches anything')],
    "ans": [b("Constrained tool", "json", '{ "name": "load_document",\n  "input_schema": { "properties": {\n     "document_id": { "type": "string", "pattern": "^DOC-[0-9]{6}$" } },\n     "required": ["document_id"] } }\n// implementation also rejects IDs not in the approved catalog')],
    "tip": "Enforce restrictions in the tool's schema and implementation, not just with prompt rules.",
}
T["extract_both_totals_conflict"] = {
    "ctx": [b("Silent single value", "json", '{ "total_vulnerabilities": 12 }   // summary says 12, list has 15')],
    "ans": [b("Capture both + flag", "json", '{ "stated_total": 12,\n  "calculated_total": 15,\n  "conflict_detected": true }')],
    "tip": "When sources disagree, output both values and a conflict flag instead of silently choosing.",
}
T["conflict_sources_both"] = {
    "ctx": [b("Two credible docs disagree", "text", "design-A.md: default timeout = 30s\ndesign-B.md: default timeout = 45s")],
    "ans": [b("Report both with attribution", "json", '{ "finding": "default_timeout",\n  "values": [\n    { "value": "30s", "source": "design-A.md", "section": "3.2" },\n    { "value": "45s", "source": "design-B.md", "section": "4.1" }\n  ],\n  "conflict": true }')],
    "tip": "Return both values with sources, annotated as a conflict, and let the main session reconcile.",
}
T["annotate_coverage_gaps"] = {
    "ctx": [b("2 of 5 docs failed to parse", "text", "summary record built from 3 docs; consumers can't tell what's missing")],
    "ans": [b("Annotated output", "json", '{ "findings": [{ "claim": "...", "source": "doc1.pdf", "support": "well_supported" }],\n  "coverage_gaps": [{ "topic": "pricing", "reason": "doc4, doc5 failed to parse" }],\n  "status": "partial" }')],
    "tip": "Distinguish well-supported findings from gaps caused by failed sources.",
}
T["structured_claim_source"] = {
    "ctx": [b("Free-form prose, URLs inline", "text", "Battery costs fell sharply (see bnef.com) while hydrogen remained expensive...")],
    "ans": [b("Structured claim-source records", "json", '[ { "claim": "Battery pack price fell to $115/kWh",\n    "source_url": "https://about.bnef.com/...",\n    "document": "BNEF Battery Price Survey",\n    "published": "2025-12-09",\n    "section": "Key findings" } ]')],
    "tip": "Claim + source paired in structured records survives aggregation and summarisation.",
}
T["claim_quote_location"] = {
    "ctx": [b("Citation = title only", "text", "[Annual Filing 2025]   # reviewer must read 200 pages")],
    "ans": [b("Quote + location", "json", '{ "claim": "Revenue grew 12%",\n  "document": "Annual Filing 2025",\n  "excerpt": "Total revenue increased 12% year over year",\n  "page": 47, "section": "MD&A" }')],
    "tip": "Return a short quoted excerpt plus page/section so each claim is verifiable in seconds.",
}
T["structured_findings_subagent_output"] = {
    "ctx": [b("Verbose handoff floods context", "text", "full file contents + step-by-step reasoning from every subagent")],
    "ans": [b("Structured, compact findings", "json", '{ "key_facts": ["Retry helper swallows 5xx"],\n  "file_paths": ["src/retry.ts:41"],\n  "relevance": "high",\n  "confidence_note": "verified by reading retry.ts" }\n// no raw contents, no reasoning narrative')],
    "tip": "Return key facts, paths and relevance - not raw content or reasoning transcripts.",
}
T["structured_handoff_schema"] = {
    "ctx": [b("Verbose first-pass output", "text", "full source passages + long reasoning narrative per field")],
    "ans": [b("Compact schema", "json", '{ "fields": [{ "name": "vendor", "value": "Acme",\n    "evidence_quote": "ACME PTY LTD", "page": 2, "confidence": 0.92 }] }')],
    "tip": "Values + short evidence quotes + page refs + a confidence score - drop the reasoning narrative.",
}
T["escalation_handoff"] = {
    "ctx": [b("Escalation with only a label", "json", '{ "issue": "billing dispute" }   # human re-investigates everything')],
    "ans": [b("Self-contained structured summary", "json", '{ "customer_id": "C-1042",\n  "orders": ["ORD-4521"],\n  "root_cause": "Duplicate charge from retry at 02:14",\n  "amount": 62.40,\n  "failing_error": "refund_window_exceeded",\n  "recommended_action": "Approve manual refund" }')],
    "tip": "The human can't see the transcript: send IDs, root cause, amounts and a recommended action.",
}
T["escalate_explicit_request"] = {
    "ctx": [b("Customer: 'This is ridiculous... charged me twice'", "text", "routine duplicate charge the agent can fix")],
    "ans": [b("Behaviour", "text", "1. Acknowledge frustration\n2. Resolve it (refund the duplicate charge)\n3. Escalate ONLY if the customer explicitly asks for a human, or policy/capability gaps")],
    "tip": "Frustration alone isn't an escalation trigger. An explicit request for a human is.",
}
T["escalate_policy_gap"] = {
    "ctx": [b("Request: login-protected 3rd-party site", "text", "policy covers public web + licensed repository; silent on this")],
    "ans": [b("Escalate, flag the gap", "json", '{ "action": "escalate_to_human",\n  "reason": "Source-usage policy does not cover login-protected websites",\n  "request": "..." }')],
    "tip": "A policy gap is an escalation trigger. Don't stretch a similar rule or decline unilaterally.",
}
T["escalation_tool_description"] = {
    "ctx": [b("Triggers on sentiment", "text", 'description: "Use when the customer seems upset or dissatisfied."')],
    "ans": [b("Explicit criteria", "text", 'description: "Escalate when the customer explicitly asks for a human,\n  or policy does not cover the request, or you cannot make progress.\n  Frustration alone is NOT a reason - resolve routine issues first."')],
    "tip": "Rewrite the description with real criteria; sentiment alone shouldn't trigger escalation.",
}

# ---------------------------------------------------------------- prompting / few-shot / confidence
T["few_shot_finding_format"] = {
    "ctx": [b("Prose format spec -> inconsistent output", "text", "'Each finding needs location, issue, severity, fix'  -> sometimes vague notes")],
    "ans": [b("2-4 examples of the exact layout", "text", "<example>\nsrc/auth.ts:41  | severity: high\nIssue: token compared with == (timing leak)\nFix:   use crypto.timingSafeEqual(a, b)\n</example>\n<example>\nsrc/db.ts:88    | severity: medium\nIssue: query built via string concat\nFix:   use parameterized query db.query(sql, [id])\n</example>")],
    "tip": "Few-shot examples of the exact output shape beat longer prose instructions.",
}
T["few_shot_branch_test"] = {
    "ctx": [b("Inconsistent verdict", "text", "existing test covers only the `if` branch -> sometimes 'add else test', sometimes 'already covered'")],
    "ans": [b("Examples with the decision + why", "text", "<example>\nfn: parse(x) { if (x) A else B }   tests: x truthy only\nverdict: ADD test for the falsy branch\nwhy: branch B has zero coverage\n</example>")],
    "tip": "2-3 worked examples showing the decision and reasoning fix ambiguous cases better than a rule.",
}
T["few_shot_cross_file"] = {
    "ctx": [b("Inconsistent cross-file behaviour", "text", "flags without reading helper / reads and still flags / skips")],
    "ans": [b("2-4 ambiguous cases with action + why", "text", "<example>\nchanged: price = calc(x); helper calc() in utils.ts not shown\naction: READ utils.ts, then decide\nwhy: the bug claim depends on calc's null handling\n</example>")],
    "tip": "A few ambiguous examples with the chosen action and why it beat the alternatives generalize well.",
}
T["few_shot_bibliography_source"] = {
    "ctx": [b("source always null for bibliography-style docs", "text", "...as shown in [3].   References: [3] Smith 2021, J. Data")],
    "ans": [b("Examples for BOTH styles", "text", "<example style=\"inline\">...(Smith, 2021)...  -> source: \"Smith, 2021\"</example>\n<example style=\"bibliography\">...as shown in [3]. [3] Smith 2021, J. Data\n   -> source: \"Smith 2021, J. Data\"</example>")],
    "tip": "Demonstrate extraction from each layout; emphasis or forcing non-null doesn't teach the pattern.",
}
T["few_shot_two_formats"] = {
    "ctx": [b("Two document structures", "text", "(a) narrative prose criteria\n(b) requirements tables")],
    "ans": [b("One example per structure, with brief reasoning", "text", "<example doc=\"prose\">'Users must be able to...' -> criteria: [...]  (reasoning: modal verb = criterion)</example>\n<example doc=\"table\">| ID | Requirement | -> criteria: [...]  (reasoning: each row = criterion)</example>")],
    "tip": "Cover each document structure with a short worked example.",
}
T["few_shot_layouts"] = {
    "ctx": [b("vendor_name null on 30% of invoices", "text", "vendor is in a FOOTER TABLE, not the header")],
    "ans": [b("Examples of both layouts", "text", "<example layout=\"header\">ACME LTD / Invoice #1 -> vendor_name: \"ACME LTD\"</example>\n<example layout=\"footer_table\">... | Vendor | ACME LTD | -> vendor_name: \"ACME LTD\"</example>")],
    "tip": "Few-shot examples of every layout teach where to look; telling Claude 'never null' doesn't.",
}
T["few_shot_informal_quantities"] = {
    "ctx": [b("Inconsistent normalization", "text", "'about two handfuls', 'roughly a dozen' -> varying values")],
    "ans": [b("Targeted examples with reasoning", "text", "'roughly a dozen' -> 12   (dozen = 12, 'roughly' ignored)\n'about two handfuls' -> 2 handfuls, quantity_unit: 'handful'\n'a couple' -> 2")],
    "tip": "Show how informal phrases map to normalized values, with the reasoning.",
}
T["few_shot_rationale"] = {
    "ctx": [b("Examples labelled only 'report' / 'skip'", "text", "catch(Exception e) {}   -> skip\ncatch(Exception e) { log(e); throw e; } -> report")],
    "ans": [b("Add the why", "text", "catch (Exception e) {}  -> skip\n  why: best-effort cleanup, comment explains intent\ncatch (Exception e) { return null; } -> report\n  why: silently swallows real failure, hides data loss")],
    "tip": "Rationale lets the model generalize to new variants instead of pattern-matching surface features.",
}
T["few_shot_pair_idiom_vs_defect"] = {
    "ctx": [b("Only the accepted idiom shown -> reviewer ignores all empty catches", "java", "try { cleanup(); } catch (IOException e) { /* best-effort */ }  // OK")],
    "ans": [b("Contrast pair", "java", "// SKIP - intentional best-effort cleanup\ntry { cleanup(); } catch (IOException e) { /* best-effort */ }\n\n// REPORT - swallows a real error\ntry { chargeCard(); } catch (IOException e) { }")],
    "tip": "Pair each acceptable idiom with a similar-looking real defect and say why only one is reportable.",
}
T["few_shot_discrepancy_flags"] = {
    "ctx": [b("Valid but inconsistent flags", "json", '{ "location": "somewhere in doc", "suggested_resolution": "verify this" }')],
    "ans": [b("2-4 complete example flags", "json", '{ "location": "p.4, Table 2, row 3",\n  "values": ["$1,200", "$1,020"],\n  "suggested_resolution": "Use $1,200: matches invoice total on p.1" }')],
    "tip": "Examples show exact expected content per field; stronger field descriptions don't.",
}
T["few_shot_null_tests"] = {
    "ctx": [b("Vague: 'handle null values gracefully'", "text", "tests inconsistently expect null to be passed through, defaulted, or rejected")],
    "ans": [b("2-3 concrete cases", "javascript", "test('null name defaults to empty', () => {\n  expect(migrate({ name: null })).toEqual({ name: '' });\n});\ntest('null age is rejected', () => {\n  expect(() => migrate({ age: null })).toThrow('age required');\n});")],
    "tip": "Concrete input -> expected output examples define 'graceful' unambiguously.",
}
T["severity_criteria_examples"] = {
    "ctx": [b("Same label for different problems", "text", "arithmetic mismatch -> 'warning'\nharmless currency format -> 'warning'")],
    "ans": [b("Criteria + one example per level", "text", "critical: totals don't reconcile  e.g. items sum 145 vs total 150\nwarning:  suspicious but recoverable e.g. missing PO number\ninfo:     cosmetic only  e.g. '$1,200' vs '1200 USD'")],
    "tip": "Define each severity with criteria and a concrete example. Enums alone don't make labels consistent.",
}
T["explicit_report_skip_lists"] = {
    "ctx": [b("Confidence threshold wording", "text", "'Only report findings you are 90% sure about'   # still nitpicks naming/import order")],
    "ans": [b("Explicit lists", "text", "REPORT: logic bugs, security issues, data-loss risks\nSKIP:   naming, import order, patterns the team accepts (local helpers)")],
    "tip": "Explicit report/skip categories beat a vague confidence threshold.",
}
T["explicit_flag_criteria"] = {
    "ctx": [b("Vague condition", "text", "'Flag documents with low data quality'")],
    "ans": [b("Concrete conditions", "text", "Flag when ANY is true:\n- line-item sum != stated total\n- required identifier missing (vendor_id, invoice_no)\n- page text unreadable (OCR confidence < 0.6)")],
    "tip": "Concrete, checkable conditions make routing consistent.",
}
T["handoff_criteria_few_shot"] = {
    "ctx": [b("Hand-off on confidence < 6 or an angry tone", "text", "angry-but-easy -> engineer;  calm-but-hard -> Claude")],
    "ans": [b("Explicit criteria + examples", "text", "Hand off when the fix needs a decision not covered by repo conventions.\n<example>Add a retry to the HTTP client (no convention) -> HAND OFF</example>\n<example>Fix typo in log message -> FIX</example>")],
    "tip": "Replace unreliable signals (self-rated confidence, sentiment) with explicit criteria and examples.",
}
T["prompt_normalization_rules"] = {
    "ctx": [b("Schema-valid, inconsistent values", "json", '{ "date": "3/4/24" }, { "date": "March 4th" }, { "amount": "$1,200" }')],
    "ans": [b("Explicit normalization rules in the prompt", "text", "- dates: ISO 8601 (YYYY-MM-DD)\n- amounts: JSON number + separate currency code, e.g. 1200 + \"USD\"\n- percentages: decimal fraction (5% -> 0.05)")],
    "tip": "Schemas validate type, not format convention. Put normalization rules in the prompt (and verify in code).",
}
T["normalization_in_prompt_and_code"] = {
    "ctx": [b("Proposal: schema min/max only", "json", '"percent": { "type":"number", "minimum": 0, "maximum": 1 }   // "5%" or 0.05 both slip through')],
    "ans": [b("Rules in prompt + validation in code", "python", "# prompt: 'percent as fraction (5% -> 0.05); money as number + currency code'\nif not 0 <= d['percent'] <= 1:\n    retry('percent must be a fraction between 0 and 1')")],
    "tip": "Normalization rules go in prompt/field descriptions, and conformant output still needs code validation.",
}
T["summary_headings_lost_middle"] = {
    "ctx": [b("Raw concatenation of 4 scanners", "text", "[scanner 1 raw]\n[scanner 2 raw]   <- middle findings dropped\n[scanner 3 raw]\n[scanner 4 raw]")],
    "ans": [b("Key-findings summary first + headed sections", "markdown", "## Key findings (top 5 across all scanners)\n1. SQLi in /search (scanner 2)\n...\n\n## Scanner 1 - dependencies\n...\n## Scanner 2 - web\n...")],
    "tip": "Models under-use the middle of long inputs. Lead with a summary and label sections explicitly.",
}

# ---------------------------------------------------------------- confidence / accuracy
T["accuracy_by_segment"] = {
    "ctx": [b("Aggregate hides weak spots", "text", "overall accuracy 97%")],
    "ans": [b("Break down before automating", "text", "segment                 accuracy\ninvoice / total           99.5%\ninvoice / vendor_tax_id   88.0%  <- keep human review\nreceipt / date            97.8%\nhandwritten / any         71.0%  <- keep human review")],
    "tip": "Measure accuracy by document type AND field; automate only segments that are stably accurate.",
}
T["per_field_confidence_routing"] = {
    "ctx": [b("Random 1/5 review", "text", "most field errors reach downstream unnoticed")],
    "ans": [b("Per-field confidence -> route lows to review", "json", '{ "vendor": { "value": "Acme", "confidence": 0.96 },\n  "tax_id": { "value": "AU123", "confidence": 0.41 } }   // -> human review\n// calibrate thresholds on a LABELED sample first')],
    "tip": "Route by per-field confidence (calibrated on labeled data) so reviewers see the likely errors.",
}
T["confidence_calibrated_routing"] = {
    "ctx": [b("Everything blocks the PR", "text", "uncertain findings waste developer time")],
    "ans": [b("Confidence + calibrated threshold", "python", "if finding.confidence >= THRESH:    # THRESH tuned on labeled findings\n    post_blocking_comment(finding)\nelse:\n    send_to_triage_queue(finding)")],
    "tip": "Attach a confidence level and pick the cutoff by measuring against labeled findings.",
}
T["confidence_calibration_defer_filter"] = {
    "ctx": [b("Withhold low-confidence findings in the prompt", "text", "'Do not output findings below 0.7'   # lost forever")],
    "ans": [b("Report everything; filter later", "python", "findings = review(pr)                        # all, with confidence\nroutine = [f for f in findings if f.conf >= T]\nverify  = [f for f in findings if f.conf <  T]   # second look")],
    "tip": "Validate confidence on labeled data, report all findings, and filter in a later pass.",
}
T["confidence_poorly_calibrated"] = {
    "ctx": [b("Auto-approve rating >= 8", "text", "several 9/10 changes still shipped subtle bugs")],
    "ans": [b("Why", "text", "Self-rated confidence is poorly calibrated: the model is often\nconfidently wrong on the hardest cases.\nUse independent verification + labeled-data calibration instead.")],
    "tip": "Self-rated scores aren't reliable on their own. Calibrate against labeled outcomes.",
}
T["independent_verification_confidence"] = {
    "ctx": [b("Self-reported confidence > 0.9 on wrong fields", "text", "wrong and right fields look the same")],
    "ans": [b("Separate verification pass", "python", "for f in fields:\n    ok = verifier(source=doc, field=f)      # fresh instance, sees source\n    f.confidence = 0.95 if ok.supported else 0.2")],
    "tip": "A fresh verifier checking each field against the source gives a usable signal; same-call confidence doesn't.",
}
T["verification_pass_quotes"] = {
    "ctx": [b("Fabricated value, confidence 0.93", "json", '{ "po_number": "PO-7731", "confidence": 0.93 }   // not in the document')],
    "ans": [b("Require a supporting quote", "python", "quote = find_quote(doc, field.value)\nif not quote:\n    flag_for_review(field)          # no supporting text in the source")],
    "tip": "Ground each extracted value in a verifiable source quote; flag values with none.",
}
T["accuracy_stratified_audit"] = {
    "ctx": [b("Automating high-confidence outputs", "text", "overall accuracy 96%")],
    "ans": [b("Ongoing audit", "python", "sample = stratified_sample(high_conf_results, by=['doc_type', 'field'], n=200)\nreport(accuracy(sample))   # catches new error patterns the aggregate hides")],
    "tip": "Audit stratified samples of the auto-accepted segment on a regular basis.",
}

# ---------------------------------------------------------------- retry / validation
T["validation_retry_missing_source"] = {
    "ctx": [b("Retries can't fix absent data", "text", "po_number / tax_id / acceptance criteria exist only in ANOTHER system or document\nretry 1..5: still invalid")],
    "ans": [b("Supply the missing source", "text", "<invoice>...</invoice>\n<purchase_order>PO-7731 ...</purchase_order>   <- include related record\nExtract po_number from the purchase order.")],
    "tip": "Retries fix format errors, not missing information. Put the source of the value in the request.",
}
T["retry_with_error_context"] = {
    "ctx": [b("Generic retry", "text", "'Previous attempt was invalid, try again'")],
    "ans": [b("Original + rejected output + exact error", "text", "<diff>...</diff>\n<previous_output>{... \"line\": 412 ...}</previous_output>\n<validation_error>finding[2].line=412 is outside the diff (lines 10-58)</validation_error>\nRegenerate with all lines inside the diff.")],
    "tip": "Give the model the document, the failed output, and the specific error so it can self-correct.",
}
T["validation_retry_limits"] = {
    "ctx": [b("Retry loop with validation error attached", "python", "for attempt in range(3):\n    out = extract(doc, last_error)\n    err = validate(out)\n    if not err: break\n    last_error = err")],
    "ans": [b("What retries can and can't do", "text", "OK:   fixes format/structure mistakes within 1-2 retries\nNO:   cannot invent a value that isn't in the submitted document\nNO:   raising the limit 2 -> 5 doesn't recover absent data")],
    "tip": "Retries fix structure; they can't create information that isn't in the input.",
}
T["batch_custom_id"] = {
    "ctx": [b("Results mapped by line position", "python", "for i, line in enumerate(results_file):\n    attach(requests[i], line)    # order is NOT guaranteed")],
    "ans": [b("Map by custom_id", "python", "# submit\n{'custom_id': f'file-{path}', 'params': {...}}\n# results\nfor line in results_file:\n    r = json.loads(line)\n    attach(by_id[r['custom_id']], r)")],
    "tip": "Batch results can come back in any order. `custom_id` is the join key.",
}
T["batch_failed_custom_id"] = {
    "ctx": [b("100 of 5,000 errored (context too long)", "json", '{ "custom_id": "doc-0412", "result": { "type": "errored",\n  "error": { "type": "invalid_request_error" } } }')],
    "ans": [b("Collect failures, chunk, resubmit only those", "python", "failed = [r['custom_id'] for r in results if r['result']['type'] == 'errored']\nreqs = [chunk(doc[id]) for id in failed]\nsubmit_batch(reqs)    # not the whole 5,000 again")],
    "tip": "Find failures by custom_id, split oversize documents, resubmit just those.",
}
T["batches_vs_realtime"] = {
    "ctx": [b("Two workloads", "text", "A) operators wait on-screen for extraction\nB) overnight backlog of archived docs")],
    "ans": [b("Route by latency need", "python", "# A: user waiting -> synchronous Messages API\nclient.messages.create(...)\n\n# B: nobody waiting -> Message Batches (50% cheaper, up to 24h, no SLA)\nclient.messages.batches.create(requests=backlog)")],
    "tip": "Batches = cost savings for non-blocking work, with no latency guarantee. Keep blocking flows synchronous.",
}
T["batch_24h_window"] = {
    "ctx": [b("Compliance deadline Friday 9:00", "text", "'Batches usually finish within an hour'   # not guaranteed")],
    "ans": [b("Plan for the max window", "python", "SUBMIT_BY = deadline - timedelta(hours=24)   # at least 24h before the due time")],
    "tip": "Batch completion can take up to 24 hours: schedule submissions with that worst case.",
}
T["batch_client_tool"] = {
    "ctx": [b("Pipeline needs client-executed lookups", "text", "tool_use -> app runs lookup_reference -> tool_result back to Claude")],
    "ans": [b("Split by need", "python", "# needs the app to run a tool mid-conversation -> synchronous\n# needs no client tool calls -> batch, join by custom_id")],
    "tip": "Batches are fire-and-forget; they can't pause for your app to run a tool and reply.",
}
T["per_file_then_cross_file_review"] = {
    "ctx": [b("16 files in one pass", "text", "deep on parsers, shallow on validators; null pattern flagged in file 3, accepted in file 11")],
    "ans": [b("Two stages", "python", "local = [review_file(f) for f in files]      # one focused pass per file\ncross = review_cross_file(summaries(local))   # data flows, consistency")],
    "tip": "Per-file passes for local issues + an integration pass for cross-file consistency.",
}
T["per_doc_then_integration"] = {
    "ctx": [b("12 documents in one prompt", "text", "some analysed deeply, some barely; contradictory judgments on similar claims")],
    "ans": [b("Per-document pass + integration pass", "python", "per_doc = [analyze(d) for d in docs]        # structured per-document findings\nfinal = integrate(per_doc)                      # reconcile + flag cross-document contradictions")],
    "tip": "Focused passes give consistent depth; a separate integration pass reconciles across documents.",
}
T["draft_review_refine"] = {
    "ctx": [b("One-shot generation", "text", "uncited claims + template violations, no visibility into where they arise")],
    "ans": [b("Chain with logged stages", "python", "draft  = call('draft report')\nissues = call('check draft against citation + format criteria', draft)\nfinal  = call('refine', draft, issues)\nlog(draft, issues, final)")],
    "tip": "Sequential draft -> review -> refine with logged outputs catches defects and shows where they occur.",
}
T["pilot_prompt_refine"] = {
    "ctx": [b("9% failures on tabular contracts", "text", "validation failures concentrated in one layout")],
    "ans": [b("Fix the prompt, resubmit only the failures", "python", "refine_prompt(using=sample(failed_docs))\nsubmit_batch([req(id) for id in failed_ids])   # by custom_id")],
    "tip": "Targeted prompt fix + resubmit only the failed custom_ids is the cheapest recovery.",
}
T["quality_stratified"] = T["accuracy_stratified_audit"]
