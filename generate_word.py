#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
except ImportError:
    print("正在安装python-docx库...")
    os.system('py -3 -m pip install python-docx -q')
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

def parse_markdown(md_content):
    """解析Markdown内容"""
    lines = md_content.split('\n')
    elements = []
    current_code_block = None
    in_table = False
    table_cols = 0
    
    for line in lines:
        if line.startswith('```'):
            if current_code_block is None:
                lang = line[3:].strip() if len(line) > 3 else ''
                current_code_block = {'type': 'code', 'lang': lang, 'content': ''}
            else:
                elements.append(current_code_block)
                current_code_block = None
        elif current_code_block is not None:
            current_code_block['content'] += line + '\n'
        elif line.startswith('# '):
            in_table = False
            elements.append({'type': 'h1', 'text': line[2:]})
        elif line.startswith('## '):
            in_table = False
            elements.append({'type': 'h2', 'text': line[3:]})
        elif line.startswith('### '):
            in_table = False
            elements.append({'type': 'h3', 'text': line[4:]})
        elif line.startswith('#### '):
            in_table = False
            elements.append({'type': 'h4', 'text': line[5:]})
        elif line.startswith('|'):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if len(cells) > 0:
                if '---' in ''.join(cells):
                    continue
                elements.append({'type': 'table_row', 'cells': cells})
                in_table = True
                table_cols = len(cells)
        elif line.startswith('- ') or line.startswith('* '):
            in_table = False
            elements.append({'type': 'list_item', 'text': line[2:]})
        elif line.strip() == '---':
            in_table = False
            elements.append({'type': 'separator'})
        elif line.strip():
            in_table = False
            elements.append({'type': 'paragraph', 'text': line.strip()})
    
    return elements

def create_word_document(md_file_path, output_file_path):
    """根据Markdown文件创建Word文档"""
    with open(md_file_path, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    elements = parse_markdown(md_content)
    doc = Document()
    
    section = doc.sections[0]
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    
    h1_style = doc.styles['Heading 1']
    h1_style.font.name = '微软雅黑'
    h1_style.font.size = Pt(18)
    h1_style.font.bold = True
    h1_style.font.color.rgb = RGBColor(0, 51, 102)
    
    h2_style = doc.styles['Heading 2']
    h2_style.font.name = '微软雅黑'
    h2_style.font.size = Pt(16)
    h2_style.font.bold = True
    h2_style.font.color.rgb = RGBColor(0, 77, 153)
    
    h3_style = doc.styles['Heading 3']
    h3_style.font.name = '微软雅黑'
    h3_style.font.size = Pt(14)
    h3_style.font.bold = True
    
    normal_style = doc.styles['Normal']
    normal_style.font.name = '宋体'
    normal_style.font.size = Pt(11)
    
    current_table = None
    expected_cols = 0
    
    for element in elements:
        if element['type'] == 'h1':
            p = doc.add_heading(level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(element['text'])
            run.font.name = '微软雅黑'
            run.font.size = Pt(20)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0, 51, 102)
            doc.add_paragraph()
            current_table = None
            
        elif element['type'] == 'h2':
            doc.add_heading(element['text'], level=2)
            current_table = None
            
        elif element['type'] == 'h3':
            doc.add_heading(element['text'], level=3)
            current_table = None
            
        elif element['type'] == 'h4':
            doc.add_heading(element['text'], level=4)
            current_table = None
            
        elif element['type'] == 'paragraph':
            p = doc.add_paragraph(element['text'])
            p.paragraph_format.first_line_indent = Inches(0.5)
            p.paragraph_format.line_spacing = 1.5
            current_table = None
            
        elif element['type'] == 'code':
            code_content = element['content'].strip()
            if code_content:
                if element['lang']:
                    p_lang = doc.add_paragraph(f"代码语言: {element['lang']}")
                    run_lang = p_lang.runs[0]
                    run_lang.font.name = '微软雅黑'
                    run_lang.font.size = Pt(10)
                    run_lang.font.bold = True
                
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.5)
                code_lines = code_content.split('\n')
                for i, code_line in enumerate(code_lines):
                    if i > 0:
                        p.add_run('\n')
                    run = p.add_run(code_line)
                    run.font.name = 'Consolas'
                    run.font.size = Pt(10)
                    run.font.color.rgb = RGBColor(0, 102, 0)
            
            doc.add_paragraph()
            current_table = None
            
        elif element['type'] == 'table_row':
            cells = element['cells']
            
            if current_table is None:
                current_table = doc.add_table(rows=1, cols=len(cells))
                current_table.style = 'Table Grid'
                expected_cols = len(cells)
                hdr_cells = current_table.rows[0].cells
                for i, cell in enumerate(cells):
                    hdr_cells[i].text = cell
                    for paragraph in hdr_cells[i].paragraphs:
                        for run in paragraph.runs:
                            run.font.bold = True
                            run.font.name = '微软雅黑'
            else:
                if len(cells) == expected_cols:
                    row_cells = current_table.add_row().cells
                    for i, cell in enumerate(cells):
                        row_cells[i].text = cell
            
        elif element['type'] == 'list_item':
            p = doc.add_paragraph(element['text'], style='List Bullet')
            p.paragraph_format.line_spacing = 1.5
            current_table = None
            
        elif element['type'] == 'separator':
            p = doc.add_paragraph()
            run = p.add_run('─' * 60)
            run.font.color.rgb = RGBColor(200, 200, 200)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            current_table = None
    
    doc.save(output_file_path)
    print(f"Word文档已生成: {output_file_path}")

if __name__ == '__main__':
    md_file = 'FinalExam项目说明.md'
    output_file = 'FinalExam项目说明.docx'
    
    if not os.path.exists(md_file):
        print(f"错误：未找到文件 {md_file}")
        sys.exit(1)
    
    create_word_document(md_file, output_file)