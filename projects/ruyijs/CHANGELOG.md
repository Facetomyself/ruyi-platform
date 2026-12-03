# RuyiJS 内部版 变更记录

## 2026-11-19 — 建仓，完成首轮结构与状态梳理

- 新增本项目文档与结构规划
- 状态定级写入 `STATUS.yaml`
- 校验脚本落地（`scripts/verify-*`）
- 未决项登记到 `docs/04-risks-and-gaps.md`

## 2026-12-03 — Mac mini M4 Darwin ARM64 native build checkpoint

- Verified on `home-macmini` (`mengmadeMac-mini.local`, macOS 26.5.2, arm64): Firefox 159 SpiderMonkey donor `dist/bin/js` is a native arm64 Mach-O and the JS smoke `6*7` returned `42`.
- Mac workspace is separated under `~/ruyi/sources`, `~/ruyi/builds`, `~/ruyi/runtimes`, `~/ruyi/packages`, `~/ruyi/receipts`, and `~/ruyi/tmp`; donor source/objdir remain outside the internal source checkout.
- Darwin AF_UNIX frame roundtrip and C ABI export smoke passed. Internal Darwin preparation is maintained in `Facetomyself/ruyijs-inner` branch `dev/arm-maintenance`.
- Native Necko core built at `dist/necko_tls/libnecko_core.dylib`; Mach-O arm64, dependencies and `_necko_*` exports verified. SHA256: `d29528e4d70eef891b1aa4b01590b6cd341019ef44ee8161f8e1ea1a372a3864`.
- Native Necko QUIC built at `dist/necko_tls/libnecko_quic.dylib`; Mach-O arm64, `necko_quic_init`, `necko_quic_version`, `necko_quic_call`, and `necko_quic_set_decoder` verified. SHA256: `6bea8aef502120a87b33e3e241f2a7e5a37e0f87821f0f2cf531885be1828472`.
- Full Darwin `dist/js` is not promoted: final shell link still requires private ECDSA/ECDH and complete CoreText metrics/glyph implementations. Runtime lock, installed smoke, and release package remain open.

## 2026-12-03 — Native Necko ABI smoke

- On `home-macmini`, `ctypes.CDLL` loaded the arm64 Necko core and QUIC libraries. Three core exports and four QUIC exports loaded; `necko_quic_version()` returned `neqo-0.32.0/nss-3.131`.
- Receipt: `~/ruyi/receipts/ruyijs-inner/darwin-necko-native.json`. Full RuyiJS shell/runtime acceptance remains open.

## 2026-12-03 — Darwin candidate release lock and verification plan

- Added candidate-only lock and gate plan in `ruyijs-inner/ci/darwin_arm64/`; it binds Firefox 159 commit, host, arm64 Necko core/QUIC hashes, required shell/runtime smoke, isolated install, and SHA256 inventory gates.
- Candidate status remains `candidate-not-releasable` while ECDSA/ECDH, complete CoreText metrics/glyph support, ImageIO animation parity, and full `dist/js` link remain open.

## 2026-12-03 — Darwin GlyphMask probe and native receipt refresh

- Mac SDK CoreText/CoreGraphics probe passed for `CTFontCreatePathForGlyph` and an A8 `CGBitmapContext`; this validates the intended Darwin GlyphMask implementation surface without claiming glyph raster parity.
- Native artifact receipt refreshed at `~/ruyi/receipts/ruyijs-inner/darwin-native-artifacts.json`. Complete shell link and WebCrypto/CoreText smoke remain open.

## 2026-12-03 — Candidate lock source identity correction

- Candidate Darwin lock now binds `source_tree` to maintained branch commit `19aaee7` (the native receipt/probe checkpoint) instead of an earlier documentation-only commit. Status remains `candidate-not-releasable` until the shell and smoke gates pass.

## 2026-12-03 — Candidate lock latest source binding

- Candidate lock `source_tree` now points to maintained source commit `9a1fc2c`, the commit immediately preceding this lock correction. Candidate status remains non-releasable until the full Darwin shell and smoke gates pass.

## 2026-12-03 — Darwin candidate artifact verifier

- Added `ci/darwin_arm64/verify_candidate.py` to the internal branch. Against the Mac `dist/necko_tls` directory it verified both locked native artifact hashes and reported `darwin_candidate_lock=valid`.
- The verifier preserves `candidate-not-releasable`; it does not accept a missing `dist/js` or bypass the shell/WebCrypto gates.

## 2026-12-03 — Darwin shell link and WebCrypto EC smoke

- Validated Mac scratch checkout at internal commit `718020c`: `dist/js` is Mach-O arm64, `6*7` returned `42`, `Context.eval("1+1")` returned `2`, `navigator.userAgent` and `typeof document` returned expected values.
- Darwin EC backend fixed-vector suite passed: 72 checks and OpenSSL cross-verification. P-256 ECDSA generate/sign/verify, tampered-signature rejection, P-256 ECDH both directions, and JWK export were exercised.
- The complete runtime is not promoted yet: isolated runtime staging/install and promise-level WebCrypto smoke remain open; candidate lock stays `candidate-not-releasable`.

## 2026-12-03 — Complete Darwin shell and runtime candidate

- Validated internal commit `718020c` on Mac: `dist/js` is Mach-O arm64; JS smoke `6*7 -> 42`; Context eval `1+1 -> 2`; Firefox 159 user agent and DOM object checks passed; crypto/subtle/digest APIs are present.
- Darwin EC suite passed 72 fixed-vector/cross-verification checks. Candidate runtime archive contains 539 entries including `dist/js`, client dylib, Necko core, Necko QUIC, and donor xpcshell. Size: `102996109` bytes. SHA256: `51ca92f759aaf38835aac9e8526c4d231987f5e89254e7a8e97048563e9ee55e`.
- Archive remains candidate-only until isolated install and promise-level WebCrypto gates complete; no production promotion is implied.

## 2026-12-03 — Darwin candidate full shell and mode-safe install

- Complete shell validated at internal commit `718020c`: arm64 `dist/js`, JS/Context/DOM/EC smoke, and 72-check EC fixed-vector suite passed.
- Candidate runtime archive: 539 entries, size `102996109`, SHA256 `51ca92f759aaf38835aac9e8526c4d231987f5e89254e7a8e97048563e9ee55e`.
- Added mode-safe installer `ci/darwin_arm64/install_runtime.py`; extracted candidate smoke restored executable modes and returned `42`. Corrected promise smoke returned `True` for AES-CBC-128 and ECDSA P-256 generation.
- Candidate artifact hashes and native ABI records remain unchanged. Promotion lock status is retained until the release lock is regenerated against the final maintained source commit.

## 2026-12-03 — Archive internal wheel 0.2.2+inner.4616211

- Archived Windows source wheel identity: `ruyijs-0.2.2+inner.4616211-py3-none-win_amd64.whl`, 47,446,245 bytes, SHA256 `887b2e5e0303bbb8964a4e67c0a4a2651a2a2a0bd6ef315b7203486d0b4f8635`.
- Inventory contains 1,581 runtime hash entries. The wheel is archived as an input/reference; its Win64 native binaries are not copied into ARM/Linux or Mac/Darwin runtime trees.
- Internal branch documentation: `docs/wheel-updates/4616211.md`; native ARM/Mac rebuild and smoke remain separate verification tasks.

## 2026-12-03 — Wheel 4616211 compatibility comparison

- Compared 62 non-vendor Python modules from the archived `0.2.2+inner.4616211` wheel against the current cross-platform source lane. The wheel adds/changes Windows-only engine and named-pipe/runtime-path behavior plus examples; the maintained lane keeps Darwin AF_UNIX and Linux POSIX implementations.
- Decision: treat the wheel as immutable Windows reference/input. Do not copy its Win64 native files into ARM/Linux or Mac/Darwin. Native updates remain separate rebuilds with platform-specific donor, toolchain and smoke receipts.

## 2026-12-03 — 4616211 ARM baseline validation and update receipt

- Existing ARM host entry `r433-host1` completed its installed `ruyijs verify` profile: runtime/DOM, Worker, SHA-256, TLS pin positive/negative, and QUIC ABI gates passed. This is a baseline check of installed R433, not a rebuild from 4616211.
- Machine-readable update receipt: `ruyijs-inner/docs/wheel-updates/4616211-update-analysis.json` (wheel SHA256 `887b2e5e0303bbb8964a4e67c0a4a2651a2a2a0bd6ef315b7203486d0b4f8635`).
- Decision remains to keep the Windows wheel as immutable input; the Win named-pipe/runtime selector and DLLs do not replace POSIX ARM or Darwin implementations. New ARM/Mac runtime promotion awaits platform-specific rebuild gates.

## 2026-12-03 — Native ARM64 and Darwin rebuild qualification

- Linux AArch64 rebuilt the shell from maintenance commit `951d7ac`, recompiling 45 affected translation units and linking 1,223 pinned objects. The separately rebuilt C ABI client and the shell passed 14 independent checks in the existing R433 consumer image.
- Darwin arm64 rebuilt and packaged commit `835b3c8`. The packaged runtime passed Context, offline DOM, Blob Worker, SHA-256 and native library load checks. All 539 archive members were hash-checked against the extracted files.
- The private maintenance branch records the two release locks and smoke receipts under `docs/wheel-updates/` at commit `d2b5b40`. The ARM evidence covers native binaries in the R433 consumer environment. The Darwin evidence covers the ZIP with maintained Python bindings supplied alongside it.
