"""Pruebas del protocolo de mensajes."""

from __future__ import annotations

import unittest

from pdc_remote_support.network.protocol import (
    ProtocolMessage,
    MessageType,
    make_hello,
    make_session_request,
    make_session_accept,
    make_session_reject,
    make_error,
)


class ProtocolTestCase(unittest.TestCase):
    def test_message_roundtrip(self):
        msg = make_hello("machine-123", "2.0.0-dev")
        text = msg.to_json()
        parsed = ProtocolMessage.from_json(text)
        self.assertEqual(parsed.type, MessageType.HELLO)
        self.assertEqual(parsed.payload["machine_id"], "machine-123")

    def test_session_request(self):
        msg = make_session_request("target-456", "requester-123")
        self.assertEqual(msg.type, MessageType.SESSION_REQUEST)
        self.assertEqual(msg.payload["target_id"], "target-456")
        self.assertEqual(msg.payload["requester_id"], "requester-123")

    def test_error_message(self):
        msg = make_error("algo falló")
        self.assertEqual(msg.type, MessageType.ERROR)
        self.assertEqual(msg.payload["error"], "algo falló")


if __name__ == "__main__":
    unittest.main()
