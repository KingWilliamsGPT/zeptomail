# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-02-19

### Added

- `Config` class for API key and endpoint configuration
- `Email` class for composing and sending transactional emails
- `MimeType` class with validation against ZeptoMail's blocked extension list
- `MimeType.from_string()` class method for parsing MIME type strings
- `bytes_to_base64()` and `file_to_base64()` utility functions
- `ZeptoMailError`, `MimeTypeError`, and `ZeptoMailAPIError` exception classes
- Full type annotations and PEP 561 `py.typed` marker
- Comprehensive test suite
