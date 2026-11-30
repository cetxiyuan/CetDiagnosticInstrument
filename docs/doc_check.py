#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
docs/doc_check.py —— 「🔍 全量审核协议」确定性检查（铁律③ 落地）

把"能机器查的"从人眼抽样里拿出来。输出 ✅ 通过（0 项 🔴）才算收尾。

覆盖：
  A  md↔html 配对（双向）
  B  convert_md_to_html.py 的 MD_FILES == docs/*.md 实际集合
  C  版本一致（version.h ↔ .iss MyAppVersion）
  D  内链方向（md 内链 → .md；html 内链 → .html）
  E  格式（代码块围栏闭合、表格列数一致、相邻重复行）
  F  旧值/版本标识残留（已知旧标识；CDSI###/CetDiagnosticInstrument### 须与 version.h 一致）
  G  编码（*.md 必须 UTF-8，对齐 .gitattributes）
  H  .iss 源目录/主程序存在

用法:  python docs/doc_check.py
退出码: 0 = 无 🔴；1 = 有 🔴
零依赖: 仅标准库。
"""

import sys, io, os, re

# Windows 终端默认 GBK，强制 UTF-8 输出
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
except Exception:
    pass

# ── 路径 ──────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))       # docs/
ROOT       = os.path.dirname(SCRIPT_DIR)                       # 项目根
DOCS_DIR   = SCRIPT_DIR
HTML_DIR   = os.path.join(DOCS_DIR, 'html')
SRC_DIR    = os.path.join(ROOT, 'CetDiagnosticInstrument')

VERSION_H = os.path.join(SRC_DIR, 'version.h')
ISS       = os.path.join(ROOT, 'CetDiagnosticInstrument-Setup',
                         'CetDiagnosticInstrument.iss')
CONVERT   = os.path.join(DOCS_DIR, 'convert_md_to_html.py')
README    = os.path.join(ROOT, 'README.md')

# ── F：已知旧值残留（按需追加）────────────────────────────
# 注意：F 只扫描 docs/*.md，不扫 CLAUDE.md（规则文件）。
STALE_TOKENS = ['CetSScom']

errors = []   # (code, msg)  🔴 阻断
warns  = []   # (code, msg)  ⚠️ 告警（不计入失败）

def err(code, msg):  errors.append((code, msg))
def warn(code, msg): warns.append((code, msg))


def read(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        return f.read()


def list_md():
    return sorted(f for f in os.listdir(DOCS_DIR)
                  if f.endswith('.md') and os.path.isfile(os.path.join(DOCS_DIR, f)))


def list_html():
    if not os.path.isdir(HTML_DIR):
        return []
    return sorted(f for f in os.listdir(HTML_DIR) if f.endswith('.html'))


# ── A 配对 ────────────────────────────────────────────────
def check_a():
    mds   = {os.path.splitext(f)[0] for f in list_md()}
    htmls = {os.path.splitext(f)[0] for f in list_html()}
    for b in sorted(mds - htmls):
        err('A', f'缺少 html 配对: docs/{b}.md → docs/html/{b}.html')
    for b in sorted(htmls - mds):
        err('A', f'孤立 html: docs/html/{b}.html 无对应 docs/{b}.md')


# ── B 清单 ────────────────────────────────────────────────
def check_b():
    if not os.path.exists(CONVERT):
        err('B', 'convert_md_to_html.py 不存在')
        return
    txt = read(CONVERT)
    m = re.search(r'MD_FILES\s*=\s*\[(.*?)\]', txt, re.DOTALL)
    if not m:
        err('B', 'convert_md_to_html.py 未找到 MD_FILES 列表')
        return
    listed = set(re.findall(r"['\"]([^'\"]+\.md)['\"]", m.group(1)))
    actual = set(list_md())
    for f in sorted(listed - actual):
        err('B', f'MD_FILES 列了不存在的文件: {f}')
    for f in sorted(actual - listed):
        err('B', f'docs/ 存在但 MD_FILES 未列: {f}（不会生成 html）')


# ── C 版本（version.h ↔ .iss）─────────────────────────────
def check_c():
    if not os.path.exists(VERSION_H):
        err('C', f'version.h 未找到: {VERSION_H}')
        return
    vh_txt = read(VERSION_H)

    def g(k):
        m = re.search(r'#define\s+' + k + r'\s+\(?\s*(\d+)', vh_txt)
        return m.group(1) if m else None

    parts = (g('VER_MAJOR'), g('VER_MINOR'), g('VER_MICRO'))
    if None in parts:
        err('C', 'version.h 未解析到 VER_MAJOR/VER_MINOR/VER_MICRO')
        return
    ver = '.'.join(parts)

    if not os.path.exists(ISS):
        warn('C', f'.iss 未找到: {ISS}')
        return
    m = re.search(r'#define\s+MyAppVersion\s+"([^"]+)"', read(ISS))
    if not m:
        err('C', 'iss 未找到 MyAppVersion')
    elif m.group(1) != ver:
        err('C', f'版本不一致: version.h={ver} vs .iss MyAppVersion={m.group(1)}')


# ── D 内链方向 ────────────────────────────────────────────
def check_d():
    # md 内链应指向 .md
    for f in list_md():
        txt = read(os.path.join(DOCS_DIR, f))
        for m in re.finditer(r'\]\(([^)]+\.html[^)]*)\)', txt):
            err('D', f'docs/{f}: 内链指向 .html（md 应指向 .md）: {m.group(1)}')
    # html 内链应指向 .html
    for f in list_html():
        txt = read(os.path.join(HTML_DIR, f))
        for m in re.finditer(r'href="([^"]*\.md(?:[#?][^"]*)?)"', txt):
            err('D', f'docs/html/{f}: 内链指向 .md（html 应指向 .html）: {m.group(1)}')


# ── E 格式 ────────────────────────────────────────────────
def check_e():
    for f in list_md():
        lines = read(os.path.join(DOCS_DIR, f)).split('\n')

        # 代码块围栏闭合
        fences = sum(1 for ln in lines if re.match(r'^\s*```', ln))
        if fences % 2 != 0:
            err('E', f'docs/{f}: 代码块围栏未闭合（``` 出现 {fences} 次，应为偶数）')

        # 表格列数一致（代码块内跳过）
        in_code = False
        table_pipes = None
        for i, ln in enumerate(lines, 1):
            if re.match(r'^\s*```', ln):
                in_code = not in_code
                table_pipes = None
                continue
            if in_code:
                continue
            s = ln.strip()
            if s.startswith('|') and s.endswith('|') and len(s) > 1:
                n = s.count('|')
                if table_pipes is None:
                    table_pipes = n
                elif n != table_pipes:
                    err('E', f'docs/{f}:{i}: 表格列数不一致（首行 {table_pipes} 个 |，本行 {n} 个）')
            else:
                table_pipes = None

        # 相邻重复行（非空）
        prev = None
        for i, ln in enumerate(lines, 1):
            if ln.strip() and ln == prev:
                err('E', f'docs/{f}:{i}: 相邻重复行: {ln.strip()[:50]}')
            prev = ln


# ── F 旧值/版本标识残留（仅扫描 docs/*.md）────────────────
def _expected_version():
    """由 version.h 推导 (三位数字, 点分版本)，如 4.7.0 → ('470', '4.7.0')。"""
    try:
        txt = read(VERSION_H)

        def g(k):
            m = re.search(r'#define\s+' + k + r'\s+\(?\s*(\d+)', txt)
            return m.group(1) if m else None

        a, b, c = g('VER_MAJOR'), g('VER_MINOR'), g('VER_MICRO')
        if None in (a, b, c):
            return None, None
        return f'{a}{b}{c}', f'{a}.{b}.{c}'
    except Exception:
        return None, None


def check_f():
    digits, dotted = _expected_version()
    for f in list_md():
        path = os.path.join(DOCS_DIR, f)
        for i, ln in enumerate(read(path).split('\n'), 1):
            for tok in STALE_TOKENS:
                if tok in ln:
                    err('F', f'docs/{f}:{i}: 旧值残留 "{tok}": {ln.strip()[:50]}')
            if digits:
                # CDSI470 / CetDiagnosticInstrument470
                for m in re.finditer(r'(?:CDSI|CetDiagnosticInstrument)(\d{3})', ln):
                    if m.group(1) != digits:
                        err('F', f'docs/{f}:{i}: 版本标识陈旧 "{m.group(0)}"'
                                 f'（当前应为 …{digits}）：{ln.strip()[:60]}')
                # git tag 形式 vX.Y.Z
                for m in re.finditer(r'[vV](\d+\.\d+\.\d+)', ln):
                    if m.group(1) != dotted:
                        err('F', f'docs/{f}:{i}: 版本号陈旧 "{m.group(0)}"'
                                 f'（当前应为 v{dotted}）：{ln.strip()[:60]}')


# ── G 编码（*.md 必须 UTF-8）──────────────────────────────
def check_g():
    targets = [(f'docs/{f}', os.path.join(DOCS_DIR, f)) for f in list_md()]
    targets.append(('README.md', README))
    for name, path in targets:
        if not os.path.exists(path):
            continue
        with open(path, 'rb') as fp:
            raw = fp.read()
        try:
            raw.decode('utf-8')
        except UnicodeDecodeError as e:
            err('G', f'{name}: 非 UTF-8（.gitattributes 要求 *.md=UTF-8）: {e}')


# ── H .iss 源目录/主程序存在 ──────────────────────────────
def check_h():
    if not os.path.exists(ISS):
        warn('H', f'.iss 未找到: {ISS}')
        return
    t = read(ISS)
    tip = re.search(r'#define\s+MyVersionTip\s+"([^"]+)"', t)
    exe = re.search(r'#define\s+MyAppExeName\s+"([^"]+)"', t)
    if not (tip and exe):
        err('H', '.iss 未找到 MyVersionTip / MyAppExeName')
        return
    p = os.path.join(ROOT, f'CetDiagnosticInstrument-{tip.group(1)}', exe.group(1))
    if not os.path.exists(p):
        err('H', f'.iss 源目录/主程序不存在: {p}')


# ── 主流程 ────────────────────────────────────────────────
def main():
    print('docs/doc_check.py — 全量审核协议确定性检查')
    print('=' * 56)
    for fn in (check_a, check_b, check_c, check_d, check_e, check_f, check_g, check_h):
        try:
            fn()
        except Exception as e:  # 单个检查异常不应中断整体
            err('?', f'{fn.__name__} 异常: {e}')

    for code, msg in warns:
        print(f'  ⚠️  [{code}] {msg}')
    for code, msg in errors:
        print(f'  🔴 [{code}] {msg}')
    print('-' * 56)

    if errors:
        print(f'❌ 未通过：{len(errors)} 项 🔴，{len(warns)} 项 ⚠️')
        return 1
    if warns:
        print(f'✅ 通过（0 项 🔴，{len(warns)} 项 ⚠️）')
    else:
        print('✅ 通过（0 项 🔴，0 项 ⚠️）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
