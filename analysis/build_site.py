#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 analysis_results.json 内联进 HTML 模板，生成自包含的可视化报告 index.html。"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs" / "analysis_results.json"
TEMPLATE = ROOT / "analysis" / "template.html"
OUT = ROOT / "index.html"

data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
html = TEMPLATE.read_text(encoding="utf-8")
html = html.replace("/*__DATA__*/", f"const DATA = {payload};")
OUT.write_text(html, encoding="utf-8")
print(f"已生成 {OUT} ({OUT.stat().st_size} bytes)")
