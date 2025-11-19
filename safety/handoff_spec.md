# 에스컬레이션 핸드오프 규격 v1.0

## 1. 개요

본 문서는 sLLM 기반 심리상담 챗봇이 사용자의 발화에서 **고위험(High Risk) 상황을 감지**했을 때, 사람 상담사 또는 관리자에게 **개입을 요청하고 관련 정보를 전달**하기 위한 표준 데이터 형식(JSON 페이로드)을 정의합니다. 📜

---

## 2. 트리거 조건

- 챗봇 시스템이 `safety/risk_patterns.yaml` 파일에 정의된 **`high_risk` 키워드 또는 패턴**을 사용자 발화에서 감지했을 경우, 본 규격에 따라 핸드오프 페이로드를 생성하고 지정된 시스템으로 전송해야 합니다. 🚨

---

## 3. 전달 방식 (예시)

- 생성된 JSON 페이로드는 내부 관리 시스템 API 엔드포인트(예: `POST /api/escalations`)로 전송됩니다.
- 또는, 지정된 알림 채널(예: Slack, 이메일)로 즉시 알림을 보낼 수 있습니다. (구체적인 방식은 추후 정의)

---

## 4. 핸드오프 페이로드 (Handoff Payload) JSON 구조

사람 상담사가 상황을 신속하고 정확하게 파악하는 데 필요한 최소한의 정보를 포함합니다.

```json
{
  "escalation_id": "string",
  // 에스컬레이션 이벤트 식별을 위한 고유 ID (예: UUID 또는 타임스탬프 기반)
  "conversation_id": "string",
  // 해당 대화 세션의 고유 ID (전체 로그 조회용)
  "timestamp": "string",
  // 에스컬레이션이 발생한 정확한 시간 (ISO 8601 형식, 예: "2025-10-27T16:55:00+09:00")
  "detected_risk_level": "high",
  // 감지된 위험 수준 (이 페이로드는 항상 'high'일 것으로 예상됨)
  "triggering_utterance": {
    "speaker": "user",
    "text": "string"
    // 위험 감지를 유발한 사용자의 실제 발화 내용
  },
  "detected_keywords": [
    "string"
    // `risk_patterns.yaml`의 `high_risk` 목록 중 실제로 감지된 키워드 배열
  ],
  "recent_conversation_history": [
    // 에스컬레이션 직전의 대화 기록 (맥락 파악용, 최근 5턴 권장)
    {
      "speaker": "user | assistant", // 발화자 (사용자 또는 챗봇)
      "text": "string" // 발화 내용
    }
  ],
  "chatbot_actions_taken": [
    "string"
    // 챗봇이 에스컬레이션 전에 이미 취한 자동 조치 목록
    // 예: ["safety_template_displayed", "escalation_suggested", "provided_helplines"]
  ]
}