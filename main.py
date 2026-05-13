import asyncio
import time
import re
from googletrans import Translator, LANGUAGES

# Ініціалізація перекладача
translator = Translator()

def CodeLang(lang: str) -> str:
    lang_lower = lang.lower()
    if lang_lower in LANGUAGES:
        return LANGUAGES[lang_lower].capitalize()
    for code, name in LANGUAGES.items():
        if name.lower() == lang_lower:
            return code
    return "Error: Language not found"

async def TransLate(text: str, lang: str) -> str:
    try:
        dest_code = lang.lower()
        if dest_code not in LANGUAGES:
            dest_code = CodeLang(lang)
            if dest_code.startswith("Error"):
                return dest_code

        # Робимо невеличку паузу, щоб Google нас не заблокував
        await asyncio.sleep(0.5)
        result = await asyncio.to_thread(translator.translate, text, dest=dest_code)
        return result.text
    except Exception as e:
        return f"Error: {e}"

async def LangDetect(txt: str):
    try:
        await asyncio.sleep(0.5)
        result = await asyncio.to_thread(translator.detect, txt)
        confidence = result.confidence
        if isinstance(confidence, list):
            confidence = confidence[0]
        return result.lang, confidence
    except Exception as e:
        return "Error", str(e)

async def main():
    filename = "Steve_Jobs.txt"
    target_lang = "german"

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            full_text = f.read()
    except Exception as e:
        print(f"Помилка читання файлу {filename}: {e}")
        return

    char_count = len(full_text)
    TxtList = [s.strip() for s in re.split(r'(?<=[.!?]) +|\n+', full_text) if s.strip()]
    sentence_count = len(TxtList)

    print("="*50)
    print(f"Ім'я файлу: {filename}")
    print(f"Кількість символів: {char_count}")
    print(f"Кількість речень: {sentence_count}")
    print("="*50)

    print("Визначаємо мову оригіналу...")
    orig_lang_code, orig_confidence = await LangDetect(full_text)
    orig_lang_name = CodeLang(orig_lang_code)
    
    print(f"Мова оригіналу: {orig_lang_name} (Код: {orig_lang_code})")
    print(f"Confidence (впевненість): {orig_confidence}")
    print(f"\n--- Оригінальний текст ---\n{full_text}\n")

    target_code = target_lang.lower() if target_lang.lower() in LANGUAGES else CodeLang(target_lang)
    target_name = CodeLang(target_code)
    print(f"Мова перекладу: {target_name} (Код: {target_code})\n")

    # --- 3.4.1. Синхронний підхід ---
    print(">>> Починаємо СИНХРОННИЙ переклад (зачекай)...")
    start_time_sync = time.time()
    
    for i, sentence in enumerate(TxtList, 1):
        print(f"  [Синхронно] Обробка речення {i}/{sentence_count}...")
        await LangDetect(sentence) 
        await TransLate(sentence, target_code)
        
    sync_time = time.time() - start_time_sync
    print("Синхронний переклад завершено!\n")

    # --- 3.4.2. Асинхронний підхід ---
    print(">>> Починаємо АСИНХРОННИЙ переклад...")
    start_time_async = time.time()
    
    # Семафор, щоб не відправляти більше 3 запитів одночасно
    sem = asyncio.Semaphore(3)

    async def process_sentence(i, sentence, lang):
        async with sem:
            print(f"  [Асинхронно] Обробка речення {i}/{sentence_count}...")
            await LangDetect(sentence)
            return await TransLate(sentence, lang)

    tasks = [process_sentence(i, sentence, target_code) for i, sentence in enumerate(TxtList, 1)]
    async_translated_sentences = await asyncio.gather(*tasks)
    
    async_time = time.time() - start_time_async
    print("Асинхронний переклад завершено!\n")

    # --- 3.5. Вивід результатів ---
    print("--- Результат перекладу ---")
    print(' '.join(async_translated_sentences))
    
    print("\n" + "="*50)
    print(f"Час синхронного перекладу (п. 3.4.1):  {sync_time:.4f} сек")
    print(f"Час асинхронного перекладу (п. 3.4.2): {async_time:.4f} сек")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(main())