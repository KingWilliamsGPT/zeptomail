"""Tests for the top-level zeptomail package."""

import zeptomail


class TestPackageExports:
    """Verify the public API is accessible from the top-level package."""

    def test_version(self):
        assert hasattr(zeptomail, "__version__")
        assert isinstance(zeptomail.__version__, str)

    def test_config(self):
        assert hasattr(zeptomail, "Config")

    def test_email(self):
        assert hasattr(zeptomail, "Email")

    def test_mime_type(self):
        assert hasattr(zeptomail, "MimeType")

    def test_exceptions(self):
        assert hasattr(zeptomail, "MimeTypeError")
        assert hasattr(zeptomail, "ZeptoMailError")
        assert hasattr(zeptomail, "ZeptoMailAPIError")

    def test_utils(self):
        assert hasattr(zeptomail, "bytes_to_base64")
