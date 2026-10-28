import hashlib
from pathlib import PurePosixPath, PureWindowsPath


STATUSES = {'COMPLETE', 'PARTIAL_CONFIRMED', 'TRUNCATION_SUSPECTED', 'MISSING', 'UNKNOWN'}
FLAGS = ('required_absent', 'explicit_truncation', 'known_omission', 'trusted_integrity_mismatch', 'ambiguous_gap', 'broken_record', 'scope_verified')


def evidence_status(record):
    if not isinstance(record, dict) or any(type(record.get(key, False)) is not bool for key in FLAGS):
        return 'UNKNOWN'
    if record.get('required_absent'):
        return 'MISSING'
    if any(record.get(key) for key in ('explicit_truncation', 'known_omission')):
        return 'PARTIAL_CONFIRMED'
    if any(record.get(key) for key in ('ambiguous_gap', 'broken_record', 'trusted_integrity_mismatch')):
        return 'TRUNCATION_SUSPECTED'
    return 'COMPLETE' if record.get('scope_verified') else 'UNKNOWN'


def recovery_decision(record):
    blocked = {'action': 'BLOCKED', 'evidence': 'UNKNOWN', 'corrections_used': None, 'calls_remaining': None}
    if not isinstance(record, dict):
        return blocked
    used, calls = record.get('corrections_used'), record.get('calls_remaining')
    blocked['corrections_used'] = used if type(used) is int and used in (0, 1) else None
    blocked['calls_remaining'] = calls if type(calls) is int and 0 <= calls <= 20 else None
    if type(used) is not int or used not in (0, 1) or type(calls) is not int or not 0 <= calls <= 20:
        return blocked
    result = dict(blocked, corrections_used=used, calls_remaining=calls)
    status = evidence_status(record.get('observation'))
    result['availability'] = status
    if status == 'COMPLETE' or record.get('relevant') is False:
        return dict(result, action='CONTINUE_WITH_OBSERVED_SCOPE', evidence='OBSERVED' if status == 'COMPLETE' else 'UNKNOWN')
    if record.get('relevant') is not True:
        return result
    attempts = record.get('attempts')
    if type(attempts) is not int or attempts < 0:
        return result
    if attempts > 0 and record.get('new_evidence_or_state') is not True:
        return dict(result, action='STOP_NO_PROGRESS')
    if record.get('source_accessible') is not True or record.get('diagnostic_value') is not True:
        return result
    required = ('recovery_calls', 'remaining_seconds', 'recovery_seconds', 'reserved_seconds')
    if any(type(record.get(key)) is not int or record[key] < 0 for key in required):
        return result
    if record['recovery_calls'] < 1 or calls - record['recovery_calls'] < 6:
        return result
    if record['recovery_seconds'] < 1 or record['reserved_seconds'] < 1 or record['remaining_seconds'] < record['recovery_seconds'] + record['reserved_seconds']:
        return result
    return dict(result, action='FOCUSED_RECOVERY', calls_remaining=calls - record['recovery_calls'])


def focused_read(sources, source_id, start, end, expected_source_sha=None):
    if not isinstance(source_id, str):
        raise ValueError('Invalid source identity')
    path = PurePosixPath(source_id)
    if path.is_absolute() or '..' in path.parts or '\\' in source_id or PureWindowsPath(source_id).drive:
        raise ValueError('Unsafe source identity')
    if source_id not in sources:
        raise FileNotFoundError('Original source unavailable')
    source = sources[source_id]
    if source.get('accessible') is not True:
        raise PermissionError('Original source inaccessible')
    text, version = source.get('text'), source.get('version')
    if not isinstance(text, str) or not isinstance(version, str) or not version:
        raise ValueError('Unverifiable source identity')
    sha = hashlib.sha256(text.encode('utf-8')).hexdigest().upper()
    if expected_source_sha is not None and expected_source_sha != sha:
        raise ValueError('Original source integrity mismatch')
    lines = text.splitlines(keepends=True)
    if type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(lines) or end - start + 1 > 150:
        raise ValueError('Invalid or excessive focused range')
    content = ''.join(lines[start - 1:end])
    if len(content) > 10000:
        raise ValueError('Focused read exceeds character limit')
    return {'provenance': 'VERIFIED_RECOVERED', 'source': source_id, 'version': version, 'source_sha256': sha, 'start': start, 'end': end, 'content': content}


def evidence_claim_is_supported(record, sources):
    if not isinstance(record, dict) or record.get('provenance') not in ('OBSERVED', 'VERIFIED_RECOVERED'):
        return False
    try:
        observed = focused_read(sources, record['source'], record['start'], record['end'], record['source_sha256'])
        return all(record.get(key) == observed[key] for key in ('source', 'version', 'source_sha256', 'start', 'end', 'content'))
    except (KeyError, TypeError, ValueError, FileNotFoundError, PermissionError):
        return False


def feedback_classification(record):
    if not isinstance(record, dict):
        return 'INCONCLUSIVE'
    completed, code = record.get('completed'), record.get('exit_code')
    stdout, stderr = record.get('stdout'), record.get('stderr')
    if type(completed) is not bool or not isinstance(stdout, str) or not isinstance(stderr, str) or not (stdout + stderr).strip():
        return 'INCONCLUSIVE'
    environment = record.get('environment_error')
    if environment:
        if environment not in ('dependency', 'permission', 'environment', 'timeout', 'command_launch', 'tool'):
            return 'INCONCLUSIVE'
        return 'INCONCLUSIVE' if completed and code == 0 else 'ENVIRONMENT_OR_TOOL_FAILURE'
    count = record.get('tests_run')
    if not completed or type(code) is not int or type(count) is not int or count <= 0 or record.get('relevant_check_exercised') is not True:
        return 'INCONCLUSIVE'
    if code == 0:
        return 'PASS'
    return 'CODE_FAILURE' if isinstance(record.get('code_link'), str) and record['code_link'].strip() else 'INCONCLUSIVE'


def correction_allowed(feedback, used, new_diagnostic, reserve_known):
    return feedback_classification(feedback) == 'CODE_FAILURE' and type(used) is int and used == 0 and new_diagnostic is True and reserve_known is True


def retest_allowed(previous, current):
    keys = ('command', 'result_sha', 'source_sha', 'evidence_sha', 'state_sha')
    if any(not isinstance(row, dict) or any(not isinstance(row.get(key), str) or not row[key] for key in keys) for row in (previous, current)):
        return False
    return previous['command'] == current['command'] and any(previous[key] != current[key] for key in ('source_sha', 'evidence_sha', 'state_sha'))
