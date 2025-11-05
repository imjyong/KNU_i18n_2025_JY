"""
Translator module
- Babel Message 객체를 직접 생성하지 않고 안전하게 PO 파일을 처리
- LLM(예: Ollama) 기반 번역 수행
- Glossary 적용 및 few-shot 예시 사용
"""

import os
import time
import concurrent.futures
import random
from tqdm import tqdm
from babel.messages import pofile, Catalog
import ollama

# 전역 변수 (main에서 세팅)
GLOSSARY = {}
FEW_SHOT_EXAMPLES = []
MAX_WORKERS = 4
MODEL_NAME = "llama3.2:3b"


def translate_entry(payload):
    """
    번역 단위(entry)를 LLM을 사용해 번역하는 함수.
    Args:
        payload (tuple): (entry, index, total_count)
            entry: babel.messages.catalog.Message
            index: 현재 순서
            total_count: 전체 항목 수
    Returns:
        tuple | None: (msgid, translation, locations) 또는 오류 시 None
    """
    entry, idx, total_count = payload

    # glossary 규칙 적용
    relevant_glossary_terms = {en: ko for en, ko in GLOSSARY.items() if en.lower() in str(entry.id).lower()}
    glossary_rules = ""
    if relevant_glossary_terms:
        glossary_rules = "Apply these rules: " + ", ".join([f"'{en}' -> '{ko}'" for en, ko in relevant_glossary_terms.items()])

    # few-shot 예시 추가
    messages = [
        {"role": "system", "content": "You are a translation engine. Translate English into Korean. Preserve RST syntax."}
    ]
    for msgid, msgstr in FEW_SHOT_EXAMPLES[:2]:
        messages.append({"role": "user", "content": msgid})
        messages.append({"role": "assistant", "content": msgstr})

    # 실제 번역 내용
    messages.append({"role": "user", "content": f"{glossary_rules}\n\n{entry.id}"})

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=messages,
            stream=False,
            options={"temperature": 0, "top_p": 1, "repetition_penalty": 1.2, "stop": ["\n"]}
        )
        translation = response["message"]["content"]
        return (entry.id, translation, list(entry.locations) if entry.locations else [])
    except Exception as e:
        print(f"!!! [{idx+1}/{total_count}] Error translating '{entry.id[:30]}...': {e} !!!")
        return None


def translate_pot_file(pot_path, po_path):
    """
    POT 파일을 읽어 병렬 번역 후 PO 파일로 저장
    """
    with open(pot_path, "rb") as f:
        pot = pofile.read_po(f)

    po = Catalog(
        project=pot.project,
        version=pot.version,
        charset="UTF-8"
    )
    po.header_comment = "Initial translation by AI.\n" + (pot.header_comment or "")

    # 번역 대상 항목 추출
    entries_to_translate = [e for e in pot if e.id]
    total_entries = len(entries_to_translate)
    print(f"[translator] 번역 대상 항목: {total_entries}, 병렬 워커: {MAX_WORKERS}")

    # payload 준비
    payloads = [(entry, idx, total_entries) for idx, entry in enumerate(entries_to_translate)]

    # 병렬 번역
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for res in tqdm(executor.map(translate_entry, payloads), total=total_entries, desc="Translating entries", unit="entry"):
            if res:
                results.append(res)

    # Message 객체 없이 리스트 기반으로 PO에 반영
    for msgid, translation, locations in results:
        po.add(id=str(msgid), string=str(translation), locations=locations)

    # PO 파일 저장
    with open(po_path, "wb") as f:
        pofile.write_po(f, po)
    print(f"[translator] PO 파일 저장 완료: {po_path}")

