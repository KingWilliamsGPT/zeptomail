"""Tests for zeptomail.exceptions module."""

from zeptomail.exceptions import ZeptoMailError, MimeTypeError, ZeptoMailAPIError


class TestExceptionHierarchy:
    """Tests for the exception class hierarchy."""

    def test_mime_type_error_is_zeptomail_error(self):
        assert issubclass(MimeTypeError, ZeptoMailError)

    def test_mime_type_error_is_type_error(self):
        assert issubclass(MimeTypeError, TypeError)

    def test_api_error_is_zeptomail_error(self):
        assert issubclass(ZeptoMailAPIError, ZeptoMailError)

    def test_api_error_attributes(self):
        err = ZeptoMailAPIError("fail", status_code=422, response_body={"error": "oops"})
        assert err.status_code == 422
        assert err.response_body == {"error": "oops"}
        assert str(err) == "fail"
