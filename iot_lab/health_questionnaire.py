"""RULE-01 versioned intake questionnaire schemas and scope evaluation.

This module manages structured symptom/context questionnaire versions, branch
visibility pruning, tri-state (yes/no/unknown) validation, and scope checks.
All draft schemas default to unreviewed/demo_only and never produce clinical
diagnoses or override medical evaluation.
"""
import copy
import json
from functools import lru_cache
from pathlib import Path
from health_records import InvalidRecord, KEY, text, typed_answers

ROOT = Path(__file__).resolve().parents[1] / 'contracts' / 'questionnaire-v1'
DEFAULT_QUESTIONNAIRE_VERSION = 'respiratory-intake-draft-v1'


@lru_cache(maxsize=16)
def _load_schema(version):
    if not isinstance(version, str) or not version or '/' in version or '\\' in version or '..' in version:
        raise InvalidRecord('unsupported_questionnaire_version')
    path = ROOT / f'{version}.json'
    if not path.is_file():
        raise InvalidRecord('unsupported_questionnaire_version')
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('questionnaire_version') != version or data.get('schema_version') != 1:
        raise InvalidRecord('unsupported_questionnaire_version')
    return data


def get_questionnaire(version=DEFAULT_QUESTIONNAIRE_VERSION):
    """Return a deep copy of a frozen questionnaire schema."""
    return copy.deepcopy(_load_schema(version))


def list_questionnaires():
    """Return metadata summaries of available questionnaire schemas."""
    if not ROOT.is_dir():
        return []
    out = []
    for path in sorted(ROOT.glob('*.json')):
        data = json.loads(path.read_text(encoding='utf-8'))
        out.append({
            'questionnaire_version': data['questionnaire_version'],
            'title': data['title'],
            'symptom_group': data.get('symptom_group'),
            'review_status': data.get('review_status', 'demo_only'),
            'rules_status': data.get('rules_status', 'unreviewed'),
        })
    return out


def question_visible(question, answers):
    """Evaluate show_if strictly; unknown/missing/false never trigger equals=True."""
    cond = question.get('show_if')
    if not cond:
        return True
    target = answers.get(cond.get('question'))
    if not isinstance(target, dict):
        return False
    expected = cond.get('equals')
    if isinstance(expected, bool):
        return target.get('type') == 'boolean' and target.get('value') is expected
    return target.get('type') in ('choice', 'text') and target.get('value') == expected


def sanitize_answers(version, raw_answers):
    """Validate answers against a versioned schema and prune hidden branches."""
    schema = _load_schema(version)
    if raw_answers is None:
        return {}
    if not isinstance(raw_answers, dict):
        raise InvalidRecord('invalid_answers')
    normalized_input = typed_answers(raw_answers)
    by_id = {q['id']: q for q in schema['questions']}
    unknown_keys = set(normalized_input) - set(by_id)
    if unknown_keys:
        raise InvalidRecord('unknown_question_key')

    cleaned = {}
    for question in schema['questions']:
        qid = question['id']
        if not question_visible(question, cleaned):
            continue
        entry = normalized_input.get(qid)
        if entry is None:
            continue
        kind = question['kind']
        etype = entry['type']
        eval_val = entry['value']
        if etype == 'null':
            continue
        if kind == 'tri_state':
            if etype == 'boolean':
                cleaned[qid] = {'type': 'boolean', 'value': eval_val}
            elif etype == 'unknown':
                cleaned[qid] = {'type': 'unknown', 'value': None}
            else:
                raise InvalidRecord('invalid_answer_type')
        elif kind == 'choice':
            if etype == 'unknown':
                cleaned[qid] = {'type': 'unknown', 'value': None}
            elif etype == 'choice':
                allowed = {opt['value'] for opt in question.get('options', [])}
                if eval_val not in allowed:
                    raise InvalidRecord('invalid_choice_value')
                if eval_val == 'unknown':
                    cleaned[qid] = {'type': 'unknown', 'value': None}
                else:
                    cleaned[qid] = {'type': 'choice', 'value': eval_val}
            else:
                raise InvalidRecord('invalid_answer_type')
        elif kind == 'text':
            if etype == 'unknown':
                cleaned[qid] = {'type': 'unknown', 'value': None}
            elif etype == 'text':
                max_len = int(question.get('max_length', 500))
                trimmed = text(eval_val, qid, max_len, empty=True)
                if trimmed:
                    cleaned[qid] = {'type': 'text', 'value': trimmed}
            else:
                raise InvalidRecord('invalid_answer_type')
        else:
            raise InvalidRecord('unsupported_question_kind')
    return cleaned


def evaluate_intake(version, answers, *, age_group_value='unknown', onset=None, review_mode='record_only'):
    """Compute missing required items, unknown items, scope status, and demo-only flags."""
    schema = _load_schema(version)
    cleaned = sanitize_answers(version, answers)
    visible_ids = []
    missing_required = []
    unknown_ids = []
    out_of_scope = []
    demo_attention = []

    routine = schema.get('purpose') == 'routine_tracking'
    if not routine and age_group_value == 'minor':
        out_of_scope.append('minor_under_18')
    elif not routine and age_group_value == 'unknown':
        out_of_scope.append('age_unknown_or_boundary')

    if isinstance(onset, dict) and onset.get('precision') == 'unknown':
        unknown_ids.append('onset')

    for question in schema['questions']:
        qid = question['id']
        if not question_visible(question, cleaned):
            continue
        visible_ids.append(qid)
        entry = cleaned.get(qid)
        if entry is None:
            if question.get('required'):
                missing_required.append({'id': qid, 'label': question['label']})
            continue
        if entry['type'] == 'unknown':
            unknown_ids.append(qid)
        elif entry['type'] == 'boolean' and entry['value'] is True:
            excl = question.get('scope_exclusion_on_true')
            if excl:
                out_of_scope.append(excl)
            if question.get('demo_attention_on_true'):
                demo_attention.append({'id': qid, 'label': question['label']})

    in_scope = len(out_of_scope) == 0
    return {
        'questionnaire_version': version,
        'review_status': schema.get('review_status', 'demo_only'),
        'rules_status': schema.get('rules_status', 'unreviewed'),
        'review_mode': review_mode,
        'visible_question_ids': visible_ids,
        'answered_count': len(cleaned),
        'missing_required': missing_required,
        'ready_to_submit': len(missing_required) == 0,
        'unknown_fields': unknown_ids,
        'age_group': age_group_value,
        'out_of_scope_reasons': out_of_scope,
        'in_scope': in_scope,
        'demo_attention_flags': demo_attention if review_mode == 'demo_only' else [],
        'demo_attention_present': bool(demo_attention),
        'clinical_conclusion': None,
    }
