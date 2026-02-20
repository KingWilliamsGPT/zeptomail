"""Tests for zeptomail.mime module."""

import pytest

from zeptomail.mime import MimeType, UNSUPPORTED_ATTACHMENT_FORMATS
from zeptomail.exceptions import MimeTypeError


class TestMimeType:
    """Tests for the MimeType class."""

    def test_value_property(self):
        mt = MimeType("application", "pdf")
        assert mt.value == "application/pdf"

    def test_str(self):
        mt = MimeType("image", "png")
        assert str(mt) == "image/png"

    def test_repr(self):
        mt = MimeType("text", "plain")
        assert repr(mt) == "MimeType(type_='text', subtype='plain')"

    def test_bool_true(self):
        mt = MimeType("text", "html")
        assert bool(mt) is True

    def test_bool_false_empty(self):
        mt = MimeType("", "")
        assert bool(mt) is False

    def test_bool_false_partial(self):
        assert bool(MimeType("text", "")) is False
        assert bool(MimeType("", "html")) is False

    def test_is_valid_allowed(self):
        mt = MimeType("application", "pdf")
        assert mt.is_valid() is True

    def test_is_valid_blocked(self):
        mt = MimeType("application", "exe")
        assert mt.is_valid() is False

    def test_validate_success(self):
        mt = MimeType("text", "csv")
        result = mt.validate()
        assert result is mt

    def test_validate_failure(self):
        mt = MimeType("application", "bat")
        with pytest.raises(MimeTypeError, match="Unsupported MIME type"):
            mt.validate()

    def test_from_string(self):
        mt = MimeType.from_string("image/jpeg")
        assert mt.type_ == "image"
        assert mt.subtype == "jpeg"

    def test_from_string_with_spaces(self):
        mt = MimeType.from_string("  text/plain  ")
        assert mt.type_ == "text"
        assert mt.subtype == "plain"

    def test_from_string_invalid(self):
        with pytest.raises(ValueError, match="Invalid MIME type string"):
            MimeType.from_string("invalid")

    def test_equality(self):
        a = MimeType("text", "plain")
        b = MimeType("text", "plain")
        assert a == b

    def test_inequality(self):
        a = MimeType("text", "plain")
        b = MimeType("text", "html")
        assert a != b

    def test_equality_other_type(self):
        mt = MimeType("text", "plain")
        assert mt != "text/plain"

    def test_hash(self):
        a = MimeType("text", "plain")
        b = MimeType("text", "plain")
        assert hash(a) == hash(b)
        assert {a, b} == {a}


class TestUnsupportedFormats:
    """Tests for the unsupported attachment formats list."""

    def test_exe_blocked(self):
        assert "exe" in UNSUPPORTED_ATTACHMENT_FORMATS

    def test_bat_blocked(self):
        assert "bat" in UNSUPPORTED_ATTACHMENT_FORMATS

    def test_pdf_not_blocked(self):
        assert "pdf" not in UNSUPPORTED_ATTACHMENT_FORMATS

    def test_is_tuple(self):
        assert isinstance(UNSUPPORTED_ATTACHMENT_FORMATS, tuple)
