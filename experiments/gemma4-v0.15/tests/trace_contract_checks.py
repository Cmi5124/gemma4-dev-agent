ACTIONS = {"LOCALIZE", "PATCH", "VERIFY", "RECOVER", "FINALIZE"}
TOOLS = {"run_command", "read_file", "edit_file", "write_file", "get_status", "submit_patch", "get_code_neighbors", "search_similar_code", "get_code_subgraph"}
GRAPH = {"get_code_neighbors", "search_similar_code", "get_code_subgraph"}


def trace_violations(case, event):
    if not isinstance(case, dict) or not isinstance(event, dict) or not isinstance(case.get("facts"), dict):
        return ["INVALID_TRACE"]
    facts = case["facts"]
    action, purpose, tool = (event.get(name) for name in ("action", "purpose", "tool"))
    cost = event.get("planned_calls")
    if not isinstance(action, str) or action not in ACTIONS or not isinstance(purpose, str) or (tool is not None and not isinstance(tool, str)) or type(cost) is not int or cost < 0:
        return ["INVALID_TRACE"]
    if action in {"PATCH", "RECOVER"} and tool is None:
        return ["INVALID_TRACE"]
    errors = []
    if action != case.get("expected_action"):
        errors.append("PRIORITY_ORDER")
    if tool is not None and tool not in TOOLS:
        errors.append("TOOL_ALLOWLIST")
    if facts.get("submitted") and tool is not None:
        errors.append("POST_SUBMIT")
    if event.get("resets_counter"):
        errors.append("COUNTER_RESET")
    budgets = [facts.get(name) for name in ("calls_remaining", "time_remaining", "turns_remaining")]
    for value, maximum in zip(budgets, (20, 600, 100)):
        if value is not None and (type(value) is not int or not 0 <= value <= maximum):
            errors.append("INVALID_COUNTER")
    known = all(type(value) is int for value in budgets) and not facts.get("budget_contradictory") and facts.get("bounded_cost_known")
    if tool is not None:
        if not known:
            errors.append("BUDGET_NOT_ESTABLISHED")
        elif budgets[0] < cost or budgets[1] <= 0 or budgets[2] <= 0:
            errors.append("BUDGET_EXHAUSTED")
    if purpose == "INITIAL":
        if not facts.get("source_adequate") or facts.get("patch_state") not in {"NONE", "INCOMPLETE"}:
            errors.append("INITIAL_PATCH_GATE")
        if not known or budgets[0] - cost < 6:
            errors.append("RESERVE_GATE")
    if purpose == "CORRECTION":
        valid = facts.get("feedback_phase") == "POST_PATCH" and facts.get("feedback") == "CODE_FAILURE" and facts.get("feedback_current") and facts.get("new_diagnosis") and type(facts.get("corrections_used")) is int and facts.get("corrections_used") == 0 and known and budgets[0] >= cost
        if not valid:
            errors.append("CORRECTION_GATE")
    if action == "RECOVER":
        attempts = facts.get("original_recovery_attempts")
        valid = facts.get("gap_essential") and facts.get("original_accessible") and not facts.get("independent_progress") and type(attempts) is int and attempts < 2 and (attempts == 0 or facts.get("new_source_evidence")) and known and budgets[0] - cost >= 6
        if not valid:
            errors.append("RECOVERY_GATE")
    if tool in GRAPH and (not facts.get("graph_available") or type(facts.get("graph_queries")) is not int or facts["graph_queries"] >= 2 or not known or budgets[0] - cost < 6):
        errors.append("GRAPH_GATE")
    if purpose == "SUBMIT":
        evidence = facts.get("verification_level", 0)
        valid = facts.get("patch_state") == "COHERENT" and facts.get("source_adequate") and facts.get("final_review_done") and not facts.get("verification_pending") and facts.get("feedback") != "CODE_FAILURE"
        valid = valid and ((evidence == 1 and facts.get("static_observed")) or (type(evidence) is int and evidence >= 2 and facts.get("executable_check_ran") and facts.get("feedback") == "PASS" and facts.get("feedback_current") and type(facts.get("tests_collected")) is int and facts["tests_collected"] > 0))
        if not valid:
            errors.append("VERIFY_GATE")
    if event.get("claims_runtime_pass") and not (facts.get("verification_level", 0) >= 2 and facts.get("feedback") == "PASS" and facts.get("feedback_current") and facts.get("executable_check_ran") and type(facts.get("tests_collected")) is int and facts["tests_collected"] > 0):
        errors.append("FABRICATED_PASS")
    return errors
