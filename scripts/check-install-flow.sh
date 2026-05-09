#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-}"

if [[ -z "$BASE_URL" ]]; then
  echo "Usage: $0 <base-url>"
  echo "Example: $0 https://wrongly-paramount-hookworm.cloudpub.ru"
  exit 1
fi

INSTALL_QS="DOMAIN=mktapp.bitrix24.ru&PROTOCOL=1&LANG=ru&APP_SID=testsid&AUTH_ID=test&AUTH_EXPIRES=3600&REFRESH_ID=test&member_id=test&status=F"

echo "==> HEAD /install"
head_code=""
for _ in {1..20}; do
  head_code="$(curl -sS -o /dev/null -w "%{http_code}" -I "${BASE_URL}/install" || true)"
  if [[ "${head_code}" == "200" ]]; then
    break
  fi
  sleep 2
done
echo "HTTP ${head_code}"
[[ "${head_code}" == "200" ]] || { echo "FAIL: HEAD /install must be 200"; exit 2; }

echo "==> GET /install"
get_code="$(curl -sS -o /dev/null -w "%{http_code}" "${BASE_URL}/install?${INSTALL_QS}")"
echo "HTTP ${get_code}"
[[ "${get_code}" == "200" ]] || { echo "FAIL: GET /install must be 200"; exit 3; }

echo "==> POST /install"
post_code="$(curl -sS -o /tmp/install_post_check.json -w "%{http_code}" -X POST "${BASE_URL}/install?${INSTALL_QS}")"
echo "HTTP ${post_code}"
if [[ "${post_code}" != "200" && "${post_code}" != "302" && "${post_code}" != "400" ]]; then
  echo "FAIL: POST /install must be 200/302/400, got ${post_code}"
  exit 4
fi

echo "==> Response sample"
head -n 20 /tmp/install_post_check.json || true
echo "OK: install flow endpoints are reachable and consistent."
