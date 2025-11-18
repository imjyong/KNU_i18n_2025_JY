## Overview

- **커밋 변경 사항을 AI로 번역 후 삽입하는 Zuul의 작업 시간**을 측정하기 위해 기존 샘플 커밋의 분량 별 시간을 측정합니다.
- Zuul의 **Time limit (30분)** 내에 **52개국 언어 번역**을 실행하는 것을 목표로 합니다.
- `main` 브랜치의 `translator.py` 코드가 업데이트 될 때마다 변경 사항을 반영하고 시간을 재측정합니다.

## Workflow

1. 번역 대상 repo 내 샘플 커밋의 RST 파일을 POT 파일로 변환
2. 변경 전/후 커밋에 대해 msgid 목록 생성 및 차이점 추출
3. 추가된 변경사항에 대해 LLM 기반 번역 수행 및 시간 측정
4. 번역 결과를 원문 위치에 삽입 후 PO 파일로 변환 -> `result/` 폴더에 저장

## Project Structure

| 파일/폴더 | 설명 |
|------------|------|
| `nova-repo/` | 번역 대상이 되는 Nova repo 전체 파싱 폴더 |
| `commit_config.json` | 번역 대상 OpenStack repo의 분량 별 커밋 정보 |
| `conf_temp.py` | Sphinx 설정 템플릿 파일 |
| `file_converter.py` | RST → POT 변환 로직 |
| `main_workflow.py` | 전체 파이프라인 실행 스크립트 |
| `translator.py` | LLM 기반 번역 로직 |

## Maintenance

- 자동화 작업의 Time limit이 **30분 -> 3시간**으로 늘어남에 따라 본 프로젝트의 업데이트는 **중단된 상태**입니다.
