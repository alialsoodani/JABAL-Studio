# Architecture and feasibility

## Environment audit (14 November 2026)

Host reports Windows NT 10.0.22621 (Windows 11 family); Git 2.55 is installed. Python, FFmpeg, and Inno Setup were absent from PATH. A project-local Python 3.12.16 was acquired with uv. Dependencies and FFmpeg are packaged for the application; no global runtime is required for end users.

## Design

- PySide6 Widgets interface with true RTL Arabic and LTR English layouts. An OFL Noto Sans Arabic font is bundled.
- Local NumPy/SciPy/SoundFile processing. FFmpeg from imageio-ffmpeg decodes compressed input and encodes MP3; SoundFile handles WAV and FLAC.
- One non-destructive processing pipeline: decode or record WAV from a chosen local microphone, measure, optional noise reduction/hum filter, high pass, tonal filters, level-relative compression, optional stereo room response, gain, local peak control, oversampled ceiling check, export.
- References supply measured tonal and dynamics suggestions. Only production-level EQ and compression targets are adjusted; no voice cloning or pitch processing.
- Profiles and reference metadata reside in `%LOCALAPPDATA%/JABAL Studio` (or the platform user-data equivalent). References remain at their original paths.
- The AI calibration handoff exports a JSON measurement package and prompt. A returned JSON profile is range-validated and explicitly reviewed before application. No OpenAI API key or audio upload is used.
- The manual handoff's version 2 envelope contains Arabic or English conversation instructions and a settings schema generated from the validator's rules. Copy refreshes the settings snapshot. The AI reply parser extracts one complete JSON proposal from an explanation or code block, rejects ambiguous/duplicate objects, and requires every field. Structured validation errors support localized field/band messages in both paste and file import. Stored legacy profiles still use the compatible settings loader. The external conversation is manual and depends on the user confirming application of the last reply or supplying a new snapshot after edits.
- The optional local Reference comparison settings route measures both source and reference and renders from the source using the existing engine. Active-frame level and dynamics, broad spectral balance, and estimated decay tails guide bounded settings calculated from the selected mode defaults. Tonal fitting measures the engine's filter responses. The result's active level is checked and a bounded correction is retained only if it improves the target error. Uncertain room estimates turn added space off and are explained in review. A successful worker result commits settings and audio together. A single undo snapshot retains the previous settings and audio without recomputing or mutating their samples. Manual edits rerender the chosen settings. A new recording clears this snapshot.
- PyInstaller builds a self-contained application; Inno Setup wraps it in a per-user installer.

## Constraints

The direct ChatGPT Plus subscription is not assumed to give app API access. The structured manual handoff is the supported default. The first version uses an RMS-based loudness estimate, clearly labeled as such, and a simple spectral noise reducer. Long files are processed in memory; this is a known limit for the first release. Installer testing on a clean Windows 11 machine remains a separate release gate.
