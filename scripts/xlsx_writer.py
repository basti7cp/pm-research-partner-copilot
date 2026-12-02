"""Dependency-free styled XLSX writer for tabular reports."""
from __future__ import annotations

from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import re
import math
from excel_layout import BRAND_BLUE, BRAND_GREY, BRAND_TINT, row_heights, cell_units, MAX_CELL_UNITS


def col_name(number: int) -> str:
    value = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        value = chr(65 + remainder) + value
    return value


FILLS = ["FFFFFF", BRAND_BLUE, BRAND_TINT, "70AD47", "FFD966", "F8696B", "BFBFBF", "5B9BD5", "00B0F0", "F4B183", "D9E1F2", "C00000", "FFE699"]
STYLE = {
    "normal": 0, "title": 1, "subtitle": 2, "header": 3,
    "verfügbar": 4, "PoE": 4, "in Planung": 5, "nicht vorhanden": 6,
    "keine Infos": 7, "PoDL": 8, "PoE + PoDL": 9, "Neu": 8,
    "Geändert": 10, "Unverändert": 11, "Entfernt / abgekündigt": 12, "Unklar": 13,
}


def styles_xml() -> str:
    fills = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>']
    fills += [f'<fill><patternFill patternType="solid"><fgColor rgb="FF{color}"/><bgColor indexed="64"/></patternFill></fill>' for color in FILLS[1:]]
    xfs = [
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>',
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>',
        '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>',
        '<xf numFmtId="0" fontId="2" fillId="2" borderId="1" xfId="0" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>',
    ]
    for fill_id in range(4, 14):
        xfs.append(f'<xf numFmtId="0" fontId="0" fillId="{fill_id}" borderId="1" xfId="0" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>')
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="3"><font><sz val="10"/><name val="Aptos"/></font><font><b/><sz val="16"/><color rgb="FFFFFFFF"/><name val="Aptos Display"/></font><font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Aptos"/></font></fonts>
<fills count="{len(fills)}">{''.join(fills)}</fills>
<borders count="2"><border/><border><left style="thin"><color rgb="FF{BRAND_GREY}"/></left><right style="thin"><color rgb="FF{BRAND_GREY}"/></right><top style="thin"><color rgb="FF{BRAND_GREY}"/></top><bottom style="thin"><color rgb="FF{BRAND_GREY}"/></bottom></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="{len(xfs)}">{''.join(xfs)}</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'''


def _pane_xml(freeze_row,freeze_col):
    if not (freeze_row or freeze_col):return ""
    attrs=[]
    if freeze_col:attrs.append(f'xSplit="{freeze_col}"')
    if freeze_row:attrs.append(f'ySplit="{freeze_row}"')
    pane="bottomRight" if freeze_row and freeze_col else "bottomLeft" if freeze_row else "topRight"
    attrs.extend([f'topLeftCell="{col_name(freeze_col+1)}{freeze_row+1}"',f'activePane="{pane}"','state="frozen"'])
    return "<pane "+" ".join(attrs)+"/>"+f'<selection pane="{pane}" activeCell="{col_name(freeze_col+1)}{freeze_row+1}" sqref="{col_name(freeze_col+1)}{freeze_row+1}"/>'

def _print_xml(layout):
    if not layout:return "", ""
    fit=layout["mode"]=="fit"
    props=f'<sheetPr><pageSetUpPr fitToPage="{int(fit)}" autoPageBreaks="1"/></sheetPr>'
    options=f'<printOptions horizontalCentered="{int(layout["horizontal_centered"])}"/>'
    margins='<pageMargins left="0.3" right="0.3" top="0.65" bottom="0.65" header="0.2" footer="0.2"/>'
    scale=f'fitToWidth="{layout["fit_to_width"]}" fitToHeight="{layout["fit_to_height"]}"' if fit else f'scale="{layout["scale"]}"'
    setup=f'<pageSetup paperSize="{layout["paper_size"]}" orientation="{layout["orientation"]}" {scale} blackAndWhite="0" pageOrder="overThenDown"/>'
    heads=f'<headerFooter differentOddEven="0" differentFirst="0"><oddHeader>{escape(layout["header"])}</oddHeader><oddFooter>{escape(layout["footer"])}</oddFooter></headerFooter>'
    breaks=layout.get("row_breaks",[])
    brk=(f'<rowBreaks count="{len(breaks)}" manualBreakCount="{len(breaks)}">'+
        "".join(f'<brk id="{r}" min="0" max="16383" man="1"/>' for r in breaks)+"</rowBreaks>") if breaks else ""
    return props,options+margins+setup+heads+brk

def _defined_names(sheets):
    names=[]
    for index,sheet in enumerate(sheets):
        layout=sheet.get("print_layout")
        if not layout:continue
        prefix="'"+sheet["name"].replace("'","''")+"'!"
        area=prefix+layout["print_area"]
        names.append(f'<definedName name="_xlnm.Print_Area" localSheetId="{index}">{escape(area)}</definedName>')
        refs=[]
        if layout.get("repeat_cols"):
            a,b=layout["repeat_cols"];refs.append(prefix+f"${col_name(a)}:${col_name(b)}")
        if layout.get("repeat_rows"):
            a,b=layout["repeat_rows"];refs.append(prefix+f"${a}:${b}")
        if refs:names.append(f'<definedName name="_xlnm.Print_Titles" localSheetId="{index}">{escape(",".join(refs))}</definedName>')
    return "<definedNames>"+"".join(names)+"</definedNames>" if names else ""

def sheet_xml(rows: list[list], widths: list[int], merges=(), freeze_row=1, auto_filter: str | None = None, *,freeze_col=0,print_layout=None) -> str:
    xml_rows = []
    heights=row_heights(rows,widths,merges)
    for row_number, row in enumerate(rows, 1):
        cells = []
        for column_number, item in enumerate(row, 1):
            if isinstance(item, tuple):
                value, style = item
            else:
                value, style = item, "normal"
            if value is None:
                continue
            ref = f"{col_name(column_number)}{row_number}"
            if type(value) in (int,float):
                if not math.isfinite(value):raise ValueError("E_NUMERIC_CELL: "+ref)
                cells.append(f'<c r="{ref}" s="{STYLE.get(style, 0)}" t="n"><v>{value}</v></c>')
                continue
            text = escape(str(value))
            cells.append(f'<c r="{ref}" s="{STYLE.get(style, 0)}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>')
        height=f' ht="{heights[row_number-1]}" customHeight="1"'
        xml_rows.append(f'<row r="{row_number}"{height}>{"".join(cells)}</row>')
    cols = "".join(f'<col min="{i}" max="{i}" width="{width}" customWidth="1"/>' for i, width in enumerate(widths, 1))
    merge_xml = f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{ref}"/>' for ref in merges) + '</mergeCells>' if merges else ""
    filter_xml = f'<autoFilter ref="{auto_filter}"/>' if auto_filter else ""
    pane = _pane_xml(freeze_row,freeze_col)
    props,print_xml=_print_xml(print_layout)
    if not print_layout:print_xml='<pageMargins left="0.3" right="0.3" top="0.5" bottom="0.5" header="0.2" footer="0.2"/>'
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">{props}<sheetViews><sheetView workbookViewId="0">{pane}</sheetView></sheetViews><sheetFormatPr defaultRowHeight="15"/><cols>{cols}</cols><sheetData>{''.join(xml_rows)}</sheetData>{filter_xml}{merge_xml}{print_xml}</worksheet>'''


def write_xlsx(path: str | Path, sheets: list[dict]) -> None:
    path = Path(path)
    seen = set()
    for sheet in sheets:
        name=sheet['name']
        if not name or len(name)>31 or re.search(r'[\\/*?:\[\]]',name) or name.startswith("'") or name.endswith("'") or name.casefold() in seen:
            raise ValueError('Invalid or duplicate worksheet name: '+name)
        seen.add(name.casefold())
        for r,row in enumerate(sheet['rows'],1):
            for c,item in enumerate(row,1):
                value=item[0] if isinstance(item,tuple) else item
                if value is not None and any(not (ch in '\t\n\r' or 0x20<=ord(ch)<=0xD7FF or 0xE000<=ord(ch)<=0xFFFD or 0x10000<=ord(ch)<=0x10FFFF) for ch in str(value)):
                    raise ValueError(f'E_XML_CHAR: {name}!{col_name(c)}{r}')
                if isinstance(value,str) and cell_units(value)>MAX_CELL_UNITS:
                    raise ValueError(f'E_XLSX_CELL_LIMIT: {name}!{col_name(c)}{r}; no truncation')
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet_overrides = "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(sheets) + 1))
    content_types = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>{sheet_overrides}</Types>'''
    root_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'''
    workbook_sheets = "".join(f'<sheet name="{escape(sheet["name"])}" sheetId="{i}" r:id="rId{i}"/>' for i, sheet in enumerate(sheets, 1))
    workbook = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><bookViews><workbookView/></bookViews><sheets>{workbook_sheets}</sheets>{_defined_names(sheets)}</workbook>'''
    rel_items = "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(sheets) + 1))
    workbook_rels = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rel_items}<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>'''
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", root_rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        archive.writestr("xl/styles.xml", styles_xml())
        for index, sheet in enumerate(sheets, 1):
            archive.writestr(f"xl/worksheets/sheet{index}.xml", sheet_xml(sheet["rows"], sheet["widths"], sheet.get("merges", ()), sheet.get("freeze_row", 1), sheet.get("auto_filter"),freeze_col=sheet.get("freeze_col",0),print_layout=sheet.get("print_layout")))

