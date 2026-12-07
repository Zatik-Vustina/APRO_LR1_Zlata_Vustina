#!/usr/bin/env bash
set -euo pipefail

image="$1"
container="$(docker run --rm -d -p 127.0.0.1::80 "$image")"
trap 'docker rm -f "$container" >/dev/null 2>&1 || true' EXIT
port="$(docker port "$container" 80/tcp)"
base="http://$port"
curl --fail --retry 5 --retry-connrefused --silent --show-error "$base/" -o /dev/null
resources=(Builds/WebGL/Build/*.unityweb)
test "${#resources[@]}" -eq 3
for res in "${resources[@]}"; do
  name="${res##*/}"
  headers="$(curl --fail --silent --show-error --head "$base/Build/$name")"
  printf '%s\n%s\n' "$name" "$headers"
  grep -qi '^Content-Encoding: gzip' <<<"$headers"
  case "$name" in
    *.wasm.unityweb) grep -qi '^Content-Type: application/wasm' <<<"$headers" ;;
    *.framework.js.unityweb) grep -qi '^Content-Type: application/javascript' <<<"$headers" ;;
    *.data.unityweb) grep -qi '^Content-Type: application/octet-stream' <<<"$headers" ;;
    *) exit 1 ;;
  esac
done
