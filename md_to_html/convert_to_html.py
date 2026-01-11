#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import markdown
import re
from pathlib import Path

# 마크다운 파일 읽기
md_file = Path('ARCHITECTURE.md')
with open(md_file, 'r', encoding='utf-8') as f:
    md_content = f.read()

# Mermaid 코드 블록을 div로 변환 (mermaid.js로 렌더링)
def process_mermaid(content):
    pattern = r'```mermaid\n(.*?)\n```'
    def replace_mermaid(match):
        diagram = match.group(1)
        return f'<div class="mermaid">\n{diagram}\n</div>'
    return re.sub(pattern, replace_mermaid, content, flags=re.DOTALL)

# 마크다운 변환
md = markdown.Markdown(extensions=[
    'extra',
    'codehilite',
    'tables',
    'toc',
    'fenced_code'
])

# Mermaid 처리
md_content = process_mermaid(md_content)

# HTML 변환
html_body = md.convert(md_content)

# 전체 HTML 문서 생성
html_doc = f'''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MLOps Platform 설계 문서</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans KR', 'Malgun Gothic', sans-serif;
            line-height: 1.8;
            color: #333;
            background: #f8f9fa;
            padding: 0;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
            padding: 60px 80px;
        }}
        
        h1 {{
            font-size: 2.5em;
            color: #2c3e50;
            border-bottom: 4px solid #3498db;
            padding-bottom: 20px;
            margin-bottom: 40px;
            margin-top: 0;
        }}
        
        h2 {{
            font-size: 2em;
            color: #34495e;
            margin-top: 50px;
            margin-bottom: 25px;
            padding-bottom: 10px;
            border-bottom: 2px solid #ecf0f1;
        }}
        
        h3 {{
            font-size: 1.5em;
            color: #555;
            margin-top: 35px;
            margin-bottom: 20px;
        }}
        
        h4 {{
            font-size: 1.25em;
            color: #666;
            margin-top: 25px;
            margin-bottom: 15px;
        }}
        
        p {{
            margin-bottom: 15px;
            text-align: justify;
        }}
        
        ul, ol {{
            margin-left: 30px;
            margin-bottom: 20px;
        }}
        
        li {{
            margin-bottom: 8px;
        }}
        
        code {{
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 0.9em;
        }}
        
        pre {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 20px;
            border-radius: 5px;
            overflow-x: auto;
            margin: 20px 0;
        }}
        
        pre code {{
            background: transparent;
            padding: 0;
            color: inherit;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 25px 0;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        
        th {{
            background: #3498db;
            color: white;
            padding: 12px 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #ddd;
        }}
        
        tr:nth-child(even) {{
            background: #f8f9fa;
        }}
        
        tr:hover {{
            background: #e8f4f8;
        }}
        
        .mermaid {{
            background: white;
            padding: 30px;
            margin: 30px 0;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
            overflow-x: auto;
        }}
        
        hr {{
            border: none;
            border-top: 2px solid #ecf0f1;
            margin: 40px 0;
        }}
        
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 20px;
            margin: 20px 0;
            color: #666;
            font-style: italic;
        }}
        
        strong {{
            color: #2c3e50;
            font-weight: 600;
        }}
        
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        .toc {{
            background: #f8f9fa;
            padding: 25px;
            border-radius: 8px;
            margin: 30px 0;
            border-left: 4px solid #3498db;
        }}
        
        .toc ul {{
            list-style: none;
            margin-left: 0;
        }}
        
        .toc li {{
            margin-bottom: 8px;
        }}
        
        .toc a {{
            color: #2c3e50;
        }}
        
        @media print {{
            body {{
                background: white;
            }}
            
            .container {{
                box-shadow: none;
                padding: 40px;
            }}
            
            .mermaid {{
                page-break-inside: avoid;
            }}
            
            h2 {{
                page-break-after: avoid;
            }}
        }}
        
        @page {{
            margin: 2cm;
        }}
    </style>
</head>
<body>
    <div class="container">
        {html_body}
    </div>
    <script>
        mermaid.initialize({{
            startOnLoad: true,
            theme: 'default',
            flowchart: {{
                useMaxWidth: true,
                htmlLabels: true,
                curve: 'basis'
            }},
            sequence: {{
                diagramMarginX: 50,
                diagramMarginY: 10,
                actorMargin: 50,
                width: 150,
                height: 65,
                boxMargin: 10,
                boxTextMargin: 5,
                noteMargin: 10,
                messageMargin: 35
            }}
        }});
    </script>
</body>
</html>'''

# HTML 파일 저장
output_file = Path('ARCHITECTURE.html')
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html_doc)

print(f"✅ HTML 파일이 생성되었습니다: {output_file}")
print("📄 브라우저에서 열어서 PDF로 저장하세요!")

