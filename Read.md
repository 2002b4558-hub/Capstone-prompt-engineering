# 캡스톤 디자인 II: sLLM 기반 심리상담 챗봇 고도화 (2팀: 프롬프트 엔지니어링)

## 1. 프로젝트 개요

본 프로젝트는 소형 언어 모델(sLLM)을 기반으로 한 심리상담 챗봇의 성능과 안전성을 향상시키는 것을 목표로 합니다. 1팀(모델 개발)과 2팀(프롬프트 엔지니어링)으로 나누어 진행하며, 이 저장소는 **2팀의 프롬프트 엔지니어링 관련 산출물**을 관리합니다.

챗봇 '마음이'는 일상의 스트레스와 마음의 어려움을 겪는 성인 사용자에게 공감적 지지와 자기 탐색 기회를 제공하는 것을 목적으로 합니다. (상세 내용은 `docs/usecase.md` 참조)

## 2. 프로젝트 폴더 구조
Capstone/

├── data/                 # Few-shot 예시, 테스트 입력 등 데이터

│   └── fewshot_examples.jsonl

│   └── test_inputs_v1.txt (예정)

├── docs/                 # 설계 및 정책 문서

│   └── usecase.md

│   └── privacy_checklist.md

│   └── ab_testing_plan.md (예정)

├── evaluation/           # 평가 관련 파일

│   └── rubric.md

├── integration/          # 외부 연동 규격 파일

│   └── api_contract.md (예정)

│   └── handoff_spec.md

├── logs/                 # 로그 스키마 정의

│   └── schema.json

├── mock/                 # 모의 챗봇 (룰봇) 코드

│   └── rule_bot.py

├── privacy/              # 개인정보 정책 문서

│   └── data_retention_policy.md

├── prompts/              # 시스템 프롬프트

│   └── system_prompt.md  (또는 v3.txt 등 버전명)

├── safety/               # 안전 규칙 및 템플릿

│   └── risk_patterns.yaml

└── README.md             # 본 파일 (프로젝트 안내)

## 3. 주요 산출물

* **`docs/usecase.md`**: 챗봇의 목표, 범위, 안전 정책 정의
* **`prompts/system_prompt.md`**: 챗봇의 페르소나 및 핵심 규칙 정의
* **`data/fewshot_examples.jsonl`**: 4개 카테고리(우울, 불안, 중독, 일반) 기반 12개 학습 예시
* **`mock/rule_bot.py`**: 프롬프트 검증용 룰 기반 모의 챗봇
* **`evaluation/rubric.md`**: 챗봇 답변 성능 평가 기준표
* **`safety/risk_patterns.yaml`**: 위기 상황 탐지 규칙
* **`integration/handoff_spec.md`**: 사람 상담사 연결 시 전달 정보 규격
* **`logs/schema.json`**: 로그 데이터 형식 정의
* **`privacy/data_retention_policy.md`**: 데이터 보관 및 개인정보 처리 정책

## 4. 모의 챗봇 실행 방법

1.  **필수 라이브러리 설치**:
    ```bash
    pip install PyYAML
    ```
2.  **실행**: 프로젝트 최상위 폴더(`Capstone/`)에서 아래 명령어를 터미널에 입력합니다.
    ```bash
    python mock/rule_bot.py
    ```
3.  챗봇 프롬프트가 나타나면 메시지를 입력하여 테스트합니다. ('종료' 입력 시 종료)

## 5. 향후 계획

1.  **API 규격 정의 (`integration/api_contract.md`)**: 1팀과 협의하여 모델 연동 규격 확정
2.  **평가 루브릭 기반 테스트 (`evaluation/rubric.md`)**: 모의 챗봇 및 향후 sLLM 답변 성능 측정
3.  **안전 규칙 고도화 (`safety/risk_patterns.yaml`)**: 위험 탐지 패턴 확장 및 정교화
4.  **A/B 테스트 계획 실행**: 프롬프트 버전별 성능 비교 실험 진행
5.  **최종 통합 및 데모**: 1팀 모델과 시스템 통합 후 최종 시연 준비