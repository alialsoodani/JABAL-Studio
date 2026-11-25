# Processing settings schema, version 1

The AI-assisted import accepts one UTF-8 JSON object with **exactly** one top-level key, `settings`. It can appear alone, in a JSON code block, or with surrounding explanatory text. All settings fields are required in AI replies. Multiple JSON objects, array wrappers, duplicate keys, unknown fields and invalid values are rejected. Numeric lists and bracketed notes in the explanation are permitted. Parsing uses Python's JSON decoder and executes no expressions, commands or code.

```json
{
  "settings": {
    "mode": "quran",
    "depth": 35,
    "warmth": 35,
    "clarity": 45,
    "noise_reduction": 20,
    "presence": 40,
    "dynamics": 50,
    "space": 0,
    "loudness": 55,
    "hum_hz": 0,
    "compressor_ratio": 1.8,
    "limiter_db": -1.5,
    "eq_db": [0, 0, 0, 0, 0, 0]
  }
}
```

`mode` is one of `quran`, `poetry`, `speech`, `podcast`, `audiobook`. The eight main controls are integers 0–100. `hum_hz` is 0, 50, or 60. `compressor_ratio` is 1–4. `limiter_db` is -6 to -0.5 dBFS. Fractions are accepted for the last two fields. Numeric strings, booleans and nonfinite values are rejected. Profiles saved by the application add name, mode, reference IDs, dates, notes, and engine version. The underlying profile loader retains default filling for older saved profiles, including profiles without `dynamics` and `space`.

`eq_db` contains six integer gains from −12 to +12 dB at 120, 350, 800, 2000, 4000, and 8000 Hz respectively. JSON values such as `3.5` and `3.0` are rejected with the band index and frequency. An AI reply must include this field. Older saved profiles that omit it load six zero gains. Bands at or above the source's Nyquist frequency are skipped.

The outgoing analysis package uses envelope version 2. It adds the copy-time interface language, localized conversation instructions and `settings_schema`, whose constraints are shared with `Settings.from_dict`. Its `current_settings` is a fresh snapshot at copy time. Source/reference measurements describe the original files. The response example includes every field. On each follow-up the external tool is instructed to confirm application and enhancement of the last JSON. Manual edits, new comparisons, loaded settings or changed recordings require a fresh package.

For tonal controls, 50 is approximately neutral. Zero disables the spectral noise mask and room space. Dynamics 0–100 scales the base compressor ratio by 0.6–1.4. Loudness 0–100 maps to a target RMS of -26 to -12 dBFS before peak protection. The limiter applies local peak control and checks the final oversampled ceiling.
