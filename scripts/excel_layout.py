"""FIX-12: deterministic presentation settings, not an Excel renderer."""
from __future__ import annotations
import hashlib
import re
import textwrap
import unicodedata

MAX_ROW_HEIGHT=409
MAX_CELL_UNITS=32767
# Approximate sRGB from the supplied KROHNE swatches, not colour-managed print values.
BRAND_BLUE="005CA8"
BRAND_GREY="788991"
BRAND_TINT="E4E8EA"

def column_name(n):
    value=""
    while n:
        n,r=divmod(n-1,26);value=chr(65+r)+value
    return value

def _column_number(s):
    n=0
    for ch in s:n=n*26+ord(ch)-64
    return n

def _value_style(item):
    return item if isinstance(item,tuple) else (item,"normal")

def estimated_lines(text,width,style="normal"):
    capacity=max(1,int((width-2)/(1.65 if style=="title" else 1.08 if style=="header" else 1)))
    count=0
    for part in str(text).expandtabs(4).split("\n"):
        approx="".join(ch*(2 if unicodedata.east_asian_width(ch) in {"W","F"} or ch in "MW@%#" else 1)
                       for ch in part if not unicodedata.combining(ch))
        count+=max(1,len(textwrap.wrap(approx,width=capacity,break_long_words=True,
                                      break_on_hyphens=True,replace_whitespace=False,drop_whitespace=True)))
    return max(1,count)

def merged_widths(merges,widths):
    result={}
    for merge in merges:
        m=re.fullmatch(r"([A-Z]+)(\d+):([A-Z]+)(\d+)",merge)
        if m and m[2]==m[4]:
            start,end=_column_number(m[1]),_column_number(m[3])
            result[(int(m[2]),start)]=sum(widths[start-1:end])
    return result

def estimate_cell_height(value,style,width):
    return estimated_lines(value,width,style)*16+6

def row_heights(rows,widths,merges=()):
    merged=merged_widths(merges,widths)
    heights=[]
    for ri,row in enumerate(rows,1):
        need=max((estimate_cell_height(v,s,merged.get((ri,ci),widths[ci-1] if ci<=len(widths) else 24))
                  for ci,item in enumerate(row,1) for v,s in [_value_style(item)] if v is not None),default=22)
        heights.append(min(MAX_ROW_HEIGHT,max(30 if ri<=4 else 18,need)))
    return heights

def cell_units(value):
    # Conservative Unicode storage limit; do not silently truncate Excel cells.
    return len(str(value).encode("utf-16-le",errors="surrogatepass"))//2

def layout_findings(sheets):
    findings=[]
    for sheet in sheets:
        merged=merged_widths(sheet.get("merges",()),sheet["widths"])
        for ri,row in enumerate(sheet["rows"],1):
            for ci,item in enumerate(row,1):
                value,style=_value_style(item)
                if value is None:continue
                address=sheet["name"]+"!"+column_name(ci)+str(ri)
                if isinstance(value,str) and cell_units(value)>MAX_CELL_UNITS:
                    findings.append({"code":"E_XLSX_CELL_LIMIT","path":address,
                        "message":f"Cell exceeds {MAX_CELL_UNITS} UTF-16 units; export refused; no truncation."})
                width=merged.get((ri,ci),sheet["widths"][ci-1] if ci<=len(sheet["widths"]) else 24)
                h=estimate_cell_height(value,style,width)
                if h>MAX_ROW_HEIGHT:
                    findings.append({"code":"W_LAYOUT_OVERFLOW","path":address,
                        "message":f"Estimated cell height {h} pt exceeds {MAX_ROW_HEIGHT} pt display limit; inspect full value and original JSON. No data truncated."})
    return findings

def _header_literal(s):
    return str(s).replace("\r"," ").replace("\n"," ").replace("&","&&")

def _run_reference(run_id):
    run_id=str(run_id)
    clean="".join(ch if (0x20<=ord(ch)<=0xD7FF or 0xE000<=ord(ch)<=0xFFFD or 0x10000<=ord(ch)<=0x10FFFF) else " " for ch in run_id)
    if len(_header_literal(clean))>70:
        return clean[:30]+"…#"+hashlib.sha256(run_id.encode("utf-8")).hexdigest()[:12]
    return clean

def _headers(sheet,run,final):
    en=run.get("language")=="en"
    status=("CONTENT APPROVED – export checks separate" if en else "FACHLICH FREIGEGEBEN – Exportprüfung separat") if final.get("content_release")=="approved" else ("DRAFT – NOT RELEASED" if en else "ENTWURF – NICHT FINAL FREIGEGEBEN")
    if final.get("release_scope") == "technical_test":
        status = ("SYNTHETIC TEST · " if en else "SYNTHETISCHER TEST · ") + status
    header="&L&K"+BRAND_BLUE+"PM Research Partner&C"+_header_literal(sheet["name"])+"&R"+("As of: " if en else "Stand: ")+_header_literal(run["current_as_of"])
    footer="&L"+status+"&C Run: "+_header_literal(_run_reference(run["run_id"]))+"&R"+("Page " if en else "Seite ")+"&P / &N"
    return header,footer

def apply_layout(sheets,run,final):
    """Return new descriptors, retaining rows and all semantic styles."""
    result=[]
    for original in sheets:
        sheet=dict(original);name=sheet["name"];widths=list(sheet["widths"])
        nrows=max(1,len(sheet["rows"]))
        ncols=max(1,len(widths),max((len(row) for row in sheet["rows"]),default=0))
        matrix=name in {"Ethernet-APL Matrix","PoE-PoDL Matrix"}
        summary=name=="Management Summary"
        if matrix:
            widths=[23]+[21]*(ncols-1)
            freeze_col=1;repeat_rows=(1,4);repeat_cols=(1,1)
            paper=9 if sum(widths)<=140 else 8
            mode="fit";breaks=[]
            # Company data only; never filter legends/merged titles.
            data_end=4+len(run["scope"]["company_ids"])
            sheet["auto_filter"]=f"A4:{column_name(ncols)}{data_end}"
        elif summary:
            widths=[39,24,18,23,20,30]
            freeze_col=0;repeat_rows=(1,2);repeat_cols=None
            paper=9;mode="fit"
            # Advisory: Excel may ignore manual breaks in fit-to-page mode.
            breaks=[r-1 for r in sheet.get("section_rows",[])[2:] if 1<r<=nrows]
        else:
            paper=8;mode="scale";breaks=[];repeat_rows=(1,1)
            if name in {"Quellenverzeichnis","Sources"}:freeze_col=3;repeat_cols=(1,3)
            elif name in {"Delta- und Change-Log","Change log"}:freeze_col=2;repeat_cols=(1,4)
            elif name in {"Prüfstand","Review status"}:freeze_col=2;repeat_cols=(1,2)
            else:raise ValueError("E_LAYOUT_SHEET: "+name)
        header,footer=_headers(sheet,run,final)
        sheet["widths"]=widths
        sheet["freeze_col"]=freeze_col
        sheet["print_layout"]={"paper_size":paper,"orientation":"landscape","mode":mode,
            "fit_to_width":1 if mode=="fit" else None,"fit_to_height":0 if mode=="fit" else None,
            "scale":100 if mode=="scale" else None,
            "print_area":f"$A$1:${column_name(ncols)}${nrows}",
            "repeat_rows":repeat_rows,"repeat_cols":repeat_cols,
            "row_breaks":breaks,"header":header,"footer":footer,
            "horizontal_centered":matrix or summary}
        result.append(sheet)
    return result
