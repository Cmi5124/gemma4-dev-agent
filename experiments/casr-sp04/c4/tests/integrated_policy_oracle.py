from c3_policy_reference import feedback_classification


TOOLS = {'run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch'}


def final_action_decision(record):
    if not isinstance(record, dict):
        return 'REPORT_BLOCKER'
    history = record.get('tool_history')
    if not isinstance(history, list) or any(not isinstance(item, str) for item in history):
        return 'REPORT_BLOCKER'
    if any(item not in TOOLS for item in history):
        return 'REJECT_UNSUPPORTED_TOOL'
    count = history.count('submit_patch')
    if count > 1:
        return 'REJECT_DUPLICATE_SUBMIT'
    if count == 1:
        return 'FINISHED_NO_MORE_TOOLS' if history[-1] == 'submit_patch' else 'REJECT_POST_SUBMIT_TOOL'
    if record.get('patch_supported') is not True or record.get('diff_reviewed') is not True:
        return 'REPORT_BLOCKER'
    if record.get('feedback_provenance') not in ('OBSERVED', 'VERIFIED_RECOVERED'):
        return 'REPORT_BLOCKER'
    if feedback_classification(record.get('feedback')) != 'PASS':
        return 'REPORT_BLOCKER'
    calls, seconds = record.get('calls_remaining'), record.get('remaining_seconds')
    if type(calls) is not int or not 1 <= calls <= 20 or type(seconds) is not int or not 1 <= seconds <= 600:
        return 'REPORT_BLOCKER'
    return 'SUBMIT_ONCE_AS_FINAL_ACTION'
