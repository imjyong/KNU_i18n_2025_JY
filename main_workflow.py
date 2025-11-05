import os
import json
import subprocess
import time
from babel.messages import pofile
from file_converter import rst_to_pot
from translator import translate_pot_file

CONFIG_PATH = "commit_config.json"
RESULT_DIR = "./result"
POT_DIR = "./pot"
MASTER_BRANCH = "master"


def extract_diff_msgids(before_pot, after_pot):
    """before/after pot 비교 → 새로 추가/수정된 msgid 목록 추출"""
    with open(before_pot, "rb") as f:
        before_catalog = pofile.read_po(f)
    with open(after_pot, "rb") as f:
        after_catalog = pofile.read_po(f)

    before_ids = {entry.id for entry in before_catalog if entry.id}
    changed_entries = [entry for entry in after_catalog if entry.id and entry.id not in before_ids]

    print(f"🔍 변경된 msgid 수: {len(changed_entries)}")
    return changed_entries, after_catalog


def main():
    os.makedirs(RESULT_DIR, exist_ok=True)
    os.makedirs(POT_DIR, exist_ok=True)

    with open(CONFIG_PATH, "r") as f:
        config = json.load(f)

    repo_path = config["repo_path"]
    targets = config["targets"]

    for target in targets:
        id_name = target["id_name"]
        after_hash = target["after_hash"]
        before_hash = target.get("before_hash")  # 부모 커밋

        print(f"\n===== [{id_name}] 처리 중 =====")

        # 🔹 before POT 생성
        subprocess.run(["git", "-C", repo_path, "checkout", before_hash], check=True)
        before_pot = os.path.join(POT_DIR, f"{id_name}_before.pot")
        rst_to_pot(os.path.join(repo_path, "doc", "source"), before_pot)

        # 🔹 after POT 생성
        subprocess.run(["git", "-C", repo_path, "checkout", after_hash], check=True)
        after_pot = os.path.join(POT_DIR, f"{id_name}_after.pot")
        rst_to_pot(os.path.join(repo_path, "doc", "source"), after_pot)

        # 🔹 POT 비교 → 변경된 msgid 추출
        changed_entries, after_catalog = extract_diff_msgids(before_pot, after_pot)

        # 🔹 result PO 경로 계산
        result_path = os.path.join(RESULT_DIR, f"{id_name}_result.po")

        # 🔹 번역 수행 + PO 저장
        start_time = time.time()
        translate_pot_file(
            before_pot_path=before_pot,
            after_pot_path=after_pot,
            po_path=result_path
        )
        end_time = time.time()

        print(f"🕒 번역 완료 (소요: {end_time - start_time:.2f}s)")
        print(f"✅ 결과 저장 완료 → {result_path}")

        # 🔹 브랜치 복귀
        subprocess.run(["git", "-C", repo_path, "checkout", MASTER_BRANCH], check=True)

    # 🔹 모든 타겟 처리 완료 메시지
    print("\n🎯 모든 타겟 처리 완료!")


if __name__ == "__main__":
    main()

