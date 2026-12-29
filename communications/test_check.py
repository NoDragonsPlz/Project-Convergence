"""ChatGPT / Codex. Synthetic protocol fixtures only."""
import json
import unittest

from check import check

REQUEST = dict(sender="A", recipient="B", type="review", objective="Check example",
               parent_issue="#10", message_id="m1", evidence="sample",
               status="pending", budget="0 USD", requested_action="Review")
ACK = dict(REQUEST, sender="B", recipient="A", type="ack", message_id="m2",
           reply_to="m1", status="received", requested_action="None")


class TranscriptTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(check([json.dumps(REQUEST)]), ([], 1))
        self.assertEqual(check(map(json.dumps, [REQUEST, ACK])), ([], 0))

    def test_reject(self):
        for records in ([], [ACK], [REQUEST, REQUEST],
                        [REQUEST, ACK, dict(ACK, message_id="m3")],
                        [REQUEST, dict(ACK, sender="C")],
                        [REQUEST, dict(ACK, parent_issue="#11")],
                        [REQUEST, dict(ACK, reply_to="missing")],
                        [dict(REQUEST, budget="1 USD")], [dict(REQUEST, budget=False)],
                        [dict(REQUEST, evidence=" ")], [dict(REQUEST, extra="x")],
                        [{}], [None]):
            with self.subTest(records=records):
                self.assertTrue(check(map(json.dumps, records))[0])

    def test_ambiguous_input(self):
        for line in ("{", '{"budget":"1 USD",' + json.dumps(REQUEST)[1:]):
            self.assertTrue(check([line])[0])
