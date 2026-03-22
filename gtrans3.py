import asyncio
import sys
from translator_pkg import NAME, AUTHOR
from translator_pkg.gtrans3_mod import TransLate, LangDetect, CodeLang, LanguageList


async def main():
    print(NAME)
    print(AUTHOR)
    print(f"Python version: {sys.version}")
    print("=" * 60)
    print("Translate:")
    print(await TransLate("Good afternoon", "auto", "uk"))
    print("=" * 60)
    print("Detect:")
    print(await LangDetect("Добрий день, як справи?", "all"))
    print("=" * 60)
    print("CodeLang:")
    print("uk ->", CodeLang("uk"))
    print("english ->", CodeLang("english"))
    print("=" * 60)
    print("LanguageList:")
    print(await LanguageList("screen"))


if __name__ == "__main__":
    asyncio.run(main())