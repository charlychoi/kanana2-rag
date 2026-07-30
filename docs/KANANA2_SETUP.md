# Kanana-2 로컬 설치 및 운영

이 PoC의 답변 생성 모델은 **Kanana-2**다. 모델 파일을 한 번 온라인으로 내려받아 Ollama에 등록한 뒤, 앱은 오직 `http://127.0.0.1:11434`의 로컬 서버만 호출한다.

## 1. 모델 호환성 상태 (2026-07-31 확인)

`kakaocorp/kanana-2-1.3b-instruct`는 공식 원본 모델이다. 다만 이 모델은 `kanana2_tiny` 아키텍처를 사용하며, 확인 시점의 최신 llama.cpp/Ollama 변환 경로는 이를 지원하지 않는다. 따라서 이 프로젝트는 **검증된 비변형 Q4 GGUF가 제공되기 전에는 1.3B 모델을 Ollama 별칭으로 등록하지 않는다.**

공개된 제3자 Q4 파일 중 안전성 제거(abliterated) 모델은 기업 문서 PoC에 사용하지 않는다. Q8/BF16만으로 강행하는 것도 M3 8GB의 메모리 목표와 맞지 않는다.

## 2. 온라인 설치 단계 (검증된 Q4 GGUF 확보 후)

공식 또는 신뢰 가능한 비변형 Q4 GGUF가 제공되고 Ollama 호환성이 확인된 뒤에만 다음 절차를 실행한다. 원본 Hugging Face 모델은 양자화하지 않으면 메모리 여유가 부족할 수 있다.

```bash
brew install ollama
ollama serve

# 다운로드한 Kanana-2 Q4 GGUF의 실제 절대 경로를 지정한다.
mkdir -p models/kanana2
cat > models/kanana2/Modelfile <<'EOF'
FROM /absolute/path/to/kanana-2-1.3b-instruct-Q4_K_M.gguf
PARAMETER temperature 0.1
PARAMETER num_ctx 4096
SYSTEM 당신은 한국어 사내 문서 질의응답 도우미다.
EOF
ollama create kanana2 -f models/kanana2/Modelfile
ollama list
```

`.env`에는 다음을 둔다.

```dotenv
OFFLINE_MODE=true
OLLAMA_BASE_URL=http://127.0.0.1:11434
KANANA_MODEL=kanana2
KANANA_HF_MODEL=kakaocorp/kanana-2-1.3b-instruct
```

## 3. 운영 오프라인 검증

모델 등록 후 Wi-Fi를 끄거나 방화벽으로 외부 송신을 막은 상태에서 실행한다.

```bash
pip install -e '.[retrieval,dev]'
python -c "from src.models import KananaRuntime; print(KananaRuntime().health_check())"
pytest -q
```

`ready=True`이면 Kanana-2가 로컬에 등록된 것이다. 운영 프로세스는 외부 LLM 키가 있거나 Ollama 주소가 loopback이 아니면 시작을 거부한다.
