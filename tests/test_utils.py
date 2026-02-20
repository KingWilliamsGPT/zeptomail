"""Tests for zeptomail.utils module."""

import base64
import os
import tempfile

from zeptomail.utils import bytes_to_base64, file_to_base64


class TestBytesToBase64:
    """Tests for bytes_to_base64."""

    def test_empty(self):
        assert bytes_to_base64(b"") == ""

    def test_hello(self):
        result = bytes_to_base64(b"Hello, World!")
        assert result == base64.b64encode(b"Hello, World!").decode("utf-8")

    def test_binary_data(self):
        data = bytes(range(256))
        result = bytes_to_base64(data)
        assert base64.b64decode(result) == data


class TestFileToBase64:
    """Tests for file_to_base64."""

    def test_reads_file(self):
        content = b"file content here"
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as f:
            f.write(content)
            path = f.name

        try:
            result = file_to_base64(path)
            assert base64.b64decode(result) == content
        finally:
            os.unlink(path)

    def test_file_not_found(self):
        import pytest

        with pytest.raises(FileNotFoundError):
            file_to_base64("/nonexistent/path/to/file.txt")
