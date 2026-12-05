# Romanian UI (issue #6, done, confirmed in game)

The `eng_us` language is overwritten with Romanian (no new language slot); commentary stays English.

## Files and commands
- Source: `db/LanguageStrings.txt` (UTF-16LE, `sourcetext, hashid, stringid`). Never change `hashid` or `stringid`.
- `scripts/ro_translate.py prepare | validate [n] [-v] | merge`: batches in `db/translation_ro/in` and `out`, result
  `db/LanguageStrings.ro.txt`. `prepare` refuses when `out/` is not empty (ids would shift).
- `db/translation_ro/INSTRUCTIONS.md` (rules and glossary), `overrides.json` (stringid to text, applied by `merge`).
- `scripts/translation/ro_translate_run.py` (agyp, pauses on quota) and `ro_translate_opencode.py` (free models;
  `deepseek-v4.1-flash-free` was the best).
- `scripts/ro_import.py` makes `Liga1Orange.ro.test.fbproject`; `import_team.py` applies the same at its end (`--no-ro` keeps
  English).

## Validator rules
Same tokens in the same order (`<TeamName>`, `<PlayerName>`, `%1`, `{C:NAME}`, `{0.11-5.06}`, literal `\n`), outer quotes
kept, no real tab or newline, no space inside `<>`, only cedilla letters (`ş ţ`, never `ș ț`), club names left literal (never
translated word by word). Name tables and licence texts are not translated.

## Language menu
Flag: `data/ui/artAssets/languageSelectFlags/ls14.big` (12 frames of 512x512 DXT5); the user recoloured the French frames by
hand (`assets/language_flags/france/`). Labels `LanguageSelect_eng` and `OSDK_LANG_EN` are "Română"; spoken and commentary
language labels stay "Engleză".
