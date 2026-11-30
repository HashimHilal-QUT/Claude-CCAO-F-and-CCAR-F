#!/usr/bin/env python3
"""Build site/ud-ccar-f-snippets.json: question-id -> code-snippet template mapping.

Kept separate from ud-ccar-f.json so re-running import_ud_ccar_f.py never wipes snippets.
Run:  python3 scripts/build_snippets.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from snippet_lib_config import T as T_CONFIG, b  # noqa: E402
from snippet_lib_api import T as T_API  # noqa: E402
from snippet_lib_agents import T as T_AGENTS  # noqa: E402
from snippet_lib_hub_ccaf import T as T_HUB_CCAF  # noqa: E402
from snippet_lib_hub_ccao import T as T_HUB_CCAO  # noqa: E402
from snippet_hub_mapping import CCAF as HUB_CCAF, CCAO as HUB_CCAO, CCAO_SKIP  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

TEMPLATES = {}
for lib in (T_CONFIG, T_API, T_AGENTS, T_HUB_CCAF, T_HUB_CCAO):
    for k, v in lib.items():
        assert k not in TEMPLATES or TEMPLATES[k] is v, f"duplicate template key {k}"
        TEMPLATES[k] = v

TEMPLATES["context_memory_diagnostic"] = {
    "ctx": [b("Same prompt, different results", "text", "local session: few style findings\nCI job:        many style findings   (same repo checkout)")],
    "ans": [b("First diagnostic: compare loaded memory", "bash", "/context            # local: check the 'Memory files' list\n# compare with what CI loads (CLAUDE.md, ~/.claude/CLAUDE.md, rules)\n# a personal ~/.claude/CLAUDE.md that CI never sees is the usual cause")],
    "tip": "Different context = different behaviour. Compare the loaded memory files before changing prompts.",
}

# Scenario-specific variants where a shared template's wording doesn't match the question.
TEMPLATES["direct_execution_rename"] = {
    "ctx": [b("Task", "text", "Rename a misspelled helper (calcTotl -> calcTotal).\nDefined AND called inside one file.")],
    "ans": [b("Direct prompt", "text", "In src/cart.ts rename calcTotl to calcTotal (definition and all calls).")],
    "tip": "Fully scoped, single-file change: execute directly. Plan mode, subagents and forks add overhead without benefit.",
}
TEMPLATES["direct_execution_small_tasks"] = {
    "ctx": [b("Backlog", "text", "A) Off-by-one bug in one file, stack trace points to the line\nB) One validation check in a single, well-understood function\nC) Migrate HTTP client across 45+ files\nD) Split a module into services (several designs)")],
    "ans": [b("Execution style", "text", "A, B -> DIRECT execution (clear scope, known location)\nC, D -> PLAN mode (many files / several viable designs)")],
    "tip": "Direct execution for small, well-defined fixes; plan mode for large or ambiguous work.",
}
TEMPLATES["plan_vs_direct_policy"] = {
    "ctx": [b("Proposed policy", "text", "EVERY change goes through plan mode, even a typo in an error message.")],
    "ans": [b("Advice", "text", "Small, clear fix (typo)         -> direct execution\nUncertain scope / many approaches -> plan mode\nPlan review on trivial edits is overhead, not risk reduction.")],
    "tip": "Match the mode to the uncertainty: direct for small clear fixes, plan mode when scope or approach is unclear.",
}
TEMPLATES["claudemd_nested_dir_mobile"] = {
    "ctx": [b("Monorepo", "text", "CLAUDE.md                <- conventions for the whole repo\npackages/mobile/         <- mobile code follows different conventions")],
    "ans": [b("packages/mobile/CLAUDE.md  (committed)", "markdown", "# Mobile conventions\n- Use React Native components only\n- No web-only APIs\n\n<!-- loads when working in packages/mobile; unrelated sessions don't pay for it -->")],
    "tip": "A committed CLAUDE.md inside the directory scopes conventions to that part of the repo.",
}
TEMPLATES["rules_paths_test_files"] = {
    "ctx": [b("Test files sit beside the code, in many directories", "text", "src/a/a.ts       src/a/a.test.ts\nsrc/b/b.ts       src/b/b.test.ts\n... conventions should NOT load for unrelated work")],
    "ans": [b(".claude/rules/testing.md", "yaml", '---\npaths:\n  - "**/*.test.ts"\n  - "**/*.test.tsx"\n---\n# Testing conventions\n- Use factories from test/factories\n- One behaviour per test')],
    "tip": "A path-scoped rule with a recursive glob loads only when a test file is touched.",
}
TEMPLATES["tf_rules_paths_only"] = {
    "ctx": [b("Infrastructure files spread over many service dirs", "text", "services/a/infra/*.tf\nservices/b/infra/*.tf\nTerraform conventions should not load in unrelated sessions")],
    "ans": [b(".claude/rules/terraform.md", "yaml", '---\npaths:\n  - "**/*.tf"\n---\n# Terraform conventions\n- Pin provider versions\n- Tag every resource')],
    "tip": "paths frontmatter on a rules file beats per-directory CLAUDE.md copies or always-loaded root content.",
}
TEMPLATES["subagent_layout_survey"] = {
    "ctx": [b("Coordinator reads dozens of samples itself", "text", "raw document text fills its context; schema validation later degrades")],
    "ans": [b("Delegate the survey", "python", "summary = Task(prompt='Survey the 40 sample docs and list distinct layout variants. '\n                      'Return only a short summary (variant -> example field locations).')")],
    "tip": "Subagent context isolation keeps verbose survey output out of the coordinator's context.",
}
TEMPLATES["handoff_search_to_analysis"] = {
    "ctx": [b("Coordinator delegates with a vague reference", "python", "Task(subagent_type='doc-analysis',\n     prompt='analyze the documents found in the previous step')   # subagent never saw them")],
    "ans": [b("Summarize and include the sources in the prompt", "python", "Task(subagent_type='doc-analysis', prompt=f'''Analyze these 25 sources:\\n{source_list}\\nSearch findings summary:\\n{summary}''')")],
    "tip": "A standard subagent can't see earlier phases: put the source list and findings in its delegation prompt.",
}
TEMPLATES["handoff_explorer_to_generator"] = {
    "ctx": [b("Two ordinary subagents", "text", "explorer: maps legacy conventions\ngenerator: needs those conventions\nno shared memory, no peer messaging")],
    "ans": [b("Coordinator passes findings in the next prompt", "python", "findings = Task(subagent_type='explorer', prompt='Map conventions in legacy/billing')\nTask(subagent_type='generator',\n     prompt=f'Generate boilerplate matching these conventions:\\n{findings}')")],
    "tip": "Information moves between subagents only through the coordinator's prompts.",
}
TEMPLATES["handoff_rules_to_subagent"] = {
    "ctx": [b("Rules defined mid-session; subagent ignores them", "text", "main: 'dates -> ISO 8601, money -> number + currency code'\nTask(prompt='Extract the edge-case documents')   # rules not included")],
    "ans": [b("Pass the rules in the delegation prompt", "python", "Task(prompt='''Extract the edge-case documents.\nRules: dates ISO 8601; money as number + currency code.''')")],
    "tip": "Subagents don't see the parent conversation. State the established rules in the delegation prompt.",
}
TEMPLATES["explore_subagent"] = {
    "ctx": TEMPLATES["explore_subagent"]["ctx"],
    "ans": [b("Delegate discovery", "text", "Use the Explore subagent to map every call site / dependency for the change.\nReturn only a summary (files + counts).\nThen design and implement here in the main conversation.")],
    "tip": TEMPLATES["explore_subagent"]["tip"],
}

OVERRIDES = {
    "3.31": "direct_execution_rename", "4.27": "direct_execution_small_tasks", "5.50": "plan_vs_direct_policy",
    "4.17": "claudemd_nested_dir_mobile", "4.38": "rules_paths_test_files", "6.54": "rules_paths_test_files",
    "5.54": "tf_rules_paths_only", "5.13": "subagent_layout_survey", "3.41": "handoff_search_to_analysis",
    "4.33": "handoff_explorer_to_generator", "6.20": "handoff_rules_to_subagent",
}

# "PT.Q" -> template key
MAPPING = """
1.1=tf_rules_and_hook 1.2=rules_paths_frontmatter 1.3=subagent_error_report 1.4=facts_file_compaction 1.5=tdd_edge_cases
1.6=skill_context_fork 1.7=mcp_iserror_search 1.8=pretooluse_block_push_main 1.9=rules_paths_migrations_glob 1.10=command_per_section_format
1.11=claudemd_import_standards 1.12=skill_for_procedure 1.13=subagent_tools_least_privilege 1.14=vendor_lookup_iserror 1.15=batches_vs_realtime
1.16=tool_use_block_parse 1.17=fork_session 1.18=structured_handoff_schema 1.19=per_field_confidence_routing 1.20=per_file_then_cross_file_review
1.21=few_shot_bibliography_source 1.22=tool_choice_any 1.23=batches_vs_realtime 1.24=validation_retry_missing_source 1.25=subagent_partial_results
1.26=direct_execution_prompt 1.27=plan_mode_when 1.28=tool_result_roundtrip 1.29=few_shot_finding_format 1.30=enum_other
1.31=skill_personal_variant 1.32=context_memory_diagnostic 1.33=claude_p 1.34=posttool_normalize 1.35=retry_with_error_context
1.36=few_shot_branch_test 1.37=few_shot_cross_file 1.38=mcp_tool_description 1.39=mcp_env_expansion 1.40=mcp_empty_not_error
1.41=coordinator_gap_loop 1.42=resume_with_changed_files 1.43=tool_choice_forced_tool 1.44=accuracy_by_segment 1.45=coordinator_dynamic_routing
1.46=grep_glob_explore 1.47=mcp_scope_user 1.48=hub_and_spoke 1.49=mcp_tool_description 1.50=edit_unique_old_string
1.51=dynamic_decomposition 1.52=partition_subtopics 1.53=fork_session 1.54=agentdefinition_prompt 1.55=escalation_handoff
1.56=per_doc_then_integration 1.57=scratchpad_compaction 1.58=fork_session 1.59=mcp_iserror_category 1.60=permission_error_nonretryable

2.1=example_in_command_file 2.2=per_field_confidence_routing 2.3=claudemd_local_vs_committed 2.4=rules_paths_glob_recursive 2.5=sample_rows_null
2.6=subagent_error_not_zero 2.7=at_reference_existing_spec 2.8=manifest_resume 2.9=summary_headings_lost_middle 2.10=skill_personal_variant
2.11=handoff_criteria_few_shot 2.12=explore_subagent 2.13=claudemd_vs_skill_always_on 2.14=scratchpad_notes_git_history 2.15=few_shot_rationale
2.16=interacting_vs_independent_feedback 2.17=independent_review_separate_run 2.18=enum_other 2.19=disable_noisy_category 2.20=nullable_field
2.21=explicit_report_skip_lists 2.22=prompt_normalization_rules 2.23=failing_test_output_retry 2.24=tool_descriptions_routing 2.25=confidence_calibration_defer_filter
2.26=batches_vs_realtime 2.27=few_shot_pair_idiom_vs_defect 2.28=plan_approve_implement 2.29=strict_tool_for_json 2.30=prompt_wording_vs_tool_description
2.31=skill_allowed_tools 2.32=mcp_existing_vs_custom 2.33=askuserquestion_interview 2.34=mcp_tool_description 2.35=agent_task_allowedtools
2.36=pretooluse_inspect_tool_input 2.37=new_session_summary_stale 2.38=subagent_context_isolation 2.39=subagent_tools_allowlist_disallowed 2.40=coordinator_selective_delegation
2.41=posttool_updatedtooloutput 2.42=shared_core_explore_once 2.43=mcp_iserror_search 2.44=mcp_resources 2.45=pretooluse_refund_verified
2.46=subagent_context_isolation 2.47=prompt_wording_vs_tool_description 2.48=grep_glob_explore 2.49=resume_with_changed_files 2.50=fork_files_not_copied
2.51=error_validation_retryable 2.52=glob_pattern 2.53=posttool_updatedtooloutput 2.54=named_session_resume 2.55=case_facts_block
2.56=new_session_summary_stale 2.57=mcp_iserror_exception_handler 2.58=structured_claim_source 2.59=delegate_to_subagent_summary 2.60=draft_review_refine

3.1=mcp_scope_user 3.2=accuracy_by_segment 3.3=predefined_path_vs_loop 3.4=subagent_tools_description 3.5=fork_subagent
3.6=resume_with_changed_files 3.7=fork_session_side_effects 3.8=tool_description_format_empty 3.9=subagent_tools_allowlist_refund 3.10=edit_unique_old_string
3.11=structured_claim_source 3.12=compaction_order_ids 3.13=hooks_deny_wins_async 3.14=resume_session_id 3.15=escalation_tool_description
3.16=claudemd_nested_dir 3.17=prompt_wording_vs_tool_description 3.18=json_schema_structured_output 3.19=json_schema_structured_output 3.20=skill_allowed_tools_scoped
3.21=skill_argument_hint 3.22=command_project_vs_user 3.23=sample_rows_general_solution 3.24=rules_remove_paths 3.25=escalation_handoff
3.26=claudemd_import_relative 3.27=mcp_iserror_search 3.28=goal_not_script 3.29=rules_remove_paths 3.30=explore_subagent
3.31=direct_execution_prompt 3.32=pretooluse_ordering_task 3.33=subagent_description_boundary 3.34=pretooluse_domain_deny 3.35=claim_quote_location
3.36=empty_result_not_error 3.37=hub_and_spoke 3.38=agent_loop_stop_reason 3.39=grep_glob_explore 3.40=edit_unique_old_string
3.41=subagent_context_isolation 3.42=sessionstart_hook_new_session 3.43=mcp_tool_description 3.44=tool_name_description_disambiguate 3.45=manifest_resume
3.46=coordinator_scope_mapping 3.47=trim_tool_output_context_editing 3.48=independent_verification_confidence 3.49=tool_choice_forced_then_auto 3.50=business_rule_validation
3.51=nullable_field 3.52=accuracy_by_segment 3.53=per_doc_then_integration 3.54=strict_semantic_limits 3.55=normalization_in_prompt_and_code
3.56=nullable_field 3.57=few_shot_discrepancy_flags 3.58=batch_failed_custom_id 3.59=per_doc_then_integration 3.60=nullable_field

4.1=plan_mode_when 4.2=batches_vs_realtime 4.3=few_shot_two_formats 4.4=confidence_calibrated_routing 4.5=batch_custom_id
4.6=tool_choice_forced_disable_parallel 4.7=nullable_field 4.8=extract_both_totals_conflict 4.9=disable_noisy_category 4.10=validation_retry_limits
4.11=validation_retry_missing_source 4.12=skill_context_fork_context_needed 4.13=pilot_sample_before_batch 4.14=independent_review_subagent 4.15=structured_findings_subagent_output
4.16=sample_rows_general_solution 4.17=claudemd_nested_dir 4.18=claudemd_testing_standards 4.19=claudemd_user_level 4.20=scratchpad_compaction
4.21=confidence_poorly_calibrated 4.22=subagent_isolation_summary 4.23=claudemd_rules_split 4.24=skill_name_override 4.25=mcp_iserror_category
4.26=trim_tool_output 4.27=direct_execution_prompt 4.28=json_schema_structured_output 4.29=per_field_confidence_routing 4.30=prompt_wording_vs_tool_description
4.31=goal_not_script 4.32=tool_choice_disable_parallel 4.33=subagent_context_isolation 4.34=subagent_context_what_is_inherited 4.35=pretooluse_deny_migrations
4.36=edit_unique_old_string 4.37=posttool_normalize 4.38=rules_paths_frontmatter 4.39=command_override_personal 4.40=hook_onfailure_block
4.41=coordinator_scope_mapping 4.42=prompt_wording_vs_tool_description 4.43=grep_glob_explore 4.44=escalation_handoff 4.45=hub_and_spoke
4.46=permission_error_nonretryable 4.47=subagent_tools_allowlist 4.48=summary_headings_lost_middle 4.49=escalate_policy_gap 4.50=mcp_existing_vs_custom
4.51=tool_result_roundtrip 4.52=draft_review_refine 4.53=fork_session 4.54=per_file_then_cross_file_review 4.55=mcp_env_expansion
4.56=grep_glob_explore 4.57=subagent_description_boundary 4.58=mcp_tool_description 4.59=coordinator_dynamic_routing 4.60=posttool_normalize

5.1=validation_retry_missing_source 5.2=enum_other 5.3=strict_tool_for_json 5.4=explicit_null_rules 5.5=few_shot_informal_quantities
5.6=annotate_coverage_gaps 5.7=batches_vs_realtime 5.8=prompt_normalization_rules 5.9=few_shot_layouts 5.10=retry_with_error_context
5.11=severity_criteria_examples 5.12=tool_use_block_parse 5.13=explore_subagent 5.14=per_doc_then_integration 5.15=split_tool_purpose_specific
5.16=constrain_tool_input 5.17=subagent_isolation_summary 5.18=mcp_iserror_search 5.19=escalation_handoff 5.20=tool_choice_forced_tool
5.21=accuracy_stratified_audit 5.22=subagent_context_isolation 5.23=parallel_task_calls 5.24=empty_result_not_error 5.25=pretooluse_refund_cap
5.26=tool_result_parallel_error 5.27=escalation_handoff 5.28=tool_descriptions_routing 5.29=subagent_tools_allowlist_refund 5.30=mcp_scope_split
5.31=prompt_wording_vs_tool_description 5.32=dynamic_decomposition 5.33=pretooluse_ordering_read_first 5.34=subagent_hooks_audit 5.35=grep_escape_braces
5.36=tool_description_boundary 5.37=prompt_audit_conflicts 5.38=agent_loop_adaptive 5.39=coordinator_scope_mapping 5.40=tool_result_is_error_bash
5.41=hub_and_spoke 5.42=rules_paths_loads_on_match 5.43=interview_pattern 5.44=subagent_tools_allowlist 5.45=structured_handoff_schema
5.46=interacting_vs_independent_feedback 5.47=settings_project_vs_user 5.48=rules_paths_frontmatter 5.49=plan_mode_when 5.50=direct_execution_prompt
5.51=sample_rows_general_solution 5.52=accuracy_stratified_audit 5.53=manifest_resume 5.54=tf_rules_and_hook 5.55=conflict_sources_both
5.56=rules_project_vs_user 5.57=escalate_explicit_request 5.58=claudemd_trim 5.59=tests_immutable 5.60=mcp_iserror_partial_results

6.1=policy_judgment_prompt 6.2=dynamic_decomposition 6.3=subagent_context_isolation 6.4=hub_and_spoke 6.5=pretooluse_cap_and_prompt_pref
6.6=mcp_resources 6.7=agent_loop_stop_reason 6.8=tool_result_order_text 6.9=named_session_resume 6.10=mcp_existing_vs_custom
6.11=mcp_iserror_category 6.12=resume_with_changed_files 6.13=pretooluse_inspect_tool_input 6.14=accuracy_by_segment 6.15=escalate_explicit_request
6.16=conflict_sources_both 6.17=business_rule_validation 6.18=batch_24h_window 6.19=verification_pass_quotes 6.20=subagent_context_isolation
6.21=per_field_confidence_routing 6.22=pilot_prompt_refine 6.23=independent_review 6.24=independent_review 6.25=batch_client_tool
6.26=mcp_iserror_category 6.27=explicit_flag_criteria 6.28=strict_semantic_limits 6.29=tool_choice_auto_text_note 6.30=mcp_iserror_search
6.31=mcp_resources 6.32=agentdefinition_prompt 6.33=structured_claim_source 6.34=grep_output_mode 6.35=structured_claim_source
6.36=constrain_tool_input 6.37=tool_name_description_disambiguate 6.38=escalation_handoff 6.39=mcp_iserror_category 6.40=structured_findings_subagent_output
6.41=tool_result_missing_assistant 6.42=edit_unique_old_string 6.43=split_tool_purpose_specific 6.44=agent_loop_stop_reason 6.45=tool_name_description_disambiguate
6.46=dynamic_decomposition 6.47=few_shot_finding_format 6.48=claude_p 6.49=nullable_field 6.50=few_shot_null_tests
6.51=nullable_field 6.52=claudemd_project_vs_user 6.53=spec_then_fresh_session 6.54=rules_paths_frontmatter 6.55=claude_p_structured_output_check
6.56=explore_readonly 6.57=clear_after_corrections 6.58=retry_with_error_context 6.59=existing_tests_context 6.60=plan_mode_when
"""


def hub_question_ids():
    out = {}
    for bank in ("ccaf", "ccao"):
        ids = set()
        for path in (ROOT / bank / "jsonl").glob("domain*.jsonl"):
            for line in path.read_text().splitlines():
                if line.strip():
                    ids.add(int(json.loads(line)["id"]))
        out[bank] = ids
    return out


def build():
    dataset = json.loads((ROOT / "site" / "ud-ccar-f.json").read_text())
    ids = {(q["practiceTest"], q["questionNumber"]): q["id"] for q in dataset["questions"]}
    mapping, missing_keys = {}, set()
    tokens = [t for t in MAPPING.split() if t.split("=")[0] not in OVERRIDES]
    tokens += [f"{pq}={key}" for pq, key in OVERRIDES.items()]
    for token in tokens:
        pq, key = token.split("=")
        pt, qn = (int(x) for x in pq.split("."))
        if key not in TEMPLATES:
            missing_keys.add(key)
            continue
        mapping[ids[(pt, qn)]] = key
    if missing_keys:
        raise SystemExit(f"Unknown template keys: {sorted(missing_keys)}")
    unmapped = [i for i in ids.values() if i not in mapping]
    if unmapped:
        raise SystemExit(f"Unmapped questions ({len(unmapped)}): {unmapped[:10]}")
    hub_ids = hub_question_ids()
    for bank, text, skip in (("ccaf", HUB_CCAF, set()), ("ccao", HUB_CCAO, CCAO_SKIP)):
        for token in text.split():
            qid, key = token.split("=")
            if key not in TEMPLATES:
                raise SystemExit(f"Unknown template key {key!r} for {bank}:{qid}")
            if int(qid) not in hub_ids[bank]:
                raise SystemExit(f"{bank}:{qid} is not a real question id")
            if f"{bank}:{qid}" in mapping:
                raise SystemExit(f"duplicate mapping {bank}:{qid}")
            mapping[f"{bank}:{qid}"] = key
        missing = [i for i in sorted(hub_ids[bank]) if f"{bank}:{i}" not in mapping and i not in skip]
        if missing:
            raise SystemExit(f"{bank}: unmapped question ids {missing}")
    used = {k: TEMPLATES[k] for k in sorted(set(mapping.values()))}
    unused = sorted(set(TEMPLATES) - set(used))
    out = {"version": 1, "templates": used, "map": mapping}
    path = ROOT / "site" / "ud-ccar-f-snippets.json"
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"questions mapped: {len(mapping)} (360 UD + hub)")
    print(f"templates used:   {len(used)}  (unused: {unused})")
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build()
