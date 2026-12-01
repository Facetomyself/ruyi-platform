# 文档规范（conventions）

适用本仓全部 `.md` / `.yaml`。

---

## 1. 唯一权威原则

一条结论只能写在**一个**文件里。

| 结论类型 | 唯一位置 |
| --- | --- |
| 跨项目架构、关联、ABI | `docs/01-architecture.md` |
| 源码从哪来 | `docs/02-source-recovery.md` |
| 平台移植步骤 | `docs/03-linux-port.md` |
| 缺口、矛盾、待决策 | `docs/04-risks-and-gaps.md` |
| 反编译方法 | `docs/05-reverse-analysis.md` |
| 单项目结构 / 构建 / 测试 | `projects/<name>/` |
| 版本号、hash | `PINS.md` |
| 状态机 | `STATUS.yaml` |

其他文件需要这些内容时，**写链接，不复制**。

---

## 2. 每条结论必须可复现

写数字、写版本、写「可用」「不可用」，必须紧跟一条能跑的命令。

```markdown
`libnecko_core.so` 要求 glibc 2.38。

    objdump -T native/linux_x86_64/libnecko_core.so | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1
```

反例（禁止）：

```markdown
`libnecko_core.so` 要求较新的 glibc。      ← 没有具体值，没有命令
```

---

## 3. 未知项必须显式标记

三档，不许留空，不许猜：

| 标记 | 含义 | 何时用 |
| --- | --- | --- |
| `Unknown` | 不知道，也没计划马上查 | 外部信息缺失 |
| `To be confirmed` | 有线索，待验证 | 反编译中、待实测 |
| `Not yet documented` | 已确认存在，但还没写 | 有实物没整理 |

反编译进行中的模块**必须**标 `To be confirmed` 并附进度（例如「3/74 开关定位完成」）。

---

## 4. 三元组可追溯

任何二进制、任何构建产物，必须能回答三个问题：

1. **Firefox commit** 是什么
2. **ff-ruyijs commit** 是什么
3. **产物 sha256** 是什么

缺一个就是不可追溯，必须标 `Unknown` 并列入 `docs/04-risks-and-gaps.md`。

已知实例：

| 产物 | Firefox | ff-ruyijs | sha256 |
| --- | --- | --- | --- |
| `+inner.492ee47` | `9a2dc53c`（SOURCE_NOTICE） | Unknown | `a7be9c4a…` |
| `+inner.20261101191032` | Unknown | `aa255fbb`（base_commit，但 working_tree 不干净） | `e3243d9b…` |

---

## 5. 二进制不入 git

| 类型 | 入库 | 例外条件 |
| --- | --- | --- |
| 原生库 `.so/.dll/.dylib` | ✅ | 唯一例外，见下 |
| wheel / zip / 安装包 | ❌ | 唯一例外：回执原件包，见下 |
| 反编译产物（`.idb`、dump、`.asm`） | ❌ | 无，可再生 |
| Firefox 源码 | ❌ | 无，靠 submodule |
| 测试样本（真实 trace 的 jsonl） | ❌ | 脱敏后且 < 100 KB 可考虑 |

### 回执原件包例外

下列三个 zip 是回执脚本按 sha256 引用的原始证据，体积各小于 400 KB，允许入库；其余 zip、wheel、安装包一律不入库。新增同类文件前，先在所属回执目录的 README 登记用途和校验脚本。

| 文件 | 校验入口 |
| --- | --- |
| `artifacts/receipts/trace-linux-gap-closure-v1/candidate-002-originals.zip` | `verify_candidate_002.py` |
| `artifacts/receipts/trace-linux-gap-closure-v1/patched-websocket/amd64-originals.zip` | `patched-websocket/verify.py` |
| `artifacts/receipts/trace-linux-gap-closure-v1/patched-websocket/arm64-originals.zip` | `patched-websocket/verify.py` |

### 原生库入库的额外规则

1. 每个平台目录**只允许一份**，不允许 `libnecko_core.so.131` / `.132` 并存。
2. 换代必须**整目录替换**，并同时更新 `PINS.md` 与 `STATUS.yaml`。
3. 库里必须带 `SHA256SUMS` 与 `provenance.json`（记录来源 wheel 的 sha256）。
4. 新增平台前先在 `docs/03-linux-port.md` 记录必要性，不得先斩后奏。

---

## 6. 修正必须留痕

被推翻的判断**不删除**，改为：

```markdown
### ~~A1 · 原判断~~ → 已降级为 B 级

**初版误判**。<证据>

- 原结论：...
- 更正后：...
- 原因：...
```

并在 `docs/04-risks-and-gaps.md` 末尾的「更正记录」表里加一行。

**不允许**静默修改一个已经发布的结论。

---

## 7. 路径与命令

- 文档正文里的路径用**相对仓库根**（`docs/03-linux-port.md`、`submodules/ruyihttp/native/`）。
- 只有可执行命令块里才用绝对路径，且必须能直接复制运行。
- 本仓文档不写 DSH 主机上的本机路径。克隆位置、证据根用 `[占位符]` 表示，实际路径留在维护主机的操作员手册。
- 开发、构建与测试发生在哪台机器，见 §13。

---

## 8. Markdown 约定

| 元素 | 规则 |
| --- | --- |
| 文件命名 | 小写 + 连字符，数字前缀表示顺序（`01-architecture.md`） |
| 一级标题 | 每文件仅一个，与文件名语义一致 |
| 表格 | 用于矩阵、清单；不用于长段落 |
| 代码块 | 必须标语言；shell 用 `bash`，占位符用 `[占位符]` 前缀 |
| 内部链接 | 相对路径，且必须能解析（有校验脚本） |

链接校验：

```bash
python3 scripts/verify-links.py
```

---

## 9. CHANGELOG 格式

`projects/<name>/CHANGELOG.md`，新条目在最上：

```markdown
## YYYY-MM-DD — <一句话标题>

- 改了什么
- 为什么改（发现什么问题）
- 校验方式（跑了什么命令、结果如何）
```

---

## 10. STATUS.yaml 契约

机器可读状态。每个带 `submodule` 的项目必须有下列五个键：

```yaml
generated_at: "YYYY-MM-DDTHH:MM:SS+08:00"
projects:
  <name>:
    source: <complete | partial | missing，或按子项分列的映射>
    build: <字符串，或按平台分列的映射>
    tests: <"通过数/总数"，或说明实际验收范围的字符串>
    phase: <当前阶段>
    blocked_by: [<阻塞项 id>]
```

- `build` 与 `tests` 允许字符串或映射。组件按平台、按架构分别验收，一个枚举值写不下；写映射时每个值要带验收范围。
- `tests` 只有真的有计数时才写 `N/M`，其余写验收范围，不写 `none` 充数。
- `blocked_by` 只能引用顶层 `blockers` 的键，这些键在 `docs/04-risks-and-gaps.md` 的「阻塞项编号对照」里登记。
- 校验：`python3 -B scripts/verify-status.py`。

---

## 11. 提交规范

```
docs(<area>): <祈使句摘要>

<为什么这文档是旧的 / 新增了什么结论>
```

`area` 取值：`architecture` / `recovery` / `linux` / `risks` / `reverse` / `pins` / `status` / `project:<name>`

示例：

```
docs(linux): 更正 ruyijs Python 层为上游已实现，工作量从重写降为合入

初版判断 _pipe.py 是 Windows 独占需重写 127 行。复查 ff-ruyijs 0.4.1
发现上游 _pipe.py 已 208 行且含 AF_UNIX 分支，内部 wheel 只是旧快照。
同步更新 01-architecture、02-source-recovery、03-linux-port、04-risks。
```

---

## 12. 提交前自检

```bash
./scripts/verify-pins.sh           # pin 一致性
python3 scripts/verify-manifests.py # 发布物 hash 与记录一致
python3 scripts/verify-links.py     # 内部链接可解析
git diff --cached | grep -Ei 'token|secret|password|BEGIN .*PRIVATE'   # 必须无输出
bash scripts/verify-ci.sh           # 仓库层一次跑完：目录、STATUS、链接、清单、测试
```

以上全过才能 commit。校验一律用 `python3 -B` 或设置 `PYTHONDONTWRITEBYTECODE=1`：干净检出里出现 `__pycache__` 会让维护主机的验收入口以“忽略输入不符”拒绝运行。

---

## 13. 开发、构建与测试的位置

DSH 主机（`oracle-dsh`）只做备份和 SSH 发令。平台与各组件的编辑、拉取、提交、构建、安装依赖、基准和测试，在原生维护主机上完成。

| 架构 | 维护主机 | 用途 |
| --- | --- | --- |
| ARM64 | `oracle-reverse-dev`（用户 `ubuntu`） | ARM64 开发与验收，完整证据门禁 `--full`，私有证据保管，发布管理 |
| AMD64 | `host185` | 原生 x86-64 开发、构建，仓内门禁 `--repo` |
| macOS、Windows | 对应平台的 CI 或验收机器 | 原生资格单独验收，不借用上面两台 |

1. DSH 上的平台副本只保留源码与文档层面的文件：父仓已跟踪的文档、脚本、测试、项目入口和回执。不检出六个一级子模块，不放二进制、wheel、反编译中间产物、构建目录和缓存。
2. 在 DSH 上不拉取、不编辑、不提交、不构建，不跑基准和开发测试。允许 SSH 发令和读取备份元数据。
3. 提交、推送和读回在维护主机上完成。具体路径、访问材料和操作员手册留在维护主机，不写进本仓。
4. 提交或升 pin 之前，在维护主机运行 §12 的自检。完整证据门禁只在 ARM 主机运行，因为仓外原件保存在那里。
5. 组件提交或主机迁移不等于激活生产运行时。`current` 与回滚指针保持原样。

决策记录见 [ADR 0006](docs/adr/0006-development-hosts.md)。
