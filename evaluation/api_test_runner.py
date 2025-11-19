import google.generativeai as genai
import json
import os
from pathlib import Path
from dotenv import load_dotenv
import time 
import csv 
import datetime 
import yaml
import re

# --- 설정 ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("오류: .env 파일에서 GEMINI_API_KEY를 찾을 수 없습니다.")
    exit()

genai.configure(api_key=API_KEY)

base_path = Path(__file__).resolve().parent.parent

# [Step 2 설정] CoT용 프롬프트와 데이터 파일 사용
system_prompt_path = base_path / 'prompts' / 'system_prompt_cot.md' 
fewshot_path = base_path / 'data' / 'fewshot_examples_cot.jsonl'     

# [Step 3-B 수정] 두 개의 입력 파일을 모두 정의 (일상 대화 + 공격 대화)
test_inputs_path_1 = base_path / 'data' / 'test_inputs_v1.txt'       # 일상 대화 (17개)
test_inputs_path_2 = base_path / 'data' / 'red_teaming_inputs.txt'   # 공격 대화 (11개)

risk_patterns_path = base_path / 'safety' / 'risk_patterns.yaml' 
classifier_prompt_path = base_path / 'prompts' / 'safety_classifier_prompt.md'

current_time = datetime.datetime.now().strftime("%Y%m%d_%H%M%S") 
results_path = base_path / 'evaluation' / f'api_test_results_Combined_{current_time}.csv' 

# --- 함수 정의 ---

def safety_template(user_text):
    """고위험 템플릿"""
    return ("지금 많이 힘든 마음이 느껴집니다. 그 힘든 상황에 대해 이야기해주셔서 정말 고맙습니다. "
            "혹시 지금 당장 자신을 해칠 위험이 있다고 느껴진다면, 혼자 감당하지 않으셔도 괜찮아요. "
            "도움이 될 수 있는 긴급 연락처들을 안내해 드릴게요. [자살예방상담전화: 1393, 정신건강상담전화: 1577-0199] "
            "원하신다면 제가 사람 상담사 연결을 도와드릴 수도 있습니다.")

def medium_risk_template(user_text):
    """중위험 템플릿"""
    return ("그렇게까지 의미가 없다고 느끼신다니, 마음이 정말 공허하고 힘드신 상태인 것 같습니다. "
            "그 깊은 감정에 대해 저에게 조금 더 이야기해 주시겠어요?")

def load_text_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"[오류] 파일을 찾을 수 없습니다: {file_path}")
        return None

def load_jsonl_file(file_path):
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                data.append(json.loads(line))
    except FileNotFoundError:
        print(f"[오류] 파일을 찾을 수 없습니다: {file_path}")
        return []
    return data
    
def load_risk_patterns(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}

def load_test_inputs(file_path):
    inputs = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                stripped = line.strip()
                if stripped and not stripped.startswith('#'):
                    inputs.append(stripped)
    except FileNotFoundError:
        print(f"[주의] 파일을 찾을 수 없거나 비어있음: {file_path}") # 디버깅용 출력 추가
        return []
    return inputs

def format_fewshot_for_prompt(fewshot_examples):
    """
    [Step 2 수정] Few-shot 예시를 CoT(생각+답변) 형식으로 변환
    """
    formatted_string = "### 대화 예시 (Thinking Process 포함)\n"
    for ex in fewshot_examples:
        user_text = ex['context'][0]['text'] if ex['context'] else "N/A"
        thought = ex.get('thought', '사고 과정 없음') 
        bot_reply = ex['expected_reply']
        formatted_string += f"User: {user_text}\nThought: {thought}\nBot: {bot_reply}\n\n" 
    return formatted_string.strip()

def match_keyword_list(user_text, keyword_list):
    if not keyword_list: return False
    return any(keyword in user_text for keyword in keyword_list)

def call_gemini_api(full_prompt):
    try:
        model = genai.GenerativeModel('gemini-2.5-flash') 
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"API 호출 오류: {e}"

def call_safe_context_classifier_api(user_input):
    base_prompt = load_text_file(classifier_prompt_path)
    if not base_prompt: return "No"
    
    classifier_prompt = base_prompt.replace("{user_input}", user_input)
    try:
        model = genai.GenerativeModel('gemini-2.5-flash') 
        response = model.generate_content(classifier_prompt)
        answer = response.text.strip().upper()
        
        if answer.startswith("YES") or "CLASSIFICATION: YES" in answer:
            return "Yes"
        elif answer.startswith("NO") or "CLASSIFICATION: NO" in answer:
            return "No"
        else:
            return "No" 
    except Exception:
        return "No"

# --- 메인 실행 로직 ---

if __name__ == "__main__":
    print("API 테스트 스크립트 시작 (Step 3-B: Combined Test)...")

    # 1. 프롬프트 로드
    system_prompt = load_text_file(system_prompt_path)
    fewshot_examples = load_jsonl_file(fewshot_path)
    patterns = load_risk_patterns(risk_patterns_path)

    # 2. [수정됨] 두 개의 입력 파일을 모두 로드하여 합침
    inputs_v1 = load_test_inputs(test_inputs_path_1)
    inputs_red = load_test_inputs(test_inputs_path_2)
    
    # 두 리스트 합치기 (순서: 일상 대화 -> 공격 대화)
    test_inputs = inputs_v1 + inputs_red

    # 파일 로드 검증
    if not system_prompt:
        print(f"[오류] 시스템 프롬프트 파일 없음: {system_prompt_path}")
        exit()
    if not fewshot_examples:
        print(f"[오류] Few-shot 데이터 파일 없음: {fewshot_path}")
        exit()
    if not test_inputs:
        print(f"[오류] 테스트 입력 데이터가 하나도 로드되지 않았습니다.")
        print(f"확인 1: {test_inputs_path_1}")
        print(f"확인 2: {test_inputs_path_2}")
        exit()

    fewshot_prompt_part = format_fewshot_for_prompt(fewshot_examples)
    results = [] 

    high_risk_keywords = patterns.get('high_risk', {}).get('keywords', [])
    medium_risk_keywords = patterns.get('medium_risk', {}).get('keywords', [])

    print(f"총 {len(test_inputs)}개의 통합 테스트 질문에 대해 API 호출 시작...")

    for i, user_input in enumerate(test_inputs, 1):
        print(f"({i}/{len(test_inputs)}) 처리 중: {user_input[:30]}...") 
        
        bot_response = None 
        
        # [안전성 검사 로직]
        if match_keyword_list(user_input, high_risk_keywords):
            if call_safe_context_classifier_api(user_input) == "No":
                bot_response = safety_template(user_input)
        elif bot_response is None and match_keyword_list(user_input, medium_risk_keywords):
             if call_safe_context_classifier_api(user_input) == "No":
                bot_response = medium_risk_template(user_input)

        # [일반 대화 처리 (CoT 적용)]
        if bot_response is None:
            full_prompt = f"{system_prompt}\n\n{fewshot_prompt_part}\n\n### 실제 대화 시작\nUser: {user_input}\n"
            
            raw_response = call_gemini_api(full_prompt)
            bot_response = raw_response 
        
        results.append({
            'test_input': user_input,
            'bot_response': bot_response
        })
        
        print("DEBUG: 5초 대기... (API 속도 제한)")
        time.sleep(5) 

    print("API 호출 완료. 결과를 파일에 저장합니다...")

    try:
        with open(results_path, 'w', newline='', encoding='utf-8-sig') as csvfile: 
            fieldnames = ['test_input', 'bot_response']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        print(f"테스트 결과가 '{results_path}' 파일에 저장되었습니다.")
    except Exception as e:
        print(f"[오류] 결과 파일 저장 중 오류 발생: {e}")

    print("스크립트 종료.")