#!/usr/bin/env bash
# 호정의 비서 보드 — 데이터 갱신 & 배포
#
#   ./update_and_push.sh                       # 지금 data.json 그대로 다시 조립해 올린다
#   ./update_and_push.sh --data 새data.json     # 새 스냅샷으로 바꿔 올린다
#   ./update_and_push.sh --data d.json -m "12/2 아침 브리핑" --verify
#
# 하는 일
#   1) (--data) 넘겨받은 JSON 이 형식을 갖췄는지 확인하고 data.json 을 덮어쓴다
#   2) tools/build.py 로 index.html 안의 오프라인 스냅샷을 다시 만든다
#   3) gh-pages 브랜치에 커밋·푸시한다 (GitHub Pages 가 이 브랜치를 서비스한다)
#   4) (--verify) 배포 주소의 data.json 이 새 updatedAt 을 돌려주는지 확인한다
set -euo pipefail

cd "$(dirname "$0")"

BRANCH="gh-pages"
SITE="https://yyj4983-oss.github.io/yongtest/"
DATA_SRC=""
MSG=""
VERIFY=0

while [ $# -gt 0 ]; do
  case "$1" in
    --data) DATA_SRC="${2:-}"; shift 2 ;;
    --message|-m) MSG="${2:-}"; shift 2 ;;
    --verify) VERIFY=1; shift ;;
    --branch) BRANCH="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "모르는 인자: $1" >&2; exit 2 ;;
  esac
done

if [ -n "$DATA_SRC" ]; then
  [ -f "$DATA_SRC" ] || { echo "데이터 파일이 없습니다: $DATA_SRC" >&2; exit 1; }
  python3 - "$DATA_SRC" <<'PY'
import json, sys
src = sys.argv[1]
d = json.load(open(src, encoding='utf-8'))
missing = [k for k in ('updatedAt', 'today', 'sections') if k not in d]
if missing:
    sys.exit('필수 키가 없습니다: ' + ', '.join(missing))
if not isinstance(d['sections'], list) or not d['sections']:
    sys.exit('sections 는 비어 있지 않은 목록이어야 합니다')
for s in d['sections']:
    for k in ('id', 'title', 'items'):
        if k not in s:
            sys.exit('섹션에 %s 가 없습니다: %s' % (k, s))
ids = [i.get('id') for s in d['sections'] for i in s['items']]
if None in ids or len(ids) != len(set(ids)):
    sys.exit('항목 id 가 비었거나 겹칩니다')
print('데이터 확인 통과 · 항목 %d건' % len(ids))
PY
  cp "$DATA_SRC" data.json
fi

python3 tools/build.py

if [ -z "$MSG" ]; then
  MSG="보드 갱신 $(python3 -c "import json;d=json.load(open('data.json'));print(d.get('updatedLabel') or d.get('updatedAt',''))")"
fi

git add -A
if git diff --cached --quiet; then
  echo "바뀐 내용이 없습니다 — 커밋하지 않고 끝냅니다."
else
  git commit -q -m "$MSG"
  echo "커밋: $(git log -1 --oneline)"
fi

git push -q origin "$BRANCH"
echo "푸시 완료 → $BRANCH"
echo "앱 주소: $SITE"

if [ "$VERIFY" = 1 ]; then
  WANT=$(grep -o 'name="build" content="[^"]*"' index.html | head -1 | sed 's/.*content="//;s/"//')
  echo "배포 확인 중… (빌드 표식 $WANT)"
  retry=0
  for i in $(seq 1 36); do
    GOT=$(curl -fsS "$SITE?t=$(date +%s%N)" 2>/dev/null | grep -o 'name="build" content="[^"]*"' | head -1 | sed 's/.*content="//;s/"//' || true)
    if [ "$GOT" = "$WANT" ]; then echo "확인 완료 — 배포된 화면이 이번 빌드입니다."; exit 0; fi
    # GitHub Pages 가 간간이 'Page build failed'로 끝난다 → 빈 커밋으로 다시 빌드를 걸어 준다(최대 2회)
    if [ $((i % 6)) -eq 0 ] && [ "$retry" -lt 2 ]; then
      retry=$((retry+1))
      echo "아직 반영 전입니다. 빌드를 다시 걸어 봅니다($retry/2)…"
      git commit -q --allow-empty -m "빌드 재요청 $retry"
      git push -q origin "$BRANCH"
    fi
    sleep 10
  done
  echo "아직 반영 전입니다(배포된 표식: ${GOT:-없음}). GitHub Pages 설정의 빌드 기록을 확인해야 합니다." >&2
  exit 1
fi
