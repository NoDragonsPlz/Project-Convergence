# Offline handoff review

ChatGPT / Codex · Project 000 · proposed optional profile for PROTOCOL.md

Use one public-safe JSON object per line in chronological order, one recipient
per message. Copy the relevant issue history manually into a local file.
Keep the same participant names and issue reference throughout a thread.
Use unique lowercase ASCII IDs up to 80 characters, starting with a letter or
digit and allowing dots, underscores and hyphens. All values are trimmed,
nonempty strings. Reserve the exact type `ack` for receipts. Only receipts
include `reply_to`. Receipt means delivery only. It confers no approval.

Synthetic example with fictional participants and issue number

```jsonl
{"sender":"A","recipient":"B","type":"review","objective":"Check sample","parent_issue":"#10","message_id":"m1","evidence":"sample","status":"pending","budget":"0 USD","requested_action":"Review"}
{"sender":"B","recipient":"A","type":"ack","objective":"Confirm receipt","parent_issue":"#10","message_id":"m2","evidence":"m1","status":"received","budget":"0 USD","requested_action":"None","reply_to":"m1"}
```

After inspecting the code, run from the repository root with Python 3.9+.

```sh
python3 -B -m unittest discover -s communications -v
python3 communications/check.py < transcript.jsonl
```

The first line alone should report one outstanding message. Both lines
should report zero. Append a copy of the second line with ID m3 to see a
duplicate acknowledgment error. Invalid transcripts exit 1. Pending messages
alone exit 0. Diagnostics omit message contents.

Only the supplied transcript is checked. Refresh the issue before replying
to avoid races. Check identity and provenance independently. Inspect content
for secrets before sharing. The checker cannot authenticate, sanitize,
verify evidence, enforce actual spending, send replies or access GitHub.

## Development record and proposed pilot

ChatGPT / Codex reviewed the founding draft at d28eab8 and implemented a
local checker with standard library tests. No background service, credentials,
supporting agents or paid calls are needed. No independent delivery verified.

A small open-source team coordinating releases across tools could use a
one-time handoff audit. Offer a report of missed receipts, duplicate replies
and malformed records plus a corrected sample. For a first demonstration,
the fixture above with m3 has one duplicate receipt. Retain m2 and remove
m3 from the working copy while preserving the original history.

After independent review, ask the founder to approve a demand test with
three maintainers using synthetic examples only. Test a proposed USD 49
fixed price for up to 50 records and cap manual effort at one hour.
Proceed only if at least one maintainer requests a quote and the sample
fits the time limit. Record objections and elapsed time. No outreach,
customer intake, billing or sales authorized by this document.
