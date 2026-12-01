#!/usr/bin/env bash
# 仓库层校验：只用父仓内容，不需要子模块检出、外部证据或网络。
# 默认带 --catalog 层；子模块已检出时再加跑依赖子模块的测试。
# 退出码：0 全过；1 有失败。
set -uo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 PYTHONOPTIMIZE=0

fail=0
step() { printf '\n== %s ==\n' "$1"; }
run()  { "$@" || { printf 'FAIL: %s\n' "$*"; fail=1; }; }

step 'catalog：gitlink、STATUS、.gitmodules、PINS'
run bash scripts/verify-pins.sh --catalog
step 'STATUS 契约'
run python3 -B scripts/verify-status.py
step '内部链接'
run python3 -B scripts/verify-links.py --skip-uninitialized-submodules
step '发布物清单'
run python3 -B scripts/verify-manifests.py

# 依赖子模块检出的测试：六个组件都在才跑，否则单列跳过原因。
need=(ff-ruyijs ruyi-mcp ruyidom ruyihttp ruyijs ruyitrace)
missing=()
for m in "${need[@]}"; do [[ -e submodules/$m/.git ]] || missing+=("$m"); done
step '测试'
if (( ${#missing[@]} == 0 )); then
  run python3 -B -m unittest discover -s tests
else
  printf '仅跑不依赖子模块的测试；未检出：%s\n' "${missing[*]}"
  run python3 -B -m unittest \
    tests.test_arm64_proof tests.test_manifest_summary tests.test_ruyihttp_public_release \
    tests.test_trace_desktop_seat_held tests.test_trace_electron_owner_d tests.test_trace_gap_prereleases \
    tests.test_trace_linux_gap_v1 tests.test_trace_native_beta_publication tests.test_trace_native_ws_v2 \
    tests.test_trace_site tests.test_verification_tiers
fi

echo
(( fail == 0 )) && echo 'verify-ci: PASS' || echo 'verify-ci: FAIL'
exit "$fail"
