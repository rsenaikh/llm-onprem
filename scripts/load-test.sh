#!/usr/bin/env bash
# Простой нагрузочный тест OpenAI-compatible API vLLM (N параллельных запросов).
# Пример: ./load-test.sh 10 http://127.0.0.1:8000
#
# Каждый воркер пишет в свой файл (не в общий summary) — иначе при CONCURRENCY=50
# параллельный >> в один файл может склеить строки.

set -euo pipefail

CONCURRENCY="${1:-10}"
BASE_URL="${2:-http://127.0.0.1:8000}"
API_KEY="${OPENAI_API_KEY:-sk-local}"
MODEL="${MODEL_ID:-Qwen/Qwen2.5-7B-Instruct-AWQ}"

TMPDIR="$(mktemp -d)"
trap 'rm -rf "${TMPDIR}"' EXIT

echo "Concurrent=${CONCURRENCY}  endpoint=${BASE_URL}/v1/chat/completions  model=${MODEL}"

one_request() {
  local i="$1"
  local out="${TMPDIR}/r${i}.txt"
  local meta="${TMPDIR}/r${i}.sum"
  local code
  code="$(curl -sS -o "${out}" -w "%{http_code} %{time_total}" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello in one short sentence. Request ${i}.\"}],\"max_tokens\":64,\"temperature\":0.2}" \
    "${BASE_URL}/v1/chat/completions" || true)"
  echo "${i} ${code}" > "${meta}"
}

for i in $(seq 1 "${CONCURRENCY}"); do
  one_request "${i}" &
done
wait

echo "--- summary (id http_code seconds) ---"
cat "${TMPDIR}"/r*.sum | sort -n
echo "--- sample body (request 1) ---"
head -c 500 "${TMPDIR}/r1.txt" || true
echo
if command -v python3 >/dev/null 2>&1 && [[ -s "${TMPDIR}/r1.txt" ]]; then
  python3 - "${TMPDIR}/r1.txt" <<'PY'
import json, sys
path = sys.argv[1]
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print(f"sample_usage: (не JSON) {exc}")
    raise SystemExit(0)
usage = data.get("usage") or {}
text = (((data.get("choices") or [{}])[0].get("message") or {}).get("content")) or ""
print(
    "sample_usage:",
    f"prompt_tokens={usage.get('prompt_tokens')}",
    f"completion_tokens={usage.get('completion_tokens')}",
    f"total_tokens={usage.get('total_tokens')}",
)
print("sample_reply:", text[:120].replace("\n", " "))
PY
fi
