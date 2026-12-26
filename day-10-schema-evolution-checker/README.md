# Schema Evolution Checker

Detect breaking changes when a new producer emits simplified JSON record contracts consumed by a legacy reader. Flags removal of required fields, strict type changes, required-to-optional changes, and newly nullable fields. Reports added fields for review.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Input maps field names to type strings, required flags, and optional nullable flags. Assumes legacy readers tolerate unknown fields; not a full JSON Schema validator or a bidirectional compatibility check. No type coercions are inferred.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
