# Test report — 26 November 2026

## Public Windows installer — 26 November 2026

- Published [GitHub release v0.5.0](https://github.com/alialsoodani/JABAL-Studio/releases/tag/v0.5.0) from source commit `320fbab55afee63855c9de275d08bae6ad2bf955`. It is a public, non-draft release. The installer is the previously tested 0.5.0 binary; no processing code or installer bytes were changed for publication.
- Downloaded the complete EXE anonymously through its [direct download URL](https://github.com/alialsoodani/JABAL-Studio/releases/download/v0.5.0/JABAL-Studio-Setup-0.5.0-x64.exe). Verified **97,984,844 bytes**, the Windows executable header, and SHA-256 `9b043fc81d9a9e9a562aeee1d4f16aded848e4c1835faddae28ef4c556625cb0`. Also downloaded and checked the public checksum sidecar. These bytes match the Arabic/English install/startup/uninstall checks recorded below.
- Confirmed the packaged Python DLL, Visual C++ runtime, Qt Widgets library, Arabic font and audio tools are included. Users install the EXE; Python and PowerShell are not additional runtime requirements. The tested target remains Windows 11 x64. Windows 12, additional hardware and a developer-tool-free Windows VM remain untested. The installer is unsigned.
- Published `JABAL-Studio-0.5.0-Third-Party.zip` (**43,139,212 bytes**, SHA-256 `51415262d82ec8415ab51b9a2836a6caec3013e71a8809e168f7929cbb48d555`) containing license texts, source information and four upstream source archives. Checked the tar archives and ZIP integrity. Verified the upstream Qt source archive is accessible, and recorded version-specific source locations for runtime Python packages. The source ZIP is optional for application users.
- Read the Qt playback FFmpeg version/configuration directly from the bundled DLL: **9.0.1**, distinct from the GPL-enabled standalone FFmpeg **9.0.2** executable. Both core source archives are included, alongside PySide/shiboken 6.12.0 and libsndfile 1.2.2. The Gyan provider identifies the standalone FFmpeg source commit as `946fcce07b6dcd0331c8cc609192aeff5e1924f8`. Further static dependency provenance/archival work is explicitly described in the source notes; this collection is not a certification of a fully reproducible third-party toolchain.
- This publication changed documentation and assets, so the existing 57-test source result and exact-binary installation checks were reused. The newly required check was the anonymous public download and byte-for-byte identity verification, which passed.

## GitHub source publication — 26 November 2026

- Created the public [alialsoodani/JABAL-Studio](https://github.com/alialsoodani/JABAL-Studio) repository and pushed the 49 reviewed source, documentation and resource files in initial commit `95c04b2361756ebe342973b73d8b444ee964d6eb`. Local `main` tracks `origin/main`. The previous staged index was backed up before committing; existing work was included rather than discarded. Commits use the owner's GitHub noreply address.
- Verified public visibility, default branch `main`, GitHub's MIT license detection and the project description. Added audio, Arabic, Python, PySide6, Windows and related repository topics. The published Git tree matched all 49 local commit file objects.
- Downloaded the source ZIP anonymously and verified all 49 archive entries against the published Git blob hashes. Inspected the live GitHub repository page, Arabic introduction and synthetic screenshot rendering. Development and privacy documentation, the English screenshot and issue templates are included.
- [Windows CI run 45715947619](https://github.com/alialsoodani/JABAL-Studio/actions/runs/45715947619) succeeded on the hosted `windows-2022` runner. Its logs report **57 passed in 17.20s**, followed by successful application packaging and Inno Setup compilation. Installer artifact upload was skipped and the run exposed zero downloadable artifacts.
- No public release or installer was published. Application code, audio behavior and the locally tested installer were unchanged. Follow-up publishing-status edits affect documentation only. Remaining public binary distribution work and human audio/accessibility checks stay tracked in `FUTURE_CHANGES_AR.md`.

## GitHub publication preparation — 26 November 2026

- Added Arabic/English project orientation, two synthetic-audio screenshots, privacy details, contributor guidance, bilingual issue/PR templates, draft release notes, a copied build-version manifest and a publishing guide for the proposed `alialsoodani/JABAL-Studio` repository.
- Checked 29 local Markdown links and image paths across the five principal updated/new guides; all resolved. Markdown code fences were balanced. Verified that the public build-version JSON matches the recorded 0.5.0 build manifest.
- Inspected the Git candidate file list: 49 files, including 45 UTF-8 text candidates. No private-audio or executable/shared-library/private-key file extensions were present in that list, and a scan for common private-key/GitHub/API-token patterns found no matches. This is a limited pattern scan, not a guarantee that arbitrary sensitive prose cannot exist. Verified ignore rules for sample environment, certificate, audio, installer and cache paths. Existing staging and uncommitted work were retained.
- The workflow now includes pull requests, read-only repository permissions, a compiler PATH for Inno Setup 7/6, and a single application build reused for the installer. Installer artifact upload is off by default and requires explicit manual dispatch after dependency-source distribution is completed. Reviewed the YAML changes; GitHub Actions execution remains untested until a repository is connected.
- No application/DSP code or installer was changed. The existing installer still matches SHA-256 `9b043fc81d9a9e9a562aeee1d4f16aded848e4c1835faddae28ef4c556625cb0`. Audio tests were not rerun for documentation and CI configuration changes; the last application suite result remains 57 passed.
- No GitHub repository was created, no Git commit/remote/push was performed, and no release was published during this preparation. Public binary release still needs corresponding-source arrangements for bundled dependencies, followed by release/link/download verification. Source documentation can be published separately.

## 0.5.0 Windows installer — 25 November 2026

- Full source suite passed: **57 tests** after setting the release version to 0.5.0. Existing uncommitted work was retained. Audio processing algorithms were not changed for packaging.
- Built the windowed AMD64 application with PyInstaller 6.22.3 and the installer with Inno Setup 7.1.1. Runtime package versions were checked against `uv.lock`; the existing environment was reused with `scripts/build.ps1 -SkipSync` because the local uv cache lock was inaccessible. The versioned bundle includes the application icon, Arabic font, codecs, version resources, runtime license texts and build metadata. The conflicting `icuuc.dll` is absent.
- A private test executable reused the production executable's exact PYZ archive and shared-library/data directory. Archive bytes were compared directly. This frozen check passed in Arabic and English: M4A source/reference decoding, local reference enhancement and undo, calibration analysis copied through the Windows clipboard with current settings and strict integer EQ schema, rejection of a fractional EQ gain with its band identified, paste of explanation plus one complete JSON proposal, application without saving, separate enhancement, actual Playing/Paused states for original and result, WAV/FLAC/MP3 export, an English HTML report, and persisted saved settings. The reference file remained byte-for-byte unchanged. The private test executable is excluded from the installer.
- Reviewed captured frozen main and calibration screens in Arabic and English, including the invalid EQ message. Copies are in `ui-preview/releases/0.5.0` in the parent workspace. Earlier layout and size checks are recorded below.
- The final installer was exercised twice on Windows 11 x64 build 22621, using silent Arabic and English setup. Each installed to a fresh project-local directory without shortcuts, registered version 0.5.0 per user, and matched all **411 payload files** by SHA-256. The actual installed application entry point displayed **جبل ستوديو 0.5.0**. Each uninstaller returned 0, removed the executable and removed its uninstall registration. Tests used isolated application data and did not replace an existing installation. Installation required normal access to Windows user folders outside the restricted test sandbox.
- Artifact: `dist/installer/JABAL-Studio-Setup-0.5.0-x64.exe`, **97,984,844 bytes**. SHA-256: `9b043fc81d9a9e9a562aeee1d4f16aded848e4c1835faddae28ef4c556625cb0`. A matching `.exe.sha256` file is provided. Application version metadata reports 0.5.0 and its PE subsystem is Windows GUI. The icon has 16–256 pixel variants and is embedded in the executable.
- Remaining limits: the installer is unsigned; Windows 12 and a clean machine without developer tools were not available for testing. The interactive setup wizard was not walked manually. Microphone hardware capture, listening quality on real recordings, accessibility with a screen reader and actual external AI conversations remain human checks. Redistributing binaries, including limited sharing, still requires completing the corresponding-source arrangements described in `docs/THIRD_PARTY.md`; this build does not certify public-release compliance.

Packaging changes are in `scripts/build.ps1`, `scripts/build-installer.ps1`, `scripts/prepare_release.py`, `installer/jabal.iss`, and `docs/licenses`. Version and title updates touch `pyproject.toml`, `uv.lock`, `src/jabal/__init__.py`, `main.py` and `ui_build.py`. README, changelog, third-party notices and the remaining human-review item were updated. Previous release outputs were preserved.

## Conversational AI handoff — 24 November 2026

- Full suite passed with 57 tests. The copied Arabic/English instructions are tested for asking before proposing, clarification of ambiguous requests, supported control examples, limits on unsupported requests, the distinction between original measurements and current settings, and confirmation/resynchronization in follow-ups. The exported schema shares the same numeric rules as validation, including strict integer equalizer gains. Tests cover its boundaries and confirm that altering an exported schema does not alter validation rules.
- Import tests cover a complete JSON object alone or with explanation/code fences, bracketed prose and numeric lists, UTF-8 BOM, missing fields one by one, duplicate fields, multiple proposals, array/nested wrappers, unknown fields, nonfinite values, incorrect scalar types and equalizer errors. Invalid equalizer values retain their supplied values and report the exact index and frequency. Legacy stored-profile loading continues to fill its supported missing fields.
- Arabic/English UI journeys verify real clipboard contents, copy-time settings refresh, whole-reply paste, specific incomplete-reply and fractional-equalizer messages, blocked application on errors, correction and manual application, enhancement, a follow-up after a manual edit, and identical diagnostics for JSON file import. A separate local-reference integration check copies the comparison result into AI calibration while preserving its settings and exact processed audio until application. Existing direct-reference, audio, export, playback-layout and recording tests pass.
- Native Windows checks captured instructions, an invalid equalizer, an incomplete reply and a valid proposal in both languages at 1000×640. Every visible control fits inside the client and wrapped instructions/errors have sufficient height. Numeric isolates preserve signed limits in Arabic. The native 1366×768 resize was constrained by the monitor to 1282×700, and 1800×1000 rendering also passed the label/button checks. Starting from a local-reference result, both languages copied current settings, accepted a corrected complete reply with explanation and rendered after the separate Enhance action. Reference file bytes remained unchanged. Captures and synthetic analysis snapshots are under `ui-preview/implemented/natural-ai` in the parent workspace.
- Request, follow-up and unsupported-request scenarios use representative external replies and checks of the instruction contract. No live Gemini/ChatGPT conversation was exercised. Provider compliance with the questions, explanation and follow-up instructions remains a human integration check. Listening quality remains a human check on real recordings.

The implementation adds `src/jabal/ai_prompt.py` and `tests/test_ai_handoff.py`, updates shared validation/error details in `core.py`, packaging/parsing in `storage.py`, the inline dialog messages and copy refresh in `ui_ai.py`, and file-import messages in `main.py`. README, schema, architecture, changelog and remaining human-review notes describe the agreed workflow.

## AI apply and optional saving — 20 November 2026

- The Apply button was tied to the active changes tab. Removed that tab dependency so a valid parsed reply can be applied while viewing the summary, JSON or reference help. Paste still opens the changes review, and invalid settings remain blocked by the existing parser.
- Full suite passed with 21 tests. Added Arabic/English regression coverage for clipboard paste, application readiness before any save, valid state across all tabs, canceled saves, failed saves, the exact saved analysis package, invalid settings across tabs and application from the summary. Applying returns to the main window with manual enhancement ready.
- Native Windows Qt checks captured the dialog in both languages and applied from the summary while a test guard rejected any attempt to open a save dialog. The new Save analysis label fits the existing row. Captures are under `ui-preview/implemented/ai-apply` in the parent workspace.
- Renamed the optional analysis-save action and clarified its tooltip. The reusable-settings naming dialog now asks for a settings name. The README explains retaining the analysis package and saving reusable processing settings through App settings.

## Local reference comparison — 20 November 2026

- Full suite passed with 19 tests. After adding a popup-layout regression, the two Arabic/English reference journey cases passed independently. The popup check verifies that the first and third settings choices fit in the list and that the reference choice is enabled.
- Reference DSP coverage uses controlled synthetic audio to check source-dependent tone adjustments, differing sample rates, active-level consistency when source gain changes, deterministic repeated comparison, room estimation, true-peak protection, unchanged input arrays, rejection of silent/short/nonfinite input, and bounded targets for extreme reference levels. Four-channel input with added room and opposite-polarity stereo level handling are covered. Fixed the existing room processor's multi-channel broadcast failure by using its mono mix for stereo room output. Mono and stereo processing retain their existing paths.
- The UI journey runs in Arabic RTL and English LTR. It covers missing reference, direct enhancement before source analysis, duplicate-action prevention, on-demand review, editing and rerendering without recalibration, language switching, restoration of the exact previous audio array and settings, restoration of export/listening selection, a missing reference file followed by successful retry, and clearing undo when importing another recording. Existing AI handoff, clipboard, processing, export and recording tests pass.
- Offscreen layout assertions cover 1100×640, 1366×768 and 1800×1000 using the application's bundled font. New actions stay inside the window. At narrow widths the action rows wrap. Only the sound fields scroll, keeping Enhance, View changes and Undo available.
- Native Windows checks at 200% scaling captured both languages at a maximized 1280×650 client size, 1100×640 and 1800×1000. The requested 1366×768 native resize was constrained by the current monitor to 1282×700, and the offscreen checks cover the requested dimensions. The player reached actual Playing and Paused states for both original and result. Manual edits and undo worked, and reference file bytes stayed unchanged. Captures are under `ui-preview/implemented/reference-comparison` in the parent workspace.
- Direct popup visibility could not be verified in the native automation session. Both a standard Qt combo and the custom settings combo remained hidden in that session. Computer Use could access the user's existing app window but could not locate the newly launched QA window, so no input was sent to that existing window. Opening and selecting the new option by mouse remains a human check, along with listening to real speech/recitation for clarity, naturalness and room sound. Numeric checks and synthetic fixtures do not establish perceptual quality.
- Decay-based space estimation is approximate. When clear tails are unavailable, added space is off and the review explains manual adjustment. The current engine cannot remove existing room reverb or repair recorded clipping. Calculation requires at least one second per input and enough audible content. The current in-memory processing limit still applies to long recordings.

Implementation touches `src/jabal/reference.py`, `src/jabal/ui_reference.py`, `src/jabal/main.py`, `src/jabal/ui_build.py`, `src/jabal/ui_theme.py`, `src/jabal/ui_ai.py`, `src/jabal/ui_settings.py`, `src/jabal/core.py`, `tests/test_reference.py` and `tests/test_ui.py`. The README, architecture notes, changelog and remaining human-review item describe the feature. Testing used the source checkout. Release packaging remains deferred to the user's release stage.

## Unreleased guided studio — 15 November 2026

- `pytest -q`: 10 passed. The revised journey covers explicit analysis and enhancement, the AI handoff, a flat or adjusted equalizer, source compatibility with older profiles, WAV/FLAC/MP3 export, and Arabic/English HTML reports. Audio-only export produced no report.
- On Windows at 200% scaling, tested a synthetic recording through the application in Arabic and English at a maximized 1280×650 client size. Play, Pause, Stop, and the seek bar kept their geometry across 24 real playback state transitions. Copying the analysis via the keyboard matched the actual clipboard, and Save original recording produced a byte-for-byte copy of a test WAV.
- Captured the actual main workspace, the open settings menu, the aligned calibration controls, the equalizer, App settings, and the export stage. Offscreen Qt layout checks also ran at 1240×690, 1366×768, and 1800×1000.
- A private windowed PyInstaller QA build opened on Windows. Native UI checks imported M4A, analyzed it, and opened and reopened AI calibration with an M4A reference. Win32 polling detected bundled FFmpeg processes during M4A decoding and did not detect a visible Console window. This build was used for verification, outside the release output.
- Beginner feedback, subjective listening, microphone hardware coverage, and an actual screen-reader pass are pending. No new release or installer was issued.

## 0.4.2 AI dialog simplification

- Removed the Open ChatGPT button and its browser-opening code from the AI calibration dialog.
- Visual capture in Arabic and English found no clipped controls or layout collisions after the change. `pytest -q`: 9 passed.
- Built the portable 0.4.2 folder and confirmed its executable remains running through startup; no installer was built.

## 0.4.1 live-window correction

- Observed the portable 0.4.0 app on the user's Windows desktop at 1242×720. Text and controls collided because card contents were squeezed; native spin-box arrows hid numeric values. Inspected AI calibration live with the user's raw recording and selected reference; its analysis JSON field had collapsed to one line.
- Reworked the main layout for short windows, removed numeric stepper arrows, made the numeric edit visible in both language directions, and moved full analysis JSON to a dedicated viewer in the AI workflow.
- Offscreen visual capture used the bundled Noto Sans Arabic font at 1240×690, 1366×768, and 1800×1000. Automated checks found no button text overflow, field protrusion, or collisions among card controls. Nine tests passed, including the offline import-to-export journey.
- Built and smoke-tested the portable 0.4.1 executable; no installer was built.

## 0.4.0 approved Widgets redesign

- Reviewed actual application captures in Arabic RTL and English at 1366×768 and 1800×1000, with a loaded and processed recording. The main screen, AI calibration, and advanced settings show no clipped text or protruding input fields.
- A Qt geometry regression checks visible button text width (including icon allowance) and field bounds. It passed in empty and loaded main states, both sizes, English, and the AI dialog.
- The offline journey passed: import, analyze, enhance, add reference, generate/copy AI data, validate/apply JSON settings, enhance again, export WAV and report, and switch language. `pytest -q`: 9 passed.
- WAV, FLAC, and MP3 codec paths and DSP regressions remain covered by the existing core tests. Microphone hardware diversity and subjective listening remain for user testing.
- A portable PyInstaller folder was built at `dist/JABAL-Studio-0.4.0`. Its executable stayed running through the startup smoke check, and the conflicting `icuuc.dll` was absent. No installer was built.

## 0.3.1 guided interface

- The studio now presents six numbered steps on one screen. Offscreen visual inspection at 1366×768 found the analysis panel fully above the footer and the eight sliders 320 pixels wide; at 2480×1330 the work area was capped at 1900 pixels and sliders were 552 pixels wide.
- Numeric boxes are linked to the sliders and use 0–100 validation. The UI test checks a precise value change and mouse-wheel safety.
- AI calibration visually presents the original and reference file names and three stages for copy, external analysis, paste, review, and apply.
- Nine automated tests pass. Direct listening and a human usability review remain for the user's next testing session.

## 0.3.0 interface and AI workflow

- Nine automated tests pass. The Qt journey now covers selecting a reference, generating and copying the AI calibration JSON, pasting a valid settings response, applying it, and preserving the reference choice across a language switch.
- Offscreen visual inspection at 1366×768 confirmed the three regions, transport controls, analysis, and footer fit without a main-window scroll.
- The portable PyInstaller executable built successfully and remained running after launch from its distribution folder. An automated startup check did not inspect the visible window contents on this run; manual review of the packaged UI is still useful.
- Inno Setup compiled the 0.3.0 installer. A test install under the project directory returned exit code 0 and placed the executable; uninstallation returned exit code 0 and removed it. The user will continue using the portable folder while testing.

## 0.2.0 audio tuning

- A user-supplied 46.83-second raw recitation measured about -42.2 dBFS RMS, -23.8 dBFS peak, and effectively dual-mono channels. The provided produced reference measured about -18.0 dBFS RMS and had substantial stereo width. The old 20 dB gain cap and fixed compressor threshold explained why the quiet raw file remained underprocessed.
- With the tuned Quran defaults, the processed recitation measured -17.6 dBFS RMS and -1.5 dBFS peak, with no clipped samples. The measured stereo side-to-mid ratio was approximately 0.40, close to the reference sample's 0.39. These are production measurements; they do not prove perceptual or vocal identity similarity.
- One lossless FLAC trial, one JSON report, and one importable settings JSON were created outside the repository. The source and copyrighted reference recordings were not changed or copied into the repository.
- Nine automated tests pass, including a quiet-input loudness regression and a stereo-room-tail test. Direct human listening remains outstanding.
- Offscreen visual review at 1240×850 and 1366×768 confirmed the main studio's input, controls, analysis, and export areas are visible together without a page scroll. A UI regression test confirms no `QScrollArea`, checks that the analysis panel stays above the footer at 1366×768, and verifies that a wheel event does not change a processing slider.
- The 0.2.0 standalone executable and project-local installer test both opened the Arabic main window. The installer returned exit code 0; its uninstaller returned exit code 0 and removed the test installation. The conflicting ICU DLL was absent.

## 0.1.1 startup correction

The 0.1.0 frozen executable failed at `PySide6.QtCore` import. Its bundle contained `icuuc.dll` from an unrelated Poppler installation on the build machine. The Windows ICU DLL provides the symbols Qt expects. The build script now restricts `PATH` during PyInstaller analysis and fails if a same-named ICU DLL is bundled. After rebuilding, the frozen app's actual Arabic main window title was observed, rather than merely checking that its process remained alive. The 0.1.0 installer should not be used.

The 0.1.1 installer was compiled and tested on this Windows 11 host. It installed per-user into a project-local test directory with exit code 0. The installed bundle did not contain the conflicting ICU DLL. Its app process displayed the Arabic main window title, and uninstallation returned exit code 0 and removed the executable.

## Passed on this Windows 11 host

- `pytest -q`: 7 passed. Covers WAV decoding, measurements, report generation, every main slider changing DSP output, oversampled peak ceiling, WAV/FLAC/MP3 export and reimport, settings validation, reference/profile persistence, reference mismatch handling, calibration JSON validation, and invalid input.
- Offscreen Qt journey: imported a synthetic WAV, analyzed it, enhanced it, exported audio and JSON report, and switched between Arabic RTL and English LTR.
- Visual inspection: the initial Qt environment lacked Arabic glyphs; bundling Noto Sans Arabic restored readable Arabic text.
- Live microphone smoke: selected the detected Realtek microphone, recorded about 1.2 seconds to local PCM WAV, verified nonempty output, and removed the test recording. The actual captured content was not examined or distributed.
- PyInstaller bundled executable displayed the Arabic main window. Bundled Noto Sans Arabic and FFmpeg files were found.
- Inno Setup 7.1.1 compiled the 0.1.1 installer. A per-user installation to a project-local test directory returned exit code 0. The installed app launched; uninstallation returned exit code 0 and removed the app executable.

## Not fully verified

- A clean Windows 11 virtual machine with no development tools was not available. The installer was tested on the development host.
- Listening quality, long recordings, accessibility, device diversity, and a full manual UI control sweep require human QA.
- The installer is unsigned. SmartScreen behavior and public GitHub release delivery were not tested.
- Public redistribution requires the corresponding GPLv3 FFmpeg source and full third-party notices to be published with the installer, plus a final Qt LGPL compliance review. The app and installer are build artifacts, not a certified public release.
