# Log Redactor

Portfolio project 16 · 2027-01-02

## Problem

Debug logs are useful to share, but they often contain emails, internal IP addresses, and credentials. This dependency-free command-line tool redacts common patterns before a log is copied into a ticket or support bundle, while writing a count summary to stderr for auditability.

## Setup and usage

Python 3.10+ is required. No third-party packages or network access are used.

```sh
python3 redact.py example.log --output clean.log
python3 -m unittest -v
```

The tool replaces email addresses, IPv4 addresses, bearer credentials, and `api_key`/`token`/`secret` assignments with typed placeholders. It never modifies the input file.

## Design and limits

Patterns are deliberately explicit and deterministic. The summary is emitted on stderr so stdout can remain a clean stream when no output file is supplied. This is not a complete DLP system: it may miss custom secret formats, and a broad token pattern can redact benign text. Review redacted output before external sharing and add project-specific patterns when needed.

## License and AI assistance

MIT. The implementation, synthetic log, documentation, and tests were prepared with ChatGPT assistance and verified with the included test suite.

