# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""A minimal .xlsx writer on the standard library (zipfile), so the package also works in the browser
build and on machines where nothing can be installed. Supports several sheets, text and numbers, a bold
header row, column widths, three cell styles (plain, header, flagged (red) and input (yellow)), and one PNG
picture per sheet, anchored at its top left."""

from __future__ import annotations

import zipfile
from typing import Any, Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape

PLAIN, HEADER, FLAG, INPUT, TITLE = 0, 1, 2, 3, 4

_STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="14"/><name val="Calibri"/></font></fonts>'
    '<fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
    '<fill><patternFill patternType="solid"><fgColor rgb="FFF2F4F7"/></patternFill></fill>'
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFECDCA"/></patternFill></fill>'
    '<fill><patternFill patternType="solid"><fgColor rgb="FFFEF0C7"/></patternFill></fill></fills>'
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="5">'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
    '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
    '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
    '<xf numFmtId="0" fontId="0" fillId="4" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
    '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
    '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')


def _col(i: int) -> str:
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _cell(ref: str, value: Any, style: int) -> str:
    if isinstance(value, tuple):          # (value, style)
        value, style = value
    if value is None or value == "":
        return f'<c r="{ref}" s="{style}"/>' if style else ""
    if isinstance(value, bool):
        value = "yes" if value else "no"
    if isinstance(value, (int, float)) and value == value and abs(value) != float("inf"):
        return f'<c r="{ref}" s="{style}"><v>{value!r}</v></c>'
    text = escape(str(value)).replace("\r", "")
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>'


class Sheet:
    def __init__(self, name: str, widths: Optional[Sequence[float]] = None):
        self.name = "".join(ch for ch in name if ch not in "[]:*?/\\")[:31]
        self.rows: List[Tuple[Sequence[Any], int]] = []
        self.widths = list(widths or [])
        self.picture: Optional[Tuple[bytes, int, int]] = None

    def image(self, png: bytes, width_px: int, height_px: int) -> "Sheet":
        """A picture at the top left of the sheet. Leave rows free for it with blank()."""
        self.picture = (png, width_px, height_px)
        return self

    def title(self, text: str) -> "Sheet":
        self.rows.append(([text], TITLE))
        return self

    def note(self, text: str) -> "Sheet":
        self.rows.append(([text], PLAIN))
        return self

    def blank(self) -> "Sheet":
        self.rows.append(([], PLAIN))
        return self

    def header(self, cells: Sequence[Any]) -> "Sheet":
        self.rows.append((list(cells), HEADER))
        return self

    def row(self, cells: Sequence[Any], style: int = PLAIN) -> "Sheet":
        self.rows.append((list(cells), style))
        return self

    def table(self, rows: List[Dict[str, Any]], columns: Optional[List[str]] = None) -> "Sheet":
        if not rows:
            return self
        cols = columns or list(dict.fromkeys(k for r in rows for k in r))
        self.header(cols)
        for r in rows:
            self.row([r.get(c, "") for c in cols])
        return self

    def xml(self) -> str:
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">']
        if self.widths:
            out.append("<cols>" + "".join(f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"/>'
                                          for i, w in enumerate(self.widths)) + "</cols>")
        out.append("<sheetData>")
        for r, (cells, style) in enumerate(self.rows, 1):
            body = "".join(_cell(f"{_col(c)}{r}", v, style) for c, v in enumerate(cells))
            out.append(f'<row r="{r}">{body}</row>')
        out.append("</sheetData>" + ('<drawing r:id="rId1"/>' if self.picture else "") + "</worksheet>")
        text = "".join(out)
        if self.picture:
            text = text.replace('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
                                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">', 1)
        return text


def write(path_or_file, sheets: List[Sheet]) -> None:
    ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Default Extension="png" ContentType="image/png"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
    wb = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    seen: Dict[str, int] = {}
    with zipfile.ZipFile(path_or_file, "w", zipfile.ZIP_DEFLATED) as z:
        for i, s in enumerate(sheets, 1):
            name = s.name
            seen[name.lower()] = seen.get(name.lower(), 0) + 1
            if seen[name.lower()] > 1:
                name = f"{name[:28]} {seen[name.lower()]}"
            ct.append(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')
            wb.append(f'<sheet name="{escape(name, {chr(34): "&quot;"})}" sheetId="{i}" r:id="rId{i}"/>')
            rels.append(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>')
            z.writestr(f"xl/worksheets/sheet{i}.xml", s.xml())
            if s.picture:
                png, w, h = s.picture
                emu = 9525                                   # English Metric Units per pixel
                R = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                ct.append(f'<Override PartName="/xl/drawings/drawing{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>')
                z.writestr(f"xl/media/image{i}.png", png)
                z.writestr(f"xl/worksheets/_rels/sheet{i}.xml.rels", R + f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing{i}.xml"/></Relationships>')
                z.writestr(f"xl/drawings/_rels/drawing{i}.xml.rels", R + f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image{i}.png"/></Relationships>')
                z.writestr(f"xl/drawings/drawing{i}.xml",
                           '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                           '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" '
                           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                           '<xdr:oneCellAnchor><xdr:from><xdr:col>0</xdr:col><xdr:colOff>57150</xdr:colOff><xdr:row>0</xdr:row><xdr:rowOff>57150</xdr:rowOff></xdr:from>'
                           f'<xdr:ext cx="{w * emu}" cy="{h * emu}"/>'
                           '<xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="enfilade"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
                           '<xdr:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
                           f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w * emu}" cy="{h * emu}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr>'
                           '</xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
        n = len(sheets) + 1
        rels.append(f'<Relationship Id="rId{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr("[Content_Types].xml", "".join(ct) + "</Types>")
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml", "".join(wb) + "</sheets></workbook>")
        z.writestr("xl/_rels/workbook.xml.rels", "".join(rels))
        z.writestr("xl/styles.xml", _STYLES)
