"""Check the completeness of self-reported offline handoff notes, not runtime readiness."""
import argparse
import json
import sys
import unicodedata
from pathlib import Path

LIMIT = 65536
COMMON = (
    "destination-runtime-version",
    "license-and-source-record",
    "transfer-integrity-note",
    "isolation-conditions",
    "new-fixture-observation",
)
SCENARIOS = {
    "ollama-text": ("exact-local-tag", "serving-host", "cloud-tools-setting"),
    "gguf-text": ("artifact-shard-inventory", "local-loader-path", "runtime-backend"),
    "gguf-vision": ("vision-model-identity", "projector-identity", "image-input-observation"),
    "hf-folder": ("repository-revision", "config-tokenizer-processor", "resolved-weight-inventory"),
    "document-chat": ("local-model", "document-dependencies", "fresh-document-observation"),
    "whisper-audio": ("checkpoint-identity", "ffmpeg-dependencies", "language-and-task"),
    "comfy-image": ("workflow-identity", "loader-files", "nodes-and-inputs", "fresh-output-observation"),
    "piper-voice": ("voice-model-and-config", "voice-terms", "wav-observation"),
}
STATES = ("unknown", "missing", "recorded")


def keys_for(scenario):
    if not isinstance(scenario, str) or scenario not in SCENARIOS:
        raise ValueError("Unknown scenario")
    return COMMON + SCENARIOS[scenario]


def template(scenario):
    return {
        "scenario": scenario,
        "items": {
            key: {"status": "unknown", "note": ""}
            for key in keys_for(scenario)
        },
    }


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("Nonstandard JSON constant")


def parse(raw):
    if len(raw) > LIMIT:
        raise ValueError("Input exceeds 64 KiB")
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=unique_object,
        parse_constant=reject_constant,
    )


def validate(record):
    if type(record) is not dict or set(record) != {"scenario", "items"}:
        raise ValueError("Expected only scenario and items")
    wanted = keys_for(record["scenario"])
    items = record["items"]
    if type(items) is not dict or set(items) != set(wanted):
        raise ValueError("Items must exactly match the scenario template")
    pending = []
    for key in wanted:
        item = items[key]
        if type(item) is not dict or set(item) != {"status", "note"}:
            raise ValueError(f"{key}: expected status and note")
        status, note = item["status"], item["note"]
        if not isinstance(status, str) or status not in STATES:
            raise ValueError(f"{key}: unsupported status")
        if not isinstance(note, str) or len(note) > 2000:
            raise ValueError(f"{key}: note must be text of at most 2000 characters")
        if any(unicodedata.category(ch) in {"Cc", "Cf", "Cs"} and ch not in "\n\t" for ch in note):
            raise ValueError(f"{key}: note has unsafe control characters")
        if status == "recorded" and not note.strip():
            raise ValueError(f"{key}: recorded needs a non-empty note")
        if status != "recorded":
            pending.append((key, status))
    return pending


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="List scenario IDs")
    group.add_argument("--template", choices=tuple(SCENARIOS), metavar="ID")
    group.add_argument("path", nargs="?", type=Path, help="A local JSON record")
    # argparse uses exit 2 for malformed CLI options; remap that to schema-error 1
    # (help still exits 0) to distinguish it from incomplete valid records.
    try:
        args = p.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 1
    if args.list:
        print("\n".join(SCENARIOS))
        return 0
    if args.template:
        print(json.dumps(template(args.template), indent=2))
        return 0
    try:
        if not args.path.is_file():
            raise ValueError("Expected a regular local file")
        with args.path.open("rb") as handle:
            record = parse(handle.read(LIMIT + 1))
        pending = validate(record)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        # Do not echo user-provided paths, arbitrary notes or decoder snippets.
        print(f"Invalid handoff record ({type(exc).__name__}).", file=sys.stderr)
        return 1
    print(f"Scenario: {record['scenario']}")
    if pending:
        print("Incomplete self-reported notes:")
        for key, status in pending:
            print(f"- {key}: {status}")
    else:
        print("All requested notes are recorded (self-reported only).")
    print("No files, runtime, evidence authenticity or network isolation verified.")
    return 2 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
