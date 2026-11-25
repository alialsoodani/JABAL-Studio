import json
from dataclasses import asdict, replace

import pytest

from jabal.core import DEFAULTS, EQ_FREQUENCIES, Settings, SettingsValidationError, settings_schema
from jabal.storage import calibration_package, import_ai_settings, parse_ai_settings
from jabal.ui_ai import ai_error_message


@pytest.mark.parametrize("language", ("ar", "en"))
def test_localized_conversation_contract_and_current_snapshot(language):
    metrics = {"rms_dbfs": -30, "peak_dbfs": -5, "low_frequency_fraction": .1, "presence_band_fraction": .3}
    current = replace(DEFAULTS["quran"], warmth=61, eq_db=(0, -1, 2, 0, 0, 0))
    package = calibration_package(metrics, [metrics], current, language=language)
    assert package["language"] == language and package["current_settings"] == asdict(current)
    assert package["response_example"] == {"settings": asdict(current)}
    schema = package["settings_schema"]
    assert set(schema["required"]) == set(asdict(current)) == set(schema["properties"])
    assert schema["properties"]["eq_db"]["items"] == {"type": "integer", "minimum": -12, "maximum": 12}
    assert schema["properties"]["eq_db"]["minItems"] == schema["properties"]["eq_db"]["maxItems"] == 6
    prompt = package["instruction"]
    if language == "ar":
        assert "هل تريد إجراء تعديلات إضافية" in prompt and "انتظر إجابتي" in prompt
        assert "سؤالًا توضيحيًا" in prompt and "لم تسمع التسجيلين" in prompt
        assert "فصل الأصوات والموسيقى" in prompt and "نسخ حزمة محدثة" in prompt
        assert "بعد تأكيدي" in prompt and "مقارنة مرجعية جديدة" in prompt
    else:
        assert "Use English" in prompt and "Wait for my answer" in prompt
        assert "clarifying question" in prompt and "have not heard either recording" in prompt
        assert "separate voices and music" in prompt and "updated package" in prompt
        assert "after I confirm" in prompt and "new reference comparison" in prompt
    assert "3.5" in prompt and "3.0" in prompt and "current_settings" in prompt
    assert "NaN" in prompt and "Infinity" in prompt
    # The contract and validator agree at all numeric boundaries.
    for key, rule in schema["properties"].items():
        if rule["type"] in ("integer", "number") and "minimum" in rule:
            for boundary in (rule["minimum"], rule["maximum"]):
                payload = asdict(current) | {key: boundary}
                assert getattr(parse_ai_settings(json.dumps({"settings": payload})), key) == boundary
    schema["properties"]["eq_db"]["items"]["maximum"] = 100
    with pytest.raises(SettingsValidationError):
        Settings.from_dict({"eq_db": [13, 0, 0, 0, 0, 0]})


@pytest.mark.parametrize("prefix,suffix", (("", ""), ("```json\n", "\n```"),
                                         ("رفعت الدفء قليلًا.\n```json\n", "\n```\nراجع النتيجة بالاستماع."),
                                         ("A conservative adjustment follows.\n", "\nListen and compare."),
                                         ("المعادل السابق [0, 0, 0, 0, 0, 0].\n", ""),
                                         ("[ملاحظة] اقتراح بعد الاستماع.\n", ""),
                                         ("\ufeff", "")))
def test_explanation_with_one_complete_json_is_imported(prefix, suffix, tmp_path):
    proposed = replace(DEFAULTS["speech"], warmth=55, compressor_ratio=1.5, limiter_db=-1.7)
    text = prefix + json.dumps({"settings": asdict(proposed)}) + suffix
    assert parse_ai_settings(text) == proposed
    path = tmp_path / "reply.json"
    path.write_text(text, encoding="utf-8")
    assert import_ai_settings(path) == proposed


@pytest.mark.parametrize("value", (3.5, 3.0, "3", True, -13, 13))
@pytest.mark.parametrize("language", ("ar", "en"))
def test_equalizer_error_identifies_band_and_preserves_invalid_value(value, language):
    payload = asdict(DEFAULTS["quran"])
    payload["eq_db"] = [0, 0, value, 0, 0, 0]
    with pytest.raises(SettingsValidationError) as failure:
        parse_ai_settings(json.dumps({"settings": payload}))
    assert failure.value.field == "eq_db[2]" and failure.value.details["value"] == value
    message = ai_error_message(failure.value, language)
    assert "eq_db[2]" in message and str(EQ_FREQUENCIES[2]) in message
    if language == "ar":
        assert "عددًا صحيحًا" in message or "عدد صحيح" in message
    else:
        assert "integer" in message
    assert payload["eq_db"][2] == value


@pytest.mark.parametrize("field", tuple(Settings.__dataclass_fields__))
def test_ai_reply_requires_every_field_but_legacy_profile_loading_keeps_defaults(field):
    payload = asdict(DEFAULTS["quran"])
    payload.pop(field)
    with pytest.raises(SettingsValidationError) as failure:
        parse_ai_settings(json.dumps({"settings": payload}))
    assert failure.value.reason == "missing" and field in failure.value.details["fields"]
    assert isinstance(Settings.from_dict(payload), Settings)


def test_ambiguous_invalid_and_duplicate_replies_are_blocked():
    reply = json.dumps({"settings": asdict(DEFAULTS["quran"])})
    for text in (reply + "\n" + reply, "Here are two versions\n" + reply + "\n" + reply):
        with pytest.raises(SettingsValidationError) as failure:
            parse_ai_settings(text)
        assert failure.value.reason == "multiple"
    duplicate = reply.replace('"warmth": 70', '"warmth": 70, "warmth": 60')
    with pytest.raises(SettingsValidationError) as failure:
        parse_ai_settings(duplicate)
    assert failure.value.reason == "duplicate"
    for text in ("[" + reply + "]", '{"answer":' + reply + "}", reply[:-1],
                 "A wrapped array follows\n[" + reply + "]",
                 reply.replace('"warmth": 70', '"warmth": NaN'),
                 reply.replace('"warmth": 70', '"warmth": Infinity'),
                 reply.replace('"warmth": 70', '"warmth": true'),
                 reply.replace('"warmth": 70', '"warmth": 3.5'),
                 '{"settings":{"unknown":5}}'):
        with pytest.raises(ValueError):
            parse_ai_settings(text)


def test_representative_adjustment_followup_and_unsupported_request_replies():
    # Representative external replies exercise import and round trips. They do
    # not establish how a live external model will follow the copied prompt.
    baseline = DEFAULTS["quran"]
    first = replace(baseline, warmth=76, noise_reduction=18)
    imported = parse_ai_settings("زِدت الدفء وخففت الضوضاء.\n```json\n" +
                                 json.dumps({"settings": asdict(first)}) + "\n```")
    followup = replace(imported, warmth=73)
    imported_again = parse_ai_settings("Reduced warmth after your listening feedback.\n" +
                                       json.dumps({"settings": asdict(followup)}))
    assert imported_again.noise_reduction == first.noise_reduction
    assert imported_again.warmth == 73
    unsupported = "The available controls cannot clone a speaker. These are your current settings.\n"
    assert parse_ai_settings(unsupported + json.dumps({"settings": asdict(imported_again)})) == imported_again
