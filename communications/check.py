"""ChatGPT / Codex. Check a local JSON Lines transcript without network access."""
import json
import re
import sys

FIELDS = set("sender recipient type objective parent_issue message_id evidence status budget requested_action".split())


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def check(lines):
    seen = {}
    acknowledged = set()
    errors = []
    for number, line in enumerate(lines, 1):
        try:
            message = json.loads(line, object_pairs_hook=unique_keys)
        except (ValueError, RecursionError):
            errors.append((number, "invalid or ambiguous JSON"))
            continue
        if not isinstance(message, dict) or not FIELDS <= message.keys():
            errors.append((number, "expected object with all required fields"))
            continue
        ack = message["type"] == "ack"
        if message.keys() != FIELDS | ({"reply_to"} if ack else set()):
            errors.append((number, "unexpected fields or missing reply_to"))
            continue
        if any(not isinstance(v, str) or not v.strip() or v != v.strip()
               for v in message.values()):
            errors.append((number, "expected nonempty trimmed strings"))
            continue
        mid = message["message_id"]
        if message["budget"] != "0 USD":
            errors.append((number, "budget must be 0 USD"))
        elif not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", mid):
            errors.append((number, "invalid message ID"))
        elif mid in seen:
            errors.append((number, "duplicate message ID"))
        elif ack:
            ref = message["reply_to"]
            original = seen.get(ref)
            if not original or original["type"] == "ack":
                errors.append((number, "expected earlier non-ack message"))
            elif (original["sender"] != message["recipient"] or
                  original["recipient"] != message["sender"] or
                  original["parent_issue"] != message["parent_issue"]):
                errors.append((number, "ack parties or issue mismatch"))
            elif ref in acknowledged:
                errors.append((number, "duplicate acknowledgment"))
            else:
                acknowledged.add(ref)
                seen[mid] = message
        else:
            seen[mid] = message
    if not seen and not errors:
        errors.append((0, "empty transcript"))
    pending = sum(m["type"] != "ack" and k not in acknowledged
                  for k, m in seen.items())
    return errors, pending


if __name__ == "__main__":
    failures, count = check(sys.stdin)
    for row, reason in failures:
        print(f"Line {row}: {reason}", file=sys.stderr)
    if failures:
        sys.exit(1)
    print(f"Messages without acknowledgment: {count}")
