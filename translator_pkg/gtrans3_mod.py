import sys
import inspect
from pathlib import Path
from googletrans import Translator
from googletrans.constants import LANGUAGES


def _normalize_lang(value: str) -> str:
    if not value:
        return ""
    value = value.strip().lower()
    if value == "auto":
        return "auto"
    if value in LANGUAGES:
        return value
    for code, name in LANGUAGES.items():
        if name.lower() == value:
            return code
    return ""


def _lang_name(code: str) -> str:
    code = (code or "").lower()
    return LANGUAGES.get(code, code)


def _version_error() -> str | None:
    if sys.version_info >= (3, 13):
        return "Error: googletrans 3.1.0a0 requires Python 3.12 or lower"
    return None


async def _resolve_maybe_awaitable(value):
    if inspect.isawaitable(value):
        return await value
    return value


async def TransLate(text: str, scr: str, dest: str) -> str:
    try:
        version_error = _version_error()
        if version_error:
            return version_error

        if not text.strip():
            return "Error: empty text"

        src_code = _normalize_lang(scr)
        dest_code = _normalize_lang(dest)

        if scr != "auto" and not src_code:
            return f"Error: unsupported source language -> {scr}"
        if not dest_code:
            return f"Error: unsupported destination language -> {dest}"

        translator = Translator()
        raw_result = translator.translate(
            text,
            src=src_code or "auto",
            dest=dest_code
        )
        result = await _resolve_maybe_awaitable(raw_result)
        return result.text
    except Exception as e:
        return f"Error: {e}"


async def LangDetect(text: str, set: str = "all") -> str:
    try:
        version_error = _version_error()
        if version_error:
            return version_error

        if not text.strip():
            return "Error: empty text"

        translator = Translator()
        raw_result = translator.detect(text)
        result = await _resolve_maybe_awaitable(raw_result)

        lang_name = _lang_name(result.lang)
        confidence = getattr(result, "confidence", None)
        confidence_str = f"{confidence}" if confidence is not None else "unknown"

        mode = (set or "all").lower()
        if mode == "lang":
            return lang_name
        if mode == "confidence":
            return confidence_str
        return f"Language: {lang_name}\nConfidence: {confidence_str}"
    except Exception as e:
        return f"Error: {e}"


def CodeLang(lang: str) -> str:
    try:
        version_error = _version_error()
        if version_error:
            return version_error

        value = (lang or "").strip().lower()
        if not value:
            return "Error: empty language value"

        if value in LANGUAGES:
            return LANGUAGES[value]

        for code, name in LANGUAGES.items():
            if name.lower() == value:
                return code

        return f"Error: unsupported language -> {lang}"
    except Exception as e:
        return f"Error: {e}"


async def LanguageList(out: str = "screen", text: str = "") -> str:
    try:
        version_error = _version_error()
        if version_error:
            return version_error

        rows = []

        for code, name in sorted(LANGUAGES.items(), key=lambda x: x[1]):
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
            Path("language_list_gtrans3.txt").write_text(content, encoding="utf-8")
        else:
            print(content)

        return "Ok"
    except Exception as e:
        return f"Error: {e}"