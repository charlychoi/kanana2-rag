# Kanana 로컬 설치 및 운영

이 PoC의 답변 생성 모델은 로컬 Ollama 별칭 `kanana2`로 제공되는 **Kanana 1.5 2.1B Instruct 2505 Q4_K_M**이다. 별칭은 기존 앱 설정과의 호환성을 위해 유지한다.

## 설치 완료 구성

| 항목 | 값 |
| --- | --- |
| 모델 계보 | `kakaocorp/kanana-1.5-2.1b-instruct-2505` |
| GGUF 배포본 | `DevQuasar/kakaocorp.kanana-1.5-2.1b-instruct-2505-GGUF:Q4_K_M` |
| Ollama 별칭 | `kanana2` |
| 컨텍스트 | 4,096 tokens |
| Temperature | 0.1 |
| 실행 주소 | `http://127.0.0.1:11434` |

Q4_K_M 모델은 약 1.5GB이며, Apple M3 8GB에서 Metal 가속으로 실행 확인했다. 이 GGUF는 원본 Kanana 1.5 2.1B Instruct의 양자화본이며 안전성 제거 모델은 사용하지 않는다.

## 온라인 준비 단계

아래 단계는 라이브러리와 모델을 받는 준비 환경에서만 실행한다.

```bash
brew install ollama
brew services start ollama
ollama pull hf.co/DevQuasar/kakaocorp.kanana-1.5-2.1b-instruct-2505-GGUF:Q4_K_M
```

`models/kanana2/Modelfile`을 만들고 별칭을 등록한다.

```text
FROM hf.co/DevQuasar/kakaocorp.kanana-1.5-2.1b-instruct-2505-GGUF:Q4_K_M
PARAMETER temperature 0.1
PARAMETER num_ctx 4096
SYSTEM 당신은 한국어 사내 문서 질의응답 도우미다. 제공된 문서 근거만 사용하고, 근거가 없으면 모른다고 답한다.
```

```bash
ollama create kanana2 -f models/kanana2/Modelfile
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

## 운영 오프라인 검증

모델과 의존성을 모두 준비한 후 네트워크를 끄거나 방화벽으로 외부 송신을 막는다. `.env`에는 아래를 둔다.

```dotenv
OFFLINE_MODE=true
OLLAMA_BASE_URL=http://127.0.0.1:11434
KANANA_MODEL=kanana2
KANANA_HF_MODEL=kakaocorp/kanana-1.5-2.1b-instruct-2505
```

```bash
.venv/bin/python -c "from src.models import KananaRuntime; print(KananaRuntime().health_check())"
.venv/bin/pytest -q
```

`ready=True`이면 앱은 로컬 Kanana 모델에만 연결한다. 운영 프로세스는 외부 LLM 키가 있거나 Ollama 주소가 loopback이 아니면 시작을 거부한다.
