import os
import subprocess
import tempfile
import shutil

def rst_to_pot(rst_path, pot_path):
    """.rst 문서를 .pot 문서로 변환"""
    # pot 저장 폴더 생성
    os.makedirs(os.path.dirname(pot_path), exist_ok=True)

    # 임시 작업 디렉토리 생성
    with tempfile.TemporaryDirectory() as tmp_dir:
        # conf_temp.py를 임시 conf.py로 복사
        conf_src = os.path.join(os.path.dirname(__file__), "conf_temp.py")
        conf_dst = os.path.join(tmp_dir, "conf.py")
        shutil.copy(conf_src, conf_dst)

        # Sphinx 빌드 결과 저장 폴더
        build_dir = os.path.join(tmp_dir, "_build")
        os.makedirs(build_dir, exist_ok=True)

        # rst_path가 단일 파일이면 부모 폴더로, 폴더면 그대로 사용
        if os.path.isfile(rst_path):
            rst_dir = os.path.dirname(rst_path)
        else:
            rst_dir = rst_path

        # Sphinx 빌드 실행
        subprocess.run([
            "sphinx-build",
            "-b", "gettext",
            "-c", tmp_dir,
            rst_dir,
            build_dir
        ], check=True)

        # .pot 파일 합치기
        with open(pot_path, "wb") as out_f:
            for root, _, files in os.walk(build_dir):
                for file in files:
                    if file.endswith(".pot"):
                        with open(os.path.join(root, file), "rb") as in_f:
                            out_f.write(in_f.read())

    print(f"[converter] {rst_path} → {pot_path} 변환 완료")

