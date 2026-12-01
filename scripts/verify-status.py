#!/usr/bin/env python3
"""校验 STATUS.yaml 的项目字段契约（conventions.md §10）。

- 每个带 `submodule` 的项目必须有 source / build / tests / phase / blocked_by。
- blocked_by 必须是列表，且每项在顶层 blockers 里登记。
- blockers 每个键必须出现在 docs/04-risks-and-gaps.md 的「阻塞项编号对照」表里，反之亦然。
"""

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ('source', 'build', 'tests', 'phase', 'blocked_by')
GENERATED = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+08:00$')


def main():
    status = yaml.safe_load((ROOT / 'STATUS.yaml').read_text(encoding='utf-8'))
    risks = (ROOT / 'docs' / '04-risks-and-gaps.md').read_text(encoding='utf-8')
    errors = []

    if not GENERATED.match(str(status.get('generated_at', ''))):
        errors.append(f"generated_at 格式不符: {status.get('generated_at')!r}")

    blockers = status.get('blockers') or {}
    section = re.search(r'^## 阻塞项编号对照\n(.*?)(?=^## )', risks, re.M | re.S)
    if not section:
        errors.append('docs/04-risks-and-gaps.md 缺少「阻塞项编号对照」')
        documented = set()
    else:
        documented = set(re.findall(r'^\| `([^`]+)` \|', section.group(1), re.M))

    for key in sorted(set(blockers) - documented):
        errors.append(f'blockers.{key} 未登记到 docs/04 的编号对照')
    for key in sorted(documented - set(blockers)):
        errors.append(f'docs/04 编号对照含 {key}，STATUS.yaml blockers 没有')

    checked = 0
    for name, project in status['projects'].items():
        if 'submodule' not in project:
            continue
        checked += 1
        for field in REQUIRED:
            if field not in project:
                errors.append(f'projects.{name}: 缺 {field}')
        blocked = project.get('blocked_by', [])
        if not isinstance(blocked, list):
            errors.append(f'projects.{name}.blocked_by 必须是列表')
            continue
        for item in blocked:
            if item not in blockers:
                errors.append(f'projects.{name}.blocked_by 引用了未登记的 {item}')

    for line in errors:
        print(f'FAIL  {line}')
    if errors:
        print(f'\n{len(errors)} 项失败（检查了 {checked} 个组件项目、{len(blockers)} 个阻塞项）')
        return 1
    print(f'STATUS 契约通过（{checked} 个组件项目、{len(blockers)} 个阻塞项）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
