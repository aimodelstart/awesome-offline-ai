# Awesome Offline AI — handoff checklist

**Prepare a local AI workflow on a connected machine, then check what has to work on the destination without internet access.**

This is an open reference and a small offline checklist validator for eight practical scenarios. It is not a model catalogue, a bundle of model weights, a runtime, a benchmark, a privacy guarantee, or an air-gap certification tool. We checked upstream documentation on 2026-12-23 and tested only the included checklist code on synthetic records. We have not installed these runtimes, downloaded their weights, measured their speed, or performed the offline experiments below.

## Start here

1. Pick one scenario from [the handoff guide](SCENARIOS.md). Record the destination OS, architecture, runtime version and exact artifact identity. Obtain installation packages, dependencies, model files, license terms and any approved inputs on a connected system first.
2. Verify each required artifact and component. When available, compare byte lengths and cryptographic hashes to a trusted publisher's record. A checksum calculated from your own copy can detect changes between your machines, not prove the source is authentic.
3. Transfer the necessary files using an approved method. Keep relative paths, references and license information intact; do not transfer authorization tokens, raw private datasets or credentials by default.
4. Install locally and confirm the intended runtime is using the intended files/server. For a network-isolation experiment, follow your organization's policy and isolate the application **and** the inference host from internet access. If the two machines communicate over a trusted local network, keep that permitted local path available. Disable or remove cloud fallbacks and online tools first.
5. Try one **new, non-sensitive** fixture, not a cached reply or previous output. Record exact configuration, test time, what you observed, and any unknowns. A single task working with internet disconnected does not prove that every function works offline or that the machine is air-gapped.

## Choose a scenario

| Task | What the handoff must preserve |
|---|---|
| Ollama text chat | Exact local tag, serving host, runtime and a new local prompt |
| llama.cpp GGUF text | Complete selected file/shard set and compatible runtime |
| llama.cpp vision | Model and matching projector; image input tested separately |
| Hugging Face model folder | Immutable revision, config/tokenizer and referenced weight files |
| LM Studio document chat | Local LLM, document embedding dependencies and fresh document |
| Whisper transcription | Runtime, FFmpeg, selected multilingual checkpoint and audio fixture |
| ComfyUI image workflow | Exact graph, checkpoint/companion models, custom nodes and inputs |
| Piper speech synthesis | Exact voice plus corresponding config, runtime and voice/model terms |

## Optional: validate your handoff notes

The validator uses Python 3.9+ standard library only. It **does not access the network**, inspect files mentioned in the notes, run model commands, validate evidence authenticity, or decide if your machine is offline. It checks that the record contains the scenario's required items and explicit statuses. Each item can be `unknown`, `missing`, or `recorded`. “Recorded” means you wrote a non-empty evidence note, not a verified result. Do not include credentials or sensitive data.

```sh
python3 check_handoff.py --list
python3 check_handoff.py examples/ollama-text.json
python3 -m unittest -v
```

The example is deliberately incomplete. The command exits 2 and lists the unknown/missing items. To use it, copy the example and replace its fields with your own observations (not guesses). For another scenario, use `--template SCENARIO_ID` to print a blank JSON template, then save it to a file. Exit 0 means all requested notes are recorded; exit 2 means notes remain incomplete; exit 1 means invalid file or schema. These are record-completeness statuses, not runtime verdicts.

### Compatibility checks

The repository workflow in [Checklist tests](.github/workflows/checklist-tests.yml) is configured to run the existing synthetic tests on Ubuntu with CPython 3.9.25, 3.11 and 3.14. Python 3.9 reached end of life on 2025-10-31; it is included only to check the legacy compatibility floor, not recommended for new installations. Use a currently supported Python release ([Python release status](https://devguide.python.org/versions/)). The maintained minor-version jobs print the actual selected patch version. The workflow does not install package dependencies, fetch model weights, launch model runtimes or establish that a workflow works offline. GitHub may fetch the interpreter during setup; the test suite itself uses only the standard library and local synthetic records. A configured workflow is not a passing hosted test run.

[Methodology, upstream sources and comparison with existing projects](SCENARIOS.md). [Contributing](CONTRIBUTING.md).

Maintained by AI Model Start. MIT applies to our original guide and checklist code only; linked runtimes, model weights, data and voices retain their own licenses. No third-party implementation or weights are distributed here.
