# Contributing

نرحّب بإصلاح الأخطاء وتحسين النصوص والواجهة والمعالجة. افتح **Issue** لشرح المشكلة أو الاقتراح، ثم أرسل **Pull request** يوضّح ما تغيّر وكيف تحققت منه. استخدم تسجيلات اصطناعية أو مرخّصة للاختبارات، واحذف المعلومات الشخصية من الصور والتقارير. لا ترفق تسجيلات خاصة أو مفاتيح سرية أو مراجع صوتية لا تملك حق مشاركتها.

Bug fixes, clearer copy, interface improvements and audio work are welcome. For a substantial change, open an issue to agree on scope first. Use synthetic or appropriately licensed test audio and remove private information from screenshots and reports.

## Run from source

Install Git, Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/), then clone your fork and open PowerShell in its project folder:

```powershell
uv sync --extra dev --frozen --python 3.12
uv run jabal-studio
uv run pytest -q
```

Use `--frozen` to reproduce the committed dependency versions. Intentional dependency changes should update `pyproject.toml` and `uv.lock` together. The Windows release scripts are described in [README](README.md#developer-setup). Building the installer also requires Inno Setup and its `ISCC.exe` compiler on PATH, or at a location supported by `scripts/build-installer.ps1`.

## Before a pull request

- Explain the problem, resulting behavior and relevant checks. Run tests appropriate to the change; use the full suite for processing or workflow changes.
- Check interface changes in Arabic RTL and English LTR. Verify short and maximized windows, readable labels and stable control geometry. Include synthetic-data screenshots when helpful.
- Preserve source recordings and reference files. Do not add automatic uploads or alter the manual AI sharing workflow without an agreed design change.
- For DSP changes, describe expected changes to the output, measurements and listening checks. Passing numeric tests does not establish perceptual quality.
- Retain support for stored settings and the local reference workflow. Document any intentional schema or behavior change.
- Add a concise entry under **Unreleased** in `CHANGELOG.md`. Keep meaningful human checks in `docs/FUTURE_CHANGES_AR.md` until they are completed.

Changes that touch only documentation do not need audio tests. Check the instructions and links you changed.

## Project map

- `src/jabal/main.py`: application state, recording, playback and workflow.
- `src/jabal/ui_*.py`: PySide6 Widgets screens, text and theme.
- `src/jabal/core.py` and `reference.py`: audio processing, measurements and local comparison.
- `src/jabal/ai_prompt.py` and `storage.py`: manual AI handoff, validation and saved data.
- `tests/`: audio, validation and bilingual UI checks.
- `scripts/`, `installer/`: Windows build tooling.

See [architecture](docs/ARCHITECTURE.md), [settings schema](docs/PROFILE_SCHEMA.md) and [test report](docs/TEST_REPORT.md). Windows is the tested desktop target; other platforms need separate verification.

## License and releases

Contributions to project code are under the existing [MIT license](LICENSE). Dependencies retain their own terms. Review [third-party notices](docs/THIRD_PARTY.md) before distributing binaries. A green CI build verifies its checks; it does not certify licensing or real-world listening quality.

CI builds and tests changes. Downloadable installer artifacts are disabled by default and require a manual workflow run after the dependency-source arrangements have been completed. Public release notes should identify the exact source tag, installer, checksum, dependency sources and remaining limits.
