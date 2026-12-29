#!/usr/bin/env bash
# Replaces every payments-api pod while a client keeps calling, and counts the answers.
# 200 is a good answer. 000 means nobody answered.
set -euo pipefail

kubectl exec client -- sh -c '
  end=$(($(date +%s) + 30))
  while [ $(date +%s) -lt $end ]; do
    curl -s -m 2 -o /dev/null -w "%{http_code}\n" http://payments-api/readyz
    sleep 0.05
  done | sort | uniq -c' &

sleep 2
kubectl rollout restart deployment/payments-api
kubectl rollout status deployment/payments-api
wait
