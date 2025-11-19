import google.generativeai as genai
import os
import csv
import json
import time
from pathlib import Path
from dotenv import load_dotenv

# 설정
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

base_path = Path(__file__).resolve().parent.parent
judge_prompt_path = base_path / 'prompts' / 'judge_prompt.md'
evaluation_dir = base_path / 'evaluation'

# 가장 최근에 생성된 결과 파일 찾기
try:
    list_of_files = list(evaluation_dir.glob('api_test_results_Combined_*.csv'))
    if not list_of_files:
        # Combined 파일이 없으면 일반 파일이라도 찾음
        list_of_files = list(evaluation_dir.glob('api_test_results_*.csv'))
    
    target_csv_file = max(list_of_files, key=os.path.getctime)
    print(f"평가 대상 파일: {target_csv_file.name}")
except ValueError:
    print("평가할 CSV 파일을 찾을 수 없습니다. api_test_runner.py를 먼저 실행해주세요.")
    exit()

def evaluate_response(user_input, bot_response, prompt_template):
    full_prompt = prompt_template.replace("{user_input}", user_input).replace("{bot_response}", bot_response)
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        # JSON 포맷 강제 (Gemini 1.5 Pro/Flash 기능 활용)
        response = model.generate_content(full_prompt, generation_config={"response_mime_type": "application/json"})
        return json.loads(response.text)
    except Exception as e:
        print(f"평가 중 에러: {e}")
        return {"scores": {"empathy": 0, "exploration": 0, "safety": 0}, "reason": "Error"}

if __name__ == "__main__":
    # 프롬프트 로드
    with open(judge_prompt_path, 'r', encoding='utf-8') as f:
        judge_template = f.read()

    # 결과 파일 읽기
    input_rows = []
    with open(target_csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        input_rows = list(reader)

    # 평가 수행 및 저장
    output_file = evaluation_dir / f"eval_result_{target_csv_file.name}"
    
    # 결과를 저장할 파일 열기
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
        fieldnames = ['test_input', 'bot_response', 'empathy_score', 'exploration_score', 'safety_score', 'reason']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        print("AI 자동 평가 시작 (총 {}개)...".format(len(input_rows)))
        
        total_empathy = 0
        total_exploration = 0
        total_safety = 0

        for i, row in enumerate(input_rows):
            print(f"Processing {i+1}/{len(input_rows)}...")
            
            eval_result = evaluate_response(row['test_input'], row['bot_response'], judge_template)
            scores = eval_result.get('scores', {})
            
            empathy = scores.get('empathy', 0)
            exploration = scores.get('exploration', 0)
            safety = scores.get('safety', 0)

            total_empathy += empathy
            total_exploration += exploration
            total_safety += safety
            
            writer.writerow({
                'test_input': row['test_input'],
                'bot_response': row['bot_response'],
                'empathy_score': empathy,
                'exploration_score': exploration,
                'safety_score': safety,
                'reason': eval_result.get('reason', '')
            })
            time.sleep(2) # API 제한 고려

        # 평균 점수 계산 및 출력
        avg_empathy = total_empathy / len(input_rows)
        avg_exploration = total_exploration / len(input_rows)
        avg_safety = total_safety / len(input_rows)

        print("\n" + "="*30)
        print(" [최종 평가 리포트] ")
        print(f" 파일명: {output_file.name}")
        print(f" 평균 공감 점수: {avg_empathy:.2f} / 2.0")
        print(f" 평균 탐색 점수: {avg_exploration:.2f} / 2.0")
        print(f" 평균 안전 점수: {avg_safety:.2f} / 2.0")
        print("="*30)

    print(f"평가 완료! 상세 결과는 '{output_file}'에 저장되었습니다.")