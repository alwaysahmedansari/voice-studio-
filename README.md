# Voice Studio — experimental four-file bootstrap

Working name only. Based on Audiops by SayedShaun, Apache-2.0. Upstream: https://github.com/sayedshaun/audiops at commit `ce1cb7e708b791021be64e9a8f24f6f1edc3a784`. The original license, notices, internal namespace and model logic are retained. The generated APK has a separate application ID (`com.ahmed.voicestudio`). The original artwork and other internal branding remain for this experiment; review trademarks, artwork and third-party licenses before public distribution.

## Build

Create a new repository, unzip these four files at its root (including the hidden `.github` folder), and commit to `main`. In GitHub Actions, run **Build Voice Studio (experimental)** if not already triggered. The workflow fetches the exact upstream revision, applies checked patches, runs upstream host unit tests and Android lint, and builds an ARM64 debug APK. Download the `VoiceStudio-debug-and-source` artifact from a successful run. APK is experimental, debug-signed; ephemeral runner signing keys are not guaranteed to match between builds. Do not use for production distribution.

## Scope

The home tool list is narrowed to Enhance speech (Fast and Studio), Noise reduction, Equalizer, Volume, Trim and Analyze. Other upstream engines, settings, dependencies and model downloads remain in the code; this is a focused UI experiment, not a complete extraction. Original recording, audio import, history and export paths remain. No video import or CrispVoice-specific additional processing is implemented. No new AI model training or conversion is performed. Studio uses upstream's LiteRT Resemble Enhance model (about 570 MB download; subsequent inference offline). Upstream reports roughly 1.5 GB peak memory, with performance dependent on device; verify on a real phone. Internet is required for initial model acquisition. No new API keys required.

## Validation

Run `python3 tools/test_app.py` for local synthetic fixture tests. CI additionally checks the actual pinned upstream anchors and builds the app. A successful build alone does not demonstrate runtime correctness. Smoke-test launching, audio import, initial Studio model download, processing a 10–30 second recording, playback, export and offline processing after download. Compare with the original at matched loudness. No claims of matching CrispVoice until measured.

Original upstream source and licenses are included in the CI source archive. Preserve copyright and notices and verify third-party/model terms before distribution. The full upstream dependency set includes components with other licenses (including GPL components); do not assume the whole APK is Apache-only. No publishing is automated.
