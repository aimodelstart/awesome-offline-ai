# Offline handoff scenarios

Documentation reviewed 2026-12-23. These are proposed operator checks, not tests performed by this project. Requirements depend on the particular release and platform. Download or install on an approved connected system before attempting isolation; confirm license and redistribution rights for each component independently. Keep the destination's real hardware, runtime version, local paths and fixture results in your own records.

## 1. Ollama text chat — `ollama-text`

**Job:** finish a new text conversation without relying on a cloud model.

- Connected preparation: install the intended Ollama release for that system. Obtain a specific local tag, record the exact name and available source metadata; do not treat a family name or changing default alias as an immutable package.
- Handoff: preserve the installed model and expected Ollama service. On the destination identify the service used by the client; a model on one host does not establish that it is on another.
- Local preflight: list the intended server's models. `/api/tags` identifies available/installed models (cloud entries may also exist); `/api/ps` is the list of currently loaded models. Do not delete or redownload before checking the exact tag and host.
- Suggested isolated test: disable web tools and cloud functionality, disconnect both app and serving host from internet as authorized (retain permitted LAN link if separate hosts). Send a fresh arithmetic or text transformation prompt; record the requested tag, response and test conditions. A cached reply or list entry is insufficient.
- Failure path: distinguish unreachable service, wrong exact tag, missing local weights and runtime error. Keep each observation separate.

Sources: [Ollama list models](https://docs.ollama.com/api/tags), [running models](https://docs.ollama.com/api/ps), [cloud model scope](https://docs.ollama.com/cloud/models). Additional diagnostic walkthrough: [When the downloaded Ollama model is not found](https://aimodelstart.com/en/guides/ollama-model-not-found-offline/).

## 2. llama.cpp GGUF text — `gguf-text`

**Job:** transfer a text model as a complete file or set of shards.

- Connected preparation: obtain the intended build of llama.cpp and a compatible GGUF release. Keep the publisher's revision, quantization identity and exact shard inventory; record checksums when supplied, including whether they're publisher-provided or local.
- Handoff: copy every shard of the selected variant with the original filenames. Do not mix different quantizations or rebuild an incomplete set by renaming.
- Local preflight: match the binary to OS/architecture/backend, compare every part to the trusted inventory; consult the runner's current documentation for loading the chosen shard set. Do not infer RAM/VRAM requirements from disk size.
- Suggested isolated test: run a fresh short text-only prompt using the selected local path, not an online repository shortcut; record the exact locally selected model and output. A missing shard must be noted as missing, rather than assumed downloadable later.
- Failure path: inspect missing files, unsupported architecture and runtime logs before changing quantization.

Source: [llama.cpp project and runtime documentation](https://github.com/ggml-org/llama.cpp), [split-file tool documentation](https://github.com/ggml-org/llama.cpp/blob/master/tools/gguf-split/README.md).

## 3. llama.cpp vision — `gguf-vision`

**Job:** answer a question about a newly selected local image.

- Connected preparation: select a supported multimodal model and the matching projector from the publisher's exact release. Obtain the compatible runtime with documented multimodal support.
- Handoff: keep separate model and matching projector files, their identities, and a synthetic image with a known property. Do not assume every .gguf file or every text model handles images.
- Local preflight: when the documented manual path needs a projector, select the correct model and projector, not an unrelated mmproj from another variant. Some repository-managed paths may select compatible files automatically; that does not apply to an arbitrary manual transfer.
- Suggested isolated test: ask an image-specific question about your fresh synthetic image, then change one obvious feature in another image. Inspect the answers; a text-only chat success is not evidence of vision support.
- Failure path: distinguish missing projector, unsupported architecture, incompatible runtime and input not attached; preserve actual logs.

Source: [llama.cpp multimodal guidance](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md).

## 4. Hugging Face model folder — `hf-folder`

**Job:** copy an exact model revision to a machine that cannot fetch missing files.

- Connected preparation: choose the repository and immutable revision; determine the loader's dependency requirements. The Hub download API can target a revision and a local directory. Include the model configuration, tokenizer/processor files and every referenced weight shard, not only the largest file.
- Handoff: preserve relative paths and independently list resolved files. If copying a cache that contains symlinks or shared blobs, make sure the destination has the resolved bytes. A filename in a directory listing or a Git LFS pointer is not the weight file itself.
- Local preflight: compare the expected file inventory, source hashes/lengths when available, and local copy. Avoid executing unreviewed remote code; an artifact check does not prove safety.
- Suggested isolated test: configure the documented loader to use the prepared local folder and run one non-sensitive intended task. Record the actual library version, paths, selected revision and errors. A successful transfer alone is not inference proof.
- Failure path: identify missing tokenizer, missing shard, unresolved symlink or loader incompatibility, instead of quietly fetching a different revision.

Sources: [Hub download guide](https://huggingface.co/docs/huggingface_hub/en/guides/download), [Transformers offline guidance](https://huggingface.co/docs/transformers/en/installation#offline-mode). Additional practical walkthrough: [Download an exact Hub model to a local folder](https://aimodelstart.com/en/guides/download-hugging-face-model-to-folder/).

## 5. LM Studio document chat — `document-chat`

**Job:** ask a local question about a newly added synthetic document.

- Connected preparation: obtain the correct LM Studio installer, intended runtime and model; review the document workflow and any embedding models/dependencies it needs.
- Handoff: preserve the local model library, document dependencies, a synthetic document with a unique fact, and a record of the selected configuration.
- Local preflight: open the intended application and select the local model. Confirm that the document workflow does not rely on external tools or a different inference server. Do not take the local chat panel alone as evidence every extension is local.
- Suggested isolated test: add a new synthetic document while offline, ask about its unique identifier and check the answer against the text. If the document was indexed before isolation, repeat with a fresh fixture. Record retrieval/answer errors separately.
- Failure path: distinguish model load, document ingestion, embeddings/indexing and generation. Do not silently switch to a cloud-based embedding service.

Source: [LM Studio offline operation](https://lmstudio.ai/docs/app/offline), [chat with documents](https://lmstudio.ai/docs/app/basics/rag).

## 6. Whisper transcription — `whisper-audio`

**Job:** turn a local recording into text without sending it to a service.

- Connected preparation: select the intended Whisper release, multilingual checkpoint when needed, Python/runtime dependencies and FFmpeg. The original Whisper package may download weights when a checkpoint is first requested.
- Handoff: preserve the selected checkpoint and runtime dependencies, a short synthetic or non-sensitive audio fixture, language/task setting and expected key words or numbers.
- Local preflight: verify the runtime can find the staged checkpoint and FFmpeg. Use a supported local checkpoint, not a hosted transcription API. Whisper Turbo is intended for transcription rather than speech-to-English translation; the official example explains that it retains the original language.
- Suggested isolated test: transcribe a fresh local fixture with a known spoken date/time. Compare key facts manually. One correctly transcribed clip does not measure its accuracy on another language, dialect or recording.
- Failure path: record missing dependencies, wrong language/task or missing checkpoint separately from transcription errors.

Source: [OpenAI Whisper v20250625 documentation](https://github.com/openai/whisper/blob/v20250625/README.md).

## 7. ComfyUI image workflow — `comfy-image`

**Job:** produce a new local image from an existing workflow.

- Connected preparation: obtain a compatible ComfyUI build, graph, exact checkpoints and companion files used by its loader nodes. Pin custom node versions and only install trusted code/dependencies. Some workflows rely on online API nodes or automatic downloads; exclude or replace them deliberately.
- Handoff: preserve the workflow JSON, exact model paths, custom-node code/dependencies and a synthetic input image if needed. A graph without the referenced artifacts is insufficient.
- Local preflight: inspect loader selections and missing nodes/inputs. Verify the documented relative paths for the selected loaders rather than placing arbitrary files in a single folder.
- Suggested isolated test: change the seed or another controlled input and enqueue a new job offline. Inspect the newly created result and the runtime history, not an old saved preview.
- Failure path: distinguish missing checkpoint, missing custom node, missing input, model incompatibility and network dependency. Do not report success from a PNG that existed before the run.

Source: [ComfyUI model files and loader nodes](https://docs.comfy.org/basic-concepts/models).

## 8. Piper speech synthesis — `piper-voice`

**Job:** generate a fresh WAV using a selected offline voice.

- Connected preparation: choose the intended Piper runtime distribution and a voice package with its corresponding ONNX and configuration file. Review the engine license and the individual voice's model card/terms separately; an engine license does not automatically extend to voices.
- Handoff: preserve both voice files, their identifiers, required installed runtime dependencies and a short original test sentence. Keep the voice locale and sample-rate expectations from the exact voice documentation.
- Local preflight: check that both files exist and refer to the intended voice. Compare the configuration's sample-rate declaration with the documented or generated output, not just its filename.
- Suggested isolated test: synthesize a new sentence offline, verify the resulting new WAV opens and audibly contains the intended sentence; record the output metadata and your observation. No claim about quality or audio speed is implied by file existence.
- Failure path: distinguish missing config, wrong voice, incompatible runtime, sample-rate mismatch and output path; never substitute an arbitrary similarly named configuration.

Sources: [OHF-Voice Piper project](https://github.com/OHF-Voice/piper1-gpl), [CLI usage](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md), [voice repository](https://huggingface.co/rhasspy/piper-voices).

---

## Related projects and design scope

These projects solve different jobs. We reviewed their public documentation on 2026-12-23, not their execution.

| Project | Existing strength | Our complementary scope |
|---|---|---|
| [Awesome Local AI](https://github.com/msb-msb/awesome-local-ai) | Curated discovery of locally runnable AI tools and resources. | This repository is a task-by-task handoff checklist, not another catalog of model names, ratings or links. |
| [LocalAI](https://github.com/mudler/LocalAI) | An actual inference engine for multiple modalities and compatible APIs. | This guide does not implement or compete with a backend; it records dependencies, exact handoff and proposed isolation checks across multiple runtimes. |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Inference implementation, model tooling and supported hardware/format documentation. | We link to its authoritative guide for runner-specific instructions and add a reusable transfer checklist; we do not copy its code or claim to replace it. |

A keyword search, package listing or even an exact checksum tells you something different from a real disconnected run. This repo only helps capture that distinction. Keep unknown fields unknown. Revise these scenarios when upstream documentation changes; no weight downloads, hardware claims or network traffic measurements are included.
