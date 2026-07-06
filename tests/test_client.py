"""Tests for zeptomail.client module."""

import pytest
import responses

from zeptomail.client import Config, Email, _safe_set
from zeptomail.mime import MimeType
from zeptomail.exceptions import ZeptoMailAPIError


# ── Config tests ────────────────────────────────────────────


class TestConfig:
    """Tests for the Config class."""

    def test_basic_creation(self):
        cfg = Config(api_key="test-key-123")
        assert cfg.api_key == "test-key-123"
        assert cfg.url == Config.DEFAULT_URL
        assert cfg.timeout == 30

    def test_custom_url(self):
        cfg = Config(api_key="k", url="https://custom.api/v2/email")
        assert cfg.url == "https://custom.api/v2/email"

    def test_custom_timeout(self):
        cfg = Config(api_key="k", timeout=120)
        assert cfg.timeout == 120

    def test_headers_set(self):
        cfg = Config(api_key="my-secret-key")
        assert cfg.headers["Authorization"] == "Zoho-enczapikey my-secret-key"
        assert cfg.headers["Content-Type"] == "application/json"
        assert cfg.headers["Accept"] == "application/json"

    def test_empty_api_key_raises(self):
        with pytest.raises(ValueError, match="api_key must not be empty"):
            Config(api_key="")


# ── _safe_set tests ─────────────────────────────────────────


class TestSafeSet:
    """Tests for the _safe_set helper."""

    def test_truthy_value(self):
        d = {}
        _safe_set("key", "value", d)
        assert d["key"] == "value"

    def test_falsy_value_none(self):
        d = {}
        _safe_set("key", None, d)
        assert "key" not in d

    def test_falsy_value_empty_string(self):
        d = {}
        _safe_set("key", "", d)
        assert "key" not in d

    def test_falsy_value_empty_list(self):
        d = {}
        _safe_set("key", [], d)
        assert "key" not in d


# ── Email payload tests ────────────────────────────────────


class TestEmailPayload:
    """Tests for Email._build_payload (internal)."""

    def setup_method(self):
        self.config = Config(api_key="test-key")
        self.email = Email(self.config)

    def test_minimal_payload(self):
        payload = self.email._build_payload(
            from_="sender@example.com",
            from_name="Sender",
            to=["user@example.com"],
            subject="Hello",
        )
        assert payload["subject"] == "Hello"
        assert payload["from"]["address"] == "sender@example.com"
        assert payload["from"]["name"] == "Sender"
        assert len(payload["to"]) == 1
        assert payload["to"][0]["email_address"]["address"] == "user@example.com"
        # Optional fields should be absent
        assert "textbody" not in payload
        assert "htmlbody" not in payload
        assert "reply_to" not in payload
        assert "attachments" not in payload
        assert "bounce_address" not in payload

    def test_full_payload(self):
        email = Email(self.config, bounce_address="bounce@example.com")
        payload = email._build_payload(
            from_="sender@example.com",
            from_name="Sender",
            to=["a@b.com", "c@d.com"],
            subject="Sub",
            text_body="Plain text",
            html_body="<p>HTML</p>",
            reply_to=[("reply@example.com", "Reply")],
            client_reference="ref-42",
        )
        assert payload["textbody"] == "Plain text"
        assert payload["htmlbody"] == "<p>HTML</p>"
        assert payload["bounce_address"] == "bounce@example.com"
        assert payload["client_reference"] == "ref-42"
        assert len(payload["to"]) == 2
        assert len(payload["reply_to"]) == 1
        assert payload["reply_to"][0]["address"] == "reply@example.com"

    def test_recipient_string(self):
        payload = self.email._build_payload(
            from_="s@e.com",
            from_name="S",
            to=["user@example.com"],
            subject="Hi",
        )
        r = payload["to"][0]["email_address"]
        assert r["address"] == "user@example.com"

    def test_recipient_dict(self):
        payload = self.email._build_payload(
            from_="s@e.com",
            from_name="S",
            to=[{"address": "user@example.com", "name": "User"}],
            subject="Hi",
        )
        r = payload["to"][0]["email_address"]
        assert r["address"] == "user@example.com"
        assert r["name"] == "User"

    def test_attachments(self):
        mt = MimeType("application", "pdf")
        payload = self.email._build_payload(
            from_="s@e.com",
            from_name="S",
            to=["u@e.com"],
            subject="Hi",
            attachments=[("base64data", mt, "file.pdf")],
        )
        att = payload["attachments"][0]
        assert att["content"] == "base64data"
        assert att["mime_type"] == "application/pdf"
        assert att["name"] == "file.pdf"

    def test_attachment_invalid_mime_raises(self):
        mt = MimeType("application", "exe")
        with pytest.raises(Exception):
            self.email._build_payload(
                from_="s@e.com",
                from_name="S",
                to=["u@e.com"],
                subject="Hi",
                attachments=[("data", mt, "malware.exe")],
            )


# ── Email.send integration tests (mocked HTTP) ─────────────


class TestEmailSend:
    """Tests for Email.send with mocked HTTP responses."""

    def setup_method(self):
        self.config = Config(api_key="test-key")
        self.email = Email(self.config)

    @responses.activate
    def test_send_success(self):
        responses.add(
            responses.POST,
            Config.DEFAULT_URL,
            json={"message": "OK", "request_id": "abc123"},
            status=200,
        )
        result = self.email.send(
            from_="sender@example.com",
            from_name="Sender",
            to=["user@example.com"],
            subject="Test",
            text_body="Hello",
        )
        assert result["message"] == "OK"
        assert result["request_id"] == "abc123"

    @responses.activate
    def test_send_api_error(self):
        responses.add(
            responses.POST,
            Config.DEFAULT_URL,
            json={"error": {"code": "INVALID_TOKEN", "details": "Bad key"}},
            status=401,
        )
        with pytest.raises(ZeptoMailAPIError) as exc_info:
            self.email.send(
                from_="sender@example.com",
                from_name="Sender",
                to=["user@example.com"],
                subject="Test",
                text_body="Hello",
            )
        assert exc_info.value.status_code == 401
        assert "INVALID_TOKEN" in str(exc_info.value.response_body)

    @responses.activate
    def test_send_server_error(self):
        responses.add(
            responses.POST,
            Config.DEFAULT_URL,
            body="Internal Server Error",
            status=500,
        )
        with pytest.raises(ZeptoMailAPIError) as exc_info:
            self.email.send(
                from_="sender@example.com",
                from_name="Sender",
                to=["user@example.com"],
                subject="Test",
                text_body="Hello",
            )
        assert exc_info.value.status_code == 500

    @responses.activate
    def test_sent_payload_structure(self):
        """Verify the JSON body actually sent to the API."""
        responses.add(responses.POST, Config.DEFAULT_URL, json={"message": "OK"}, status=200)
        self.email.send(
            from_="s@e.com",
            from_name="S",
            to=["u@e.com"],
            subject="Sub",
            html_body="<b>Hi</b>",
        )
        import json

        body = json.loads(responses.calls[0].request.body)
        assert body["subject"] == "Sub"
        assert body["from"]["address"] == "s@e.com"
        assert body["htmlbody"] == "<b>Hi</b>"
