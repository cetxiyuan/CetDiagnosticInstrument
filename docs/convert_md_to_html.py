#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown → HTML 批量转换脚本
按 CLAUDE.md [HTML 文档要求] 生成规范 HTML 文档
输出目录: docs/html/
"""

import sys, io, os, re, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ── 依赖检查 ──────────────────────────────────────────────
try:
    import markdown
except ImportError:
    print("缺少 markdown 库，请运行: pip install markdown")
    sys.exit(1)

# ── 路径配置 ──────────────────────────────────────────────
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR     = SCRIPT_DIR                          # docs/
OUT_DIR      = os.path.join(SCRIPT_DIR, 'html')   # docs/html/
ASSETS_DIR   = os.path.join(OUT_DIR, 'assets')

MD_FILES = [
    'CetDiagnosticInstrument_API参考.md',
    'CetDiagnosticInstrument_构建与运行指南.md',
    'CetDiagnosticInstrument_维护者指南.md',
    'CetDiagnosticInstrument_架构设计.md',
]

os.makedirs(OUT_DIR,    exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

# ── Frontmatter 解析 ──────────────────────────────────────
def strip_frontmatter(text):
    """返回 (title_from_frontmatter_or_None, body_text)"""
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.DOTALL)
    title = None
    if m:
        fm = m.group(1)
        tm = re.search(r'^title\s*:\s*(.+)$', fm, re.MULTILINE)
        if tm:
            title = tm.group(1).strip().strip('"\'')
        text = text[m.end():]
    return title, text

# ── Markdown 预处理（修复常见格式错误）─────────────────────
def fix_markdown(text):
    lines = text.split('\n')
    fixed = []
    in_code = False
    fence_count = 0
    for line in lines:
        if re.match(r'^```', line):
            in_code = not in_code
            fence_count += 1 if in_code else -1
        if not in_code:
            # 修复标题：#标题 → # 标题（保留已有空格）
            line = re.sub(r'^(#{1,6})([^ #\n])', r'\1 \2', line)
            # 修复列表：-条目 → - 条目
            line = re.sub(r'^(\s*)-([^ \-\n])', r'\1- \2', line)
        fixed.append(line)
    # 修复未闭合代码块
    if in_code:
        fixed.append('```')
    return '\n'.join(fixed)

# ── 图片路径处理 ──────────────────────────────────────────
def process_images(text, src_md_dir, out_html_path):
    """将相对路径图片复制到 assets/，更新 HTML img src"""
    def replace_img(m):
        src = m.group(1)
        if src.startswith('http://') or src.startswith('https://') or src.startswith('data:'):
            return m.group(0)
        abs_src = os.path.normpath(os.path.join(src_md_dir, src))
        if os.path.exists(abs_src):
            rel_sub = os.path.relpath(abs_src, DOCS_DIR)
            dst_name = rel_sub.replace(os.sep, '_')
            dst_path = os.path.join(ASSETS_DIR, dst_name)
            shutil.copy2(abs_src, dst_path)
            # 相对于 out_html_path → assets/
            rel_to_html = os.path.relpath(dst_path, os.path.dirname(out_html_path))
            return f'src="{rel_to_html.replace(os.sep, "/")}"'
        return m.group(0)
    return re.sub(r'src="([^"]+)"', replace_img, text)

# ── HTML 模板 ─────────────────────────────────────────────
HTML_TEMPLATE = '''\
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="stylesheet"
  href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/cpp.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/javascript.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/json.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/yaml.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/xml.min.js"></script>
<style>
/* ── 页面基础 ── */
*, *::before, *::after {{ box-sizing: border-box; }}
body {{
  margin: 0;
  padding: 0;
  background: #fafafa;
  color: #1e2a3e;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
               "Helvetica Neue", Arial, "Noto Sans SC", sans-serif;
  font-size: 15px;
  line-height: 1.75;
}}
#page-wrap {{
  max-width: 1000px;
  margin: 0 auto;
  padding: 32px 24px 64px;
}}

/* ── 顶部工具栏 ── */
#toolbar {{
  display: flex;
  justify-content: flex-end;
  margin-bottom: 20px;
}}
#btn-copy-all {{
  padding: 6px 16px;
  background: #3b82f6;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: background 0.2s;
}}
#btn-copy-all:hover {{ background: #2563eb; }}

/* ── 标题 ── */
#doc-content h1 {{ font-size: 1.9em; border-bottom: 2px solid #e2e8f0;
  padding-bottom: 8px; margin-top: 0; color: #1e2a3e; }}
#doc-content h2 {{ font-size: 1.45em; border-bottom: 1px solid #e2e8f0;
  padding-bottom: 4px; margin-top: 2em; color: #1e2a3e; }}
#doc-content h3 {{ font-size: 1.2em; margin-top: 1.6em; color: #2d3748; }}
#doc-content h4 {{ font-size: 1.05em; margin-top: 1.4em; color: #2d3748; }}

/* ── 段落 & 列表 ── */
#doc-content p  {{ margin: 0.8em 0; }}
#doc-content ul, #doc-content ol {{ padding-left: 1.6em; margin: 0.6em 0; }}
#doc-content li {{ margin: 0.3em 0; }}

/* ── 表格 ── */
#doc-content table {{
  width: 100%; border-collapse: collapse;
  margin: 1.2em 0; font-size: 0.93em;
  background: #f6f8fa;
}}
#doc-content th {{
  background: #edf2f7; color: #2d3748;
  padding: 8px 12px; text-align: left;
  border: 1px solid #e2e8f0;
}}
#doc-content td {{
  padding: 7px 12px; border: 1px solid #e2e8f0; vertical-align: top;
}}
#doc-content tr:nth-child(even) td {{ background: #f0f4f8; }}

/* ── 引用块 ── */
#doc-content blockquote {{
  margin: 1em 0; padding: 10px 16px;
  background: #f0f4f8; border-left: 4px solid #3b82f6;
  color: #3b3f46; border-radius: 0 4px 4px 0;
}}

/* ── 行内代码（覆盖 hljs 深色主题） ── */
#doc-content code:not(pre code) {{
  background: #f0f4f8 !important;
  color: #c7254e !important;
  padding: 2px 5px;
  border-radius: 4px;
  font-size: 0.88em;
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
}}

/* ── 代码块容器 ── */
#doc-content pre {{
  position: relative;
  border-radius: 8px;
  margin: 1.2em 0;
  overflow-x: auto;
}}
/* 默认浅色文字兜底（hljs 未能识别时） */
#doc-content pre code {{
  color: #abb2bf;
  font-size: 0.88em;
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
  display: block;
  padding: 1em 1.2em;
}}

/* ── 代码块复制按钮 ── */
.code-copy-btn {{
  position: absolute;
  top: 8px; right: 8px;
  background: rgba(255,255,255,0.12);
  color: #cdd6f4;
  border: 1px solid rgba(255,255,255,0.18);
  border-radius: 4px;
  padding: 2px 8px;
  font-size: 11px;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s, background 0.2s;
  white-space: nowrap;
}}
#doc-content pre:hover .code-copy-btn {{ opacity: 1; }}
.code-copy-btn:hover {{ background: rgba(255,255,255,0.22); }}

/* ── 水平线 ── */
#doc-content hr {{
  border: none; border-top: 1px solid #e2e8f0; margin: 2em 0;
}}

/* ── 图片 ── */
#doc-content img {{
  max-width: 100%; border-radius: 6px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.12);
}}

/* ── 页脚 ── */
#doc-footer {{
  margin-top: 48px;
  padding-top: 16px;
  border-top: 1px solid #e2e8f0;
  text-align: center;
  font-size: 12px;
  color: #94a3b8;
}}

/* ── 复制提示浮层 ── */
#copy-toast {{
  position: fixed;
  bottom: 32px; left: 50%; transform: translateX(-50%);
  background: #1e293b; color: #f1f5f9;
  padding: 10px 20px; border-radius: 8px;
  font-size: 13px; pointer-events: none;
  opacity: 0; transition: opacity 0.3s;
  z-index: 9999;
}}
#copy-toast.show {{ opacity: 1; }}

/* ── 响应式 ── */
@media (max-width: 640px) {{
  #page-wrap {{ padding: 16px 14px 48px; }}
  #doc-content h1 {{ font-size: 1.5em; }}
  #doc-content h2 {{ font-size: 1.25em; }}
}}
</style>
</head>
<body>
<div id="page-wrap">
  <div id="toolbar">
    <button id="btn-copy-all">📄 复制全文</button>
  </div>
  <div id="doc-content">
{body}
  </div>
  <div id="doc-footer">📄 文档转换 · 笔名 CetXiyuan</div>
</div>

<div id="copy-toast"></div>

<script>
// ── 初始化 highlight.js ──────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {{
  hljs.highlightAll();

  // ── 为每个代码块注入复制按钮 ─────────────────────────
  document.querySelectorAll('#doc-content pre').forEach(function(pre) {{
    var btn = document.createElement('button');
    btn.className = 'code-copy-btn';
    btn.textContent = '📋 复制';
    btn.addEventListener('click', function() {{
      var code = pre.querySelector('code');
      var text = code ? code.innerText : pre.innerText;
      navigator.clipboard.writeText(text).then(function() {{
        btn.textContent = '✅ 已复制';
        setTimeout(function() {{ btn.textContent = '📋 复制'; }}, 1500);
      }}).catch(function() {{
        // 降级方案
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select(); document.execCommand('copy');
        document.body.removeChild(ta);
        btn.textContent = '✅ 已复制';
        setTimeout(function() {{ btn.textContent = '📋 复制'; }}, 1500);
      }});
    }});
    pre.appendChild(btn);
  }});

  // ── 全文复制 ─────────────────────────────────────────
  document.getElementById('btn-copy-all').addEventListener('click', function() {{
    var content = document.getElementById('doc-content');
    // 收集纯文本，保留代码块缩进
    var fullText = extractText(content);
    navigator.clipboard.writeText(fullText).then(function() {{
      showToast('✅ 已复制全文');
    }}).catch(function() {{
      var ta = document.createElement('textarea');
      ta.value = fullText;
      ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select(); document.execCommand('copy');
      document.body.removeChild(ta);
      showToast('✅ 已复制全文');
    }});
  }});

  function extractText(node) {{
    var buf = [];
    node.childNodes.forEach(function(n) {{
      if (n.nodeType === Node.TEXT_NODE) {{
        buf.push(n.textContent);
      }} else if (n.nodeName === 'PRE') {{
        var code = n.querySelector('code');
        buf.push('\\n' + (code ? code.innerText : n.innerText) + '\\n');
      }} else if (n.classList && n.classList.contains('code-copy-btn')) {{
        // 跳过复制按钮
      }} else {{
        buf.push(extractText(n));
        if (['P','H1','H2','H3','H4','H5','H6','LI','TR','BLOCKQUOTE']
            .indexOf(n.nodeName) !== -1) {{
          buf.push('\\n');
        }}
      }}
    }});
    return buf.join('');
  }}

  function showToast(msg) {{
    var t = document.getElementById('copy-toast');
    t.textContent = msg;
    t.classList.add('show');
    setTimeout(function() {{ t.classList.remove('show'); }}, 2000);
  }}
}});
</script>
</body>
</html>
'''

# ── Markdown 扩展配置 ─────────────────────────────────────
MD_EXTENSIONS = [
    'markdown.extensions.tables',
    'markdown.extensions.fenced_code',
    'markdown.extensions.codehilite',
    'markdown.extensions.toc',
    'markdown.extensions.nl2br',
    'markdown.extensions.sane_lists',
]
MD_EXT_CONFIGS = {
    'markdown.extensions.codehilite': {
        'use_pygments': False,   # 交给前端 hljs 处理，避免 pygments 依赖
        'css_class': '',
    },
    'markdown.extensions.toc': {
        'title': '',
    },
}

# ── 转换单个文件 ──────────────────────────────────────────
def convert(md_filename):
    src_path = os.path.join(DOCS_DIR, md_filename)
    base     = os.path.splitext(md_filename)[0]
    out_path = os.path.join(OUT_DIR, base + '.html')

    with open(src_path, 'r', encoding='utf-8') as f:
        raw = f.read()

    fm_title, body_md = strip_frontmatter(raw)
    body_md = fix_markdown(body_md)

    # 从首行 h1 提取标题（fallback）
    h1_match = re.search(r'^#\s+(.+)$', body_md, re.MULTILINE)
    page_title = fm_title or (h1_match.group(1).strip() if h1_match else base)

    # Markdown → HTML
    md = markdown.Markdown(extensions=MD_EXTENSIONS,
                            extension_configs=MD_EXT_CONFIGS)
    body_html = md.convert(body_md)

    # 处理图片路径
    body_html = process_images(body_html,
                               src_md_dir=DOCS_DIR,
                               out_html_path=out_path)

    # 注入 HTML 模板
    html = HTML_TEMPLATE.format(
        title=page_title,
        body=body_html,
    )

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f'  ✓ {md_filename}  →  html/{base}.html')

# ── 主流程 ────────────────────────────────────────────────
def main():
    print(f'输出目录: {OUT_DIR}')
    print()
    ok = 0
    for fn in MD_FILES:
        src = os.path.join(DOCS_DIR, fn)
        if not os.path.exists(src):
            print(f'  ✗ 文件不存在，跳过: {fn}')
            continue
        try:
            convert(fn)
            ok += 1
        except Exception as e:
            print(f'  ✗ 转换失败 {fn}: {e}')
    print()
    print(f'完成：{ok}/{len(MD_FILES)} 个文件转换成功。')

if __name__ == '__main__':
    main()
