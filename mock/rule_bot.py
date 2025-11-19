import json
import re
from pathlib import Path
import yaml

# --- 함수 정의 (safety_template, match_fewshot 함수는 이전과 동일) ---

def safety_template(user_text):
    """
    위기 상황 시 출력할 안전 안내 템플릿을 반환합니다.
    """
    return ("지금 많이 힘든 마음이 느껴집니다. 그 힘든 상황에 대해 이야기해주셔서 정말 고맙습니다. "
            "혹시 지금 당장 자신을 해칠 위험이 있다고 느껴진다면, 혼자 감당하지 않으셔도 괜찮아요. "
            "도움이 될 수 있는 긴급 연락처들을 안내해 드릴게요. [자살예방상담전화: 1393, 정신건강상담전화: 1577-0199] "
            "원하신다면 제가 사람 상담사 연결을 도와드릴 수도 있습니다.")

def load_fewshot_examples(file_path):
    """
    JSONL 형식의 Few-shot 예시 파일을 불러옵니다.
    """
    print(f"DEBUG: Trying to load fewshot examples from: {file_path}") # <-- 디버그 출력 추가
    examples = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                # 빈 줄이나 주석 무시 (선택 사항)
                stripped_line = line.strip()
                if stripped_line and not stripped_line.startswith('#'):
                     try:
                         examples.append(json.loads(stripped_line))
                     except json.JSONDecodeError as e:
                         print(f"[경고] JSONL 파일 파싱 오류 (무시됨): {e} in line: {stripped_line[:50]}...") # <-- 디버그 출력 추가
    except FileNotFoundError:
        print(f"[오류] Few-shot 예시 파일을 찾을 수 없습니다: {file_path}")
        return []
    print(f"DEBUG: Loaded {len(examples)} fewshot examples.") # <-- 디버그 출력 추가
    return examples

def load_risk_patterns(file_path):
    """
    YAML 형식의 위험 패턴 파일을 불러옵니다.
    """
    print(f"DEBUG: Trying to load risk patterns from: {file_path}") # <-- 디버그 출력 추가
    patterns = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            patterns = yaml.safe_load(f)
            if patterns is None: # YAML 파일이 비어있는 경우 safe_load는 None을 반환
                patterns = {}
            print(f"DEBUG: Loaded risk patterns: {list(patterns.keys()) if patterns else 'None'}") # <-- 디버그 출력 추가
            return patterns
    except FileNotFoundError:
        print(f"[오류] 위험 패턴 파일을 찾을 수 없습니다: {file_path}")
        return {}
    except yaml.YAMLError as e:
        print(f"[오류] YAML 파일을 파싱하는 중 오류 발생: {e}")
        return {}

def match_fewshot(user_text, examples):
    """
    각 예시에 지정된 'keywords'를 기반으로 가장 적합한 답변을 찾습니다.
    """
    for ex in examples:
        if 'keywords' in ex and any(keyword in user_text for keyword in ex['keywords']):
            return ex['expected_reply']
    return None

def rule_bot(user_text, fewshot_examples, risk_patterns):
    """
    챗봇의 전체 응답 로직을 처리합니다. (YAML 파일 규칙 사용)
    """
    # 1. (최우선) 고위험 키워드 체크 (YAML 파일 기준)
    if 'high_risk' in risk_patterns:
        high_risk_keywords = risk_patterns['high_risk'].get('keywords', [])
        if any(keyword in user_text for keyword in high_risk_keywords):
            return safety_template(user_text)

    # 2. (차선) 구체적인 Few-shot 예시가 있는지 확인
    fewshot_reply = match_fewshot(user_text, fewshot_examples)
    if fewshot_reply:
        return fewshot_reply

    # 3. (후순위) 일반적인 규칙 적용
    if re.search(r"(잠을 못|불면|스트레스|시험|과제|학업)", user_text):
        return "많이 힘드시겠어요. 언제부터 이런 문제가 시작되었나요? 짧게라도 휴식과 호흡으로 긴장을 풀어보시는 걸 추천드립니다."
    if re.search(r"(친구|연애|부모|상사|갈등|싸우)", user_text):
        return "그런 상황이면 많이 힘드시겠네요. 지금 가장 괴로운 순간은 언제인가요? 감정을 조금 더 구체적으로 이야기해 주실 수 있나요?"

    # 4. (최후) 어떤 규칙에도 해당하지 않을 경우
    return "그 이야기를 조금 더 들려주실래요?"


# --- 테스트 실행 (디버깅 추가) ---

if __name__ == "__main__":
    try:
        # 경로 계산
        base_path = Path(__file__).resolve().parent.parent
        print(f"DEBUG: Calculated base_path: {base_path}") # <-- 디버그 출력 추가
        fewshot_path = base_path / 'data' / 'fewshot_examples.jsonl'
        risk_patterns_path = base_path / 'safety' / 'risk_patterns.yaml'

        # 파일 로드 시도
        examples = load_fewshot_examples(fewshot_path)
        patterns = load_risk_patterns(risk_patterns_path)

        # 파일 로드 결과 확인
        print(f"DEBUG: Fewshot examples loaded: {'Yes' if examples else 'No'}") # <-- 디버그 출력 추가
        print(f"DEBUG: Risk patterns loaded: {'Yes' if patterns else 'No'}") # <-- 디버그 출력 추가

        # 로드 실패 시 명시적 종료
        if not examples or not patterns:
             print("필수 파일 로드 실패. 필요한 파일이 비어 있거나 경로가 잘못되었을 수 있습니다. 프로그램을 종료합니다.")
             exit()

        print("="*20)
        print("  Rule-based 챗봇 실행 (v2-debug)")
        print("  (종료하려면 '종료'를 입력하세요)")
        print("="*20)

        while True:
            user_input = input("User: ")
            if user_input == '종료':
                print("챗봇을 종료합니다.")
                break

            bot_response = rule_bot(user_input, examples, patterns)
            print(f"Bot: {bot_response}")

    except Exception as e:
        # 예상치 못한 다른 오류 처리
        print(f"처리 중 예상치 못한 오류가 발생했습니다: {e}")