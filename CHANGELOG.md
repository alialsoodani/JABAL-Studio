# Changelog

## Unreleased

- Added the owner's Google HTML verification file to the website's explicit public output, preserving its filename and contents for Search Console ownership verification. No desktop application or installer changes.
- Added a static Arabic/English GitHub Pages project website with download links, product screenshots, workflow, privacy and processing limits. Added canonical/alternate-language metadata, a sitemap, checked public-only output, and a scoped deployment workflow. Documented the owner's Search Console verification step; search indexing and ranking remain controlled by search engines. Application and published installer bytes are unchanged.

## 0.6.0 Beta — 26 November 2026

- Published GitHub prerelease `v0.6.0` with the self-contained Windows x64 installer, two checksum files, dependency source/notice archive and download manifest. Verified anonymous downloads and exact installer identity, plus all 65 tagged source files. Windows CI passed 70 tests and built the application/installer. Stable 0.5.0 remains available.

- Added optional local background audio after voice enhancement: four original MIT-licensed compositions, local import, explicit preview/apply/cancel/remove, one strength control and reset. Backgrounds start at the beginning, loop with crossfades when shorter, and stay within the recording duration without intro/outro.
- Added voice-priority automatic ducking with lookahead, short-pause hold and gradual return, adapting balance and timing for poetry, lectures, podcasts and audiobooks. Quran mode is excluded at UI, mixing and output boundaries. Speech-only enhancement and AI/reference settings retain their existing processing.
- Kept background choice per recording, recalculated its mix after voice edits, and extended reference undo to restore the exact prior mixture. Export saves one approved result; the optional report separates voice enhancement from final mix measurements. Added isolated temporary previews and deferred Windows decoder cleanup.
- Added bilingual beta setup information, bundled-library notices, current screenshots and release/download documentation. Background balance and listening quality remain experimental pending review on real recordings.

## 0.5.0 — 26 November 2026

- Published the self-contained Windows x64 installer in GitHub release `v0.5.0`, with a direct anonymous download, SHA-256 sidecar and a third-party license/source archive. Downloaded all 97,984,844 installer bytes without authentication and verified identity with the installer tested locally. Python, the Arabic font, runtime libraries and audio tools are included.

- Published the project source and documentation at `alialsoodani/JABAL-Studio` with MIT licensing, contribution/reporting links and repository topics. Verified anonymous source ZIP download and matching Git file objects. Windows CI passed all 57 tests and built the application and installer; automatic CI artifact upload remains disabled by default.

- Added bilingual public-project documentation, synthetic-data screenshots, privacy and contributor guidance, issue/PR templates, release notes and a GitHub publishing guide. Added source archives for FFmpeg 9.0.2/9.0.1, PySide/shiboken 6.12.0 and libsndfile 1.2.2 to the third-party archive, plus the upstream Qt source location, runtime notices and build flags. Further upstream static-dependency provenance remains a maintainer task. Application and audio behavior were unchanged by publication.

- Packaged the guided studio and reference/AI workflows in a versioned Windows 11 x64 installer with Arabic/English setup, optional desktop shortcut, version metadata, runtime notices, and SHA-256 checksum.
- Added copy-time Arabic/English conversational AI instructions, shared settings bounds, supported-change examples and follow-up resynchronization guidance. AI replies can include explanation around one complete JSON proposal. Missing/duplicate fields and ambiguous proposals are rejected, with localized value/band diagnostics for invalid equalizer gains.
- Fixed AI Apply settings becoming disabled when leaving the changes tab. A valid reply can be applied independently of optional analysis saving. Clarified analysis export and reusable saved-settings labels in Arabic and English.
- Added local Reference comparison enhancement as a settings type, including conditional reference selection, bounded source/reference calibration with room estimation, on-demand changes and limitations, editable results, and undo restoring the previous settings and audio together.
- Added the guided Arabic RTL and English recording workflow, with separate analysis, enhancement, comparison, and export stages, and a Save original recording action for microphone WAVs.
- Added six vertical equalizer bands under Advanced tuning (002). Zero gain preserves the existing processing path, and older profiles still load.
- Added optional Arabic or English HTML export reports with before-and-after measurements (003), and a shared, persistent export folder in the export stage and App settings.
- Fixed Play/Pause and recording button dimensions across their state changes (004).
- Added temporary, localized clipboard feedback inside AI calibration (005). Aligned the recording, reference picker, and add-reference action.
- Added direct clipboard paste and separate full-width measurement and settings comparison tables in AI calibration. Corrected slider fill for Arabic right-to-left controls.
- Added an in-dialog analysis action when opening calibration with an unanalyzed recording. The copy action appears when the measurements are ready.
- Kept the AI reply editor visible with a localized context menu and a Paste reply button. Added the JABAL Studio icon for the Windows taskbar and packaging.
- Added a steady recording indicator and elapsed timer beside the recording button, with an inline notice if capture stops unexpectedly.
- Fixed microphone startup on PySide6 versions that expose separate legacy and QtAudio status enums.
- Kept Windows FFmpeg decode and encode subprocesses windowless, and moved the full calibration data viewer into the calibration dialog (006).
- Added bilingual calibration instructions, on-demand reference and privacy guidance, and sound control help. Expanded the Arabic user guide with a recitation example.

## 0.4.2 — 14 November 2026

- Removed the Open ChatGPT button from the AI calibration dialog. Users can copy the analysis and paste it into their preferred AI tool manually.

## 0.4.1 — 14 November 2026

- Corrected the live 1242×720 Windows layout: compact hints at short heights, reduced card and button spacing, and removed collisions between playback controls and seek bar.
- Replaced spinner arrows with legible 0–100 numeric fields next to all eight sound controls, including after switching to English.
- Simplified AI calibration's first stage: copy and save analysis data, or open the full JSON in a separate viewer. The paste and review areas have more room.
- Added geometry checks for colliding controls at 1240×690 and larger sizes.

## 0.4.0 — 14 November 2026

- Implemented the approved PySide6 Widgets design with Arabic RTL and English layouts on one main screen.
- Made the five-stage workflow explicit and kept source waveform, analysis, eight precise sound controls, AI reference, comparison, and export visible.
- Moved advanced profiles, microphone settings, and reference management into a tabbed settings dialog.
- Rebuilt AI calibration as three clear stages: compare and copy data, paste settings JSON, review and apply.
- Added regression checks for button text and input fields staying within the window at 1366×768 and 1800×1000.
- Built a portable folder app for continued testing; installer packaging is deferred.

## 0.3.1 — 14 November 2026

- Reordered the single-screen studio into numbered steps: import, analyze, shape, enhance, listen, export.
- Widened every sound control and added a precise 0–100 number box; mouse wheel cannot change either control accidentally.
- Moved recording analysis into view beside the source recording.
- Added clear, original transport and tool icons in JABAL Studio colors, inspired by familiar audio-editor controls.
- Organized AI calibration into three stages, showing both required files and the copy, paste, review, and apply actions.

## 0.3.0 — 14 November 2026

- Clarified the single-screen studio layout, saved-settings selector, reference selector, and playback controls.
- Added Play/Pause and separate Stop buttons, a playback clock, and an explanation of level matching.
- Added a dedicated AI calibration dialog: analyze one source and one reference, copy the JSON package, paste validated settings JSON, review changes, and apply settings.
- Kept audio and measurements local unless the user manually copies or saves the analysis.

## 0.2.0 — 14 November 2026

- Calibrated the Quran mode defaults against the supplied raw recitation and reference production characteristics.
- Added Dynamics and optional Room Space controls; made tone shaping ranges more audible.
- Replaced the fixed compressor threshold and 20 dB gain cap that left quiet recordings underprocessed.
- Added short-term peak control and retained an oversampled peak ceiling.
- Reorganized the studio into a single-screen three-column layout and blocked mouse-wheel changes on sliders.

## 0.1.1 — 14 November 2026

- Fixed Windows QtCore startup by isolating the build from unrelated DLLs on PATH.
- Added a build check that rejects an accidentally bundled ICU DLL.

## 0.1.0 — development

- Initial offline desktop application, spoken-word DSP, references, profiles, and assisted AI calibration.
- Windows packaging pipeline and installer script.
