"""User-local reference and profile persistence."""
from __future__ import annotations

import json
import os
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .ai_prompt import calibration_instruction
from .core import ENGINE_VERSION, MODES, Settings, SettingsValidationError, settings_schema


def data_dir() -> Path:
    root = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    path = Path(root) / "JABAL Studio"
    path.mkdir(parents=True, exist_ok=True)
    return path


class Store:
    def __init__(self, root: Path | None = None):
        self.root = root or data_dir()
        self.root.mkdir(parents=True, exist_ok=True)

    def _read(self, name: str) -> list:
        path = self.root / name
        if not path.exists():
            return []
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError(f"Invalid {name}")
        return data

    def _write(self, name: str, records: list) -> None:
        path = self.root / name
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    def references(self) -> list[dict]:
        return self._read("references.json")

    def add_reference(self, path: str, name: str, mode: str) -> dict:
        if mode not in MODES or not Path(path).is_file():
            raise ValueError("Invalid reference path or mode")
        item = {"id": uuid.uuid4().hex, "path": str(Path(path).resolve()), "name": name.strip() or Path(path).stem, "mode": mode}
        records = self.references()
        records.append(item)
        self._write("references.json", records)
        return item

    def update_reference(self, ref_id: str, *, name: str | None = None, mode: str | None = None) -> None:
        records = self.references()
        item = next((r for r in records if r["id"] == ref_id), None)
        if item is None:
            raise KeyError(ref_id)
        if name is not None:
            item["name"] = name.strip() or item["name"]
        if mode is not None:
            if mode not in MODES:
                raise ValueError("Unknown mode")
            item["mode"] = mode
        self._write("references.json", records)

    def remove_reference(self, ref_id: str) -> None:
        self._write("references.json", [r for r in self.references() if r["id"] != ref_id])

    def profiles(self) -> list[dict]:
        return self._read("profiles.json")

    def save_profile(self, name: str, settings: Settings, references: list[str] | None = None, notes: str = "", profile_id: str | None = None) -> dict:
        Settings.from_dict(asdict(settings))
        records = self.profiles()
        existing = next((p for p in records if p["id"] == profile_id), None)
        now = datetime.now(timezone.utc).isoformat()
        item = {"id": profile_id or uuid.uuid4().hex, "name": name.strip() or "Untitled",
                "mode": settings.mode, "references": references or [], "settings": asdict(settings),
                "notes": notes, "engine_version": ENGINE_VERSION,
                "created_at": existing["created_at"] if existing else now, "modified_at": now}
        if existing:
            records[records.index(existing)] = item
        else:
            records.append(item)
        self._write("profiles.json", records)
        return item

    def delete_profile(self, profile_id: str) -> None:
        self._write("profiles.json", [p for p in self.profiles() if p["id"] != profile_id])


def calibration_package(metrics: dict, reference_metrics: list[dict], settings: Settings, *, language: str = "en") -> dict:
    if not reference_metrics:
        raise ValueError("A reference analysis is required for AI calibration")
    reference = reference_metrics[0]
    comparison = {
        "rms_difference_db": round(metrics["rms_dbfs"] - reference["rms_dbfs"], 1),
        "peak_difference_db": round(metrics["peak_dbfs"] - reference["peak_dbfs"], 1),
        "low_frequency_fraction_difference": round(metrics["low_frequency_fraction"] - reference["low_frequency_fraction"], 3),
        "presence_band_fraction_difference": round(metrics["presence_band_fraction"] - reference["presence_band_fraction"], 3),
    }
    return {"schema_version": 2, "language": language, "source_measurements": metrics,
            "reference_measurements": reference_metrics, "current_settings": asdict(settings),
            "comparison": comparison,
            "measurement_note": ("قياسات RMS dBFS وتقديرات للمقاطع الهادئة في الأصل والمرجع. يبقى الصوت على الجهاز."
                                 if language == "ar" else
                                 "RMS dBFS and quiet-passage estimates for the original and reference. Audio stays local."),
            "instruction": calibration_instruction(language),
            "settings_schema": settings_schema(),
            "response_example": {"settings": asdict(settings)}}


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SettingsValidationError(key, "duplicate", f"Duplicate JSON field {key}")
        result[key] = value
    return result


def _reject_constant(value):
    raise SettingsValidationError("response", "number", f"JSON cannot contain {value}")


def _response_object(text: str):
    decoder = json.JSONDecoder(object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    text = text.strip().lstrip("\ufeff")
    try:
        return decoder.decode(text)
    except json.JSONDecodeError:
        pass
    # Decode whole containers and skip their interiors. This prevents selecting
    # a nested settings object from an invalid wrapper or choosing one of several
    # proposals. Braces inside JSON strings are handled by the standard decoder.
    objects = []
    position = 0
    while position < len(text):
        starts = [index for index in (text.find("{", position), text.find("[", position)) if index >= 0]
        if not starts:
            break
        start = min(starts)
        if text[start] == "[":
            closing = text.find("]", start + 1)
            opening = text.find("{", start + 1)
            # A numeric list or bracketed prose can be part of the explanation.
            # Arrays containing objects must still be decoded as whole wrappers.
            if closing >= 0 and (opening < 0 or closing < opening):
                position = closing + 1
                continue
        try:
            value, position = decoder.raw_decode(text, start)
        except json.JSONDecodeError as exc:
            raise SettingsValidationError("response", "json", "Could not read JSON",
                                          line=exc.lineno, column=exc.colno) from exc
        objects.append(value)
    if len(objects) != 1:
        reason = "multiple" if objects else "json"
        raise SettingsValidationError("response", reason, "Paste exactly one complete settings JSON object")
    return objects[0]


def parse_ai_settings(text: str) -> Settings:
    try:
        data = _response_object(text)
    except RecursionError as exc:
        raise SettingsValidationError("response", "json", "JSON nesting is too deep") from exc
    if not isinstance(data, dict) or set(data) != {"settings"}:
        raise SettingsValidationError("response", "wrapper", "AI response must contain exactly one 'settings' object")
    settings = Settings.from_dict(data["settings"])
    missing = [key for key in Settings.__dataclass_fields__ if key not in data["settings"]]
    if missing:
        raise SettingsValidationError("settings", "missing", "The AI reply must contain all settings", fields=missing)
    return settings


def import_ai_settings(path: str | Path) -> Settings:
    return parse_ai_settings(Path(path).read_text(encoding="utf-8"))
