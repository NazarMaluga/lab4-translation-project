from pathlib import Path
from deep_translator import GoogleTranslator
from langdetect import detect, DetectorFactory, LangDetectException

DetectorFactory.seed = 0

LANG_MAP = {
    "uk": "ukrainian",
    "en": "english",
    "de": "german",
    "fr": "french",
    "es": "spanish",
    "pl": "polish",
    "it": "italian",
    "pt": "portuguese",
    "ru": "russian",
    "ja": "japanese",
    "zh-cn": "chinese (simplified)",
}

NAME_TO_CODE = {v: k for k, v in LANG_MAP.items()}


def _normalize_lang(value: str) -> str:
    if not value:
        return ""
    value = value.strip().lower()
    if value == "auto":
        return "auto"
    if value in LANG_MAP:
        return value
    if value in NAME_TO_CODE:
        return NAME_TO_CODE[value]
    return ""


def _lang_name(code: str) -> str:
    return LANG_MAP.get((code or "").lower(), code)


async def TransLate(text: str, scr: str, dest: str) -> str:
    try:
        if not text.strip():
            return "Error: empty text"

        dest_code = _normalize_lang(dest)
        if not dest_code or dest_code == "auto":
            return f"Error: unsupported destination language -> {dest}"

        source = _normalize_lang(scr)
        if source == "auto":
            source = "auto"
        elif not source:
            return f"Error: unsupported source language -> {scr}"

        result = GoogleTranslator(source=source, target=dest_code).translate(text)
        return result
    except Exception as e:
        return f"Error: {e}"


async def LangDetect(text: str, set: str = "all") -> str:
    try:
        if not text.strip():
            return "Error: empty text"

        code = detect(text)
        lang_name = _lang_name(code)

        mode = (set or "all").lower()
        if mode == "lang":
            return lang_name
        if mode == "confidence":
            return "confidence is not provided by langdetect"
        return f"Language: {lang_name}\nConfidence: not available"
    except LangDetectException as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error: {e}"


def CodeLang(lang: str) -> str:
    try:
        value = (lang or "").strip().lower()
        if not value:
            return "Error: empty language value"

        if value in LANG_MAP:
            return LANG_MAP[value]
        if value in NAME_TO_CODE:
            return NAME_TO_CODE[value]

        return f"Error: unsupported language -> {lang}"
    except Exception as e:
        return f"Error: {e}"


async def LanguageList(out: str = "screen", text: str = "") -> str:
    try:
        rows = []
        for code, name in sorted(LANG_MAP.items(), key=lambda x: x[1]):
            translated = ""
            if text:
                translated = await TransLate(text, "auto", code)
            rows.append((name, code, translated))

        name_w = max(len("Language"), max(len(r[0]) for r in rows))
        code_w = max(len("Code"), max(len(r[1]) for r in rows))

        lines = []
        if text:
            header = f"{'Language':<{name_w}}  {'Code':<{code_w}}  Translation"
            sep = f"{'-' * name_w}  {'-' * code_w}  {'-' * 20}"
        else:
            header = f"{'Language':<{name_w}}  {'Code':<{code_w}}"
            sep = f"{'-' * name_w}  {'-' * code_w}"

        lines.extend([header, sep])

        for name, code, translated in rows:
            if text:
                lines.append(f"{name:<{name_w}}  {code:<{code_w}}  {translated}")
            else:
                lines.append(f"{name:<{name_w}}  {code:<{code_w}}")

        content = "\n".join(lines)

        if (out or "screen").lower() == "file":
            Path("language_list_deep.txt").write_text(content, encoding="utf-8")
        else:
            print(content)

        return "Ok"
    except Exception as e:
        return f"Error: {e}"