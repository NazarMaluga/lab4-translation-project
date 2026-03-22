import asyncio
import json
import os
import re

from translator_pkg.gtrans4_mod import (
    TransLate as g4_translate,
    LangDetect as g4_detect,
    CodeLang as g4_codelang,
)
from translator_pkg.deep_mod import (
    TransLate as d_translate,
    LangDetect as d_detect,
    CodeLang as d_codelang,
)


def split_sentences(text: str):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if p.strip()]


async def translate_with_module(module_name: str, text: str, dest_lang: str):
    module_name = module_name.lower()

    if module_name == "gtrans4":
        translated = await g4_translate(text, "auto", dest_lang)
        detected = await g4_detect(text, "lang")
        lang_name = g4_codelang(dest_lang)
        return translated, detected, lang_name

    elif module_name == "deeptr":
        translated = await d_translate(text, "auto", dest_lang)
        detected = await d_detect(text, "lang")
        lang_name = d_codelang(dest_lang)
        return translated, detected, lang_name

    else:
        return f"Error: unsupported module -> {module_name}", "unknown", "unknown"


async def main():
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)

        filename = config.get("file", "")
        dest_lang = config.get("lang", "uk")
        module_name = config.get("module", "gtrans4")
        output_mode = config.get("output", "screen")
        sentence_limit = int(config.get("sentences", 1))

        if not os.path.exists(filename):
            print(f"Error: file not found -> {filename}")
            return

        file_size = os.path.getsize(filename)

        with open(filename, "r", encoding="utf-8") as f:
            full_text = f.read()

        char_count = len(full_text)
        all_sentences = split_sentences(full_text)
        sentence_count = len(all_sentences)

        selected_text = " ".join(all_sentences[:sentence_limit])

        translated_text, detected_lang, target_lang_name = await translate_with_module(
            module_name, selected_text, dest_lang
        )

        print("=" * 80)
        print(f"File name: {filename}")
        print(f"File size: {file_size} bytes")
        print(f"Character count: {char_count}")
        print(f"Sentence count in file: {sentence_count}")
        print(f"Detected language: {detected_lang}")
        print("=" * 80)

        if output_mode.lower() == "screen":
            print(f"Target language: {target_lang_name}")
            print(f"Module: {module_name}")
            print("Translated text:")
            print(translated_text)
        elif output_mode.lower() == "file":
            out_file = f"{os.path.splitext(filename)[0]}_{dest_lang}.txt"
            with open(out_file, "w", encoding="utf-8") as f:
                f.write(translated_text)
            print("Ok")
        else:
            print(f"Error: unsupported output mode -> {output_mode}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())