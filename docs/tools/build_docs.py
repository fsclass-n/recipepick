"""진행일지(양식 빈 칸 채우기)·산출물(본문 생성) HWPX 작성 → 한글(COM)로 정리 저장 → PDF 변환.

python docs/tools/build_docs.py          # HWPX 작성 + PDF 변환
python docs/tools/build_docs.py --no-pdf # HWPX 작성만
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from doc_content import JOURNAL, MEMBER, OUTPUTS, TOPIC  # noqa: E402

DOCS = Path(__file__).resolve().parents[1]
OUT_DIR = DOCS / "산출물"
TEMPLATES = Path(__file__).resolve().parent / "templates"  # 원본 양식(빈 칸 상태) 보관본
PDF_DIR = DOCS / "pdf"
JOURNAL_FIELDS = ["수행과제", "도달목표", "지시사항", "수행사항", "미수행사항", "수행결과",
                  "마감회의", "문제점", "미해결 사항및 과제", "차기 주제"]
P_ATTR = 'id="0" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"'


# ------------------------------------------------------------------ HWPX 입출력
def read_hwpx(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        return {i.filename: (z.read(i.filename), i.compress_type) for i in z.infolist()}


def write_hwpx(path: Path, entries: dict) -> None:
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w") as z:
        for name in ["mimetype"] + [n for n in entries if n != "mimetype"]:
            data, ctype = entries[name]
            z.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_STORED if name == "mimetype" else ctype)
    tmp.replace(path)


def para(text: str, para_pr: int, char_pr: int) -> str:
    t = f"<hp:t>{escape(text)}</hp:t>" if text else "<hp:t/>"
    return f'<hp:p {P_ATTR} paraPrIDRef="{para_pr}"><hp:run charPrIDRef="{char_pr}">{t}</hp:run></hp:p>'


# ------------------------------------------------------------------ 진행일지
def fill_cell(section: str, row: int, col: int, lines: list[str]) -> str:
    """cellAddr(row, col) 셀의 문단을 lines 로 교체한다 (subList 속성·셀 크기·테두리는 유지)."""
    addr = f'<hp:cellAddr colAddr="{col}" rowAddr="{row}"/>'
    ai = section.index(addr)
    tc = section.rfind("<hp:tc ", 0, ai)
    s_open_end = section.index(">", section.index("<hp:subList", tc)) + 1
    s_close = section.index("</hp:subList>", s_open_end)
    body = "".join(para(l, P_J_CELL, C_J_HEAD) if l.startswith("▶")
                   else para(l, P_J_BULLET if l.startswith(("•", "  ")) else P_J_CELL, C_BODY) for l in lines)
    return section[:s_open_end] + body + section[s_close:]


def build_journal(path: Path, data: dict) -> None:
    """표 양식·기간·조·보고자는 그대로 두고 빈 칸만 채운다. 셀 글자·문단 모양만 스타일 가이드를 따른다."""
    entries = read_hwpx(TEMPLATES / path.name)
    header = entries["Contents/header.xml"]
    entries["Contents/header.xml"] = (extend_header(header[0].decode("utf-8")).encode("utf-8"), header[1])
    sec = entries["Contents/section0.xml"][0].decode("utf-8")
    second = sec.index("<hp:tbl", sec.index("<hp:tbl") + 10)  # 1번째 표는 제목 표
    head, body = sec[:second], sec[second:]
    body = fill_cell(body, 1, 2, [TOPIC])
    body = fill_cell(body, 2, 2, [MEMBER])
    for i, field in enumerate(JOURNAL_FIELDS):
        body = fill_cell(body, 3 + i, 1, data[field])
    entries["Contents/section0.xml"] = (( head + body).encode("utf-8"), entries["Contents/section0.xml"][1])
    write_hwpx(path, entries)


# ------------------------------------------------------------------ 산출물 스타일 (진행일지 헤더 기반 + 추가)
def char_pr(i: int, height: int, color: str, bold: bool, italic: bool = False) -> str:
    z = 'hangul="{v}" latin="{v}" hanja="{v}" japanese="{v}" other="{v}" symbol="{v}" user="{v}"'
    return (f'<hh:charPr id="{i}" height="{height}" textColor="{color}" shadeColor="none" useFontSpace="0" useKerning="0" '
            f'symMark="NONE" borderFillIDRef="2"><hh:fontRef {z.format(v=0)}/><hh:ratio {z.format(v=100)}/>'
            f'<hh:spacing {z.format(v=0)}/><hh:relSz {z.format(v=100)}/><hh:offset {z.format(v=0)}/>'
            + ("<hh:italic/>" if italic else "") + ("<hh:bold/>" if bold else "") + '<hh:strikeout shape="3D" color="#000000"/></hh:charPr>')


def para_pr(i: int, align: str, spacing: int, prev: int = 0, nxt: int = 0, left: int = 0, intent: int = 0,
            keep_next: int = 0) -> str:
    return (f'<hh:paraPr id="{i}" tabPrIDRef="0" condense="0" fontLineHeight="0" snapToGrid="1" suppressLineNumbers="0" checked="0">'
            f'<hh:align horizontal="{align}" vertical="BASELINE"/><hh:heading type="NONE" idRef="0" level="0"/>'
            f'<hh:breakSetting breakLatinWord="KEEP_WORD" breakNonLatinWord="KEEP_WORD" widowOrphan="0" keepWithNext="{keep_next}" '
            f'keepLines="0" pageBreakBefore="0" lineWrap="BREAK"/><hh:autoSpacing eAsianEng="0" eAsianNum="0"/>'
            f'<hh:margin><hc:intent value="{intent}" unit="HWPUNIT"/><hc:left value="{left}" unit="HWPUNIT"/>'
            f'<hc:right value="0" unit="HWPUNIT"/><hc:prev value="{prev}" unit="HWPUNIT"/><hc:next value="{nxt}" unit="HWPUNIT"/></hh:margin>'
            f'<hh:lineSpacing type="PERCENT" value="{spacing}" unit="HWPUNIT"/>'
            f'<hh:border borderFillIDRef="2" offsetLeft="0" offsetRight="0" offsetTop="0" offsetBottom="0" connect="0" ignoreMargin="0"/></hh:paraPr>')


# ------------------------------------------------------------------ 표준 문서 스타일 (단위: 글자 1pt=100, 여백 HWPUNIT, 1mm≈283)
PRIMARY, TEXT, MUTED, LINE, TINT = "#1F5C3A", "#222222", "#6B6B6B", "#AEBDB2", "#EEF4EF"
JOURNAL_ACCENT = "#2E5597"  # 진행일지 양식 제목에 쓰인 강조색과 맞춤
CELL_PAD_X, CELL_PAD_Y = 780, 620  # 셀 좌우 2.75mm · 상하 2.2mm

# 글자 모양 (원본 0~3 뒤에 추가)
C_H1, C_H2, C_H3, C_TD, C_TD_B, C_CAP, C_TITLE, C_TH, C_BOX, C_BODY, C_J_HEAD = range(4, 15)
EXTRA_CHAR = [
    char_pr(C_H1, 1500, PRIMARY, True),        # 대제목 15pt
    char_pr(C_H2, 1250, TEXT, True),           # 중제목 12.5pt
    char_pr(C_H3, 1100, TEXT, True),           # 소제목 11pt
    char_pr(C_TD, 950, TEXT, False),           # 표 내용 9.5pt
    char_pr(C_TD_B, 950, TEXT, True),          # 표 항목 열 9.5pt 굵게
    char_pr(C_CAP, 900, MUTED, False, italic=True),  # 캡션 9pt 기울임
    char_pr(C_TITLE, 2000, PRIMARY, True),     # 문서 제목 20pt
    char_pr(C_TH, 950, "#FFFFFF", True),       # 표 제목 행(짙은 녹색 바탕) 흰 글씨
    char_pr(C_BOX, 1600, PRIMARY, True),       # 표지 제목 강조 16pt
    char_pr(C_BODY, 1000, TEXT, False),        # 본문 10pt
    char_pr(C_J_HEAD, 1000, JOURNAL_ACCENT, True),  # 진행일지 ▶ 항목 제목
]
# 문단 모양 (원본 0~4 뒤에 추가)
(P_H1, P_BODY, P_BULLET, P_TD_L, P_H2, P_TD_C, P_TD_R, P_H3, P_CAP, P_TITLE, P_TBL, P_J_CELL,
 P_J_BULLET) = range(5, 18)
EXTRA_PARA = [
    para_pr(P_H1, "LEFT", 160, prev=1600, nxt=1000, keep_next=1),
    para_pr(P_BODY, "JUSTIFY", 160, nxt=400),
    para_pr(P_BULLET, "LEFT", 160, left=1650, intent=-1000, nxt=250),  # 둘째 줄을 "•  " 뒤 글자에 맞춤
    para_pr(P_TD_L, "LEFT", 145),
    para_pr(P_H2, "LEFT", 160, prev=800, nxt=400, keep_next=1),
    para_pr(P_TD_C, "CENTER", 145),
    para_pr(P_TD_R, "RIGHT", 145),
    para_pr(P_H3, "LEFT", 160, prev=400, nxt=200, keep_next=1),
    para_pr(P_CAP, "LEFT", 130, nxt=200),
    para_pr(P_TITLE, "CENTER", 160, prev=600, nxt=800),
    para_pr(P_TBL, "LEFT", 100),  # 표를 감싸는 문단 · 표 아래 여백 문단(+ 다음 제목의 위 여백 ≈ 2줄)
    para_pr(P_J_CELL, "LEFT", 160, nxt=150),    # 진행일지 셀 본문
    para_pr(P_J_BULLET, "LEFT", 160, left=750, intent=-750, nxt=150),
]


def border_fill(i: int, color: str, face: str | None) -> str:
    side = f'width="0.12 mm" color="{color}"'
    brush = f'<hc:fillBrush><hc:winBrush faceColor="{face}" hatchColor="#999999" alpha="0"/></hc:fillBrush>' if face else ""
    return (f'<hh:borderFill id="{i}" threeD="0" shadow="0" centerLine="NONE" breakCellSeparateLine="0">'
            '<hh:slash type="NONE" Crooked="0" isCounter="0"/><hh:backSlash type="NONE" Crooked="0" isCounter="0"/>'
            f'<hh:leftBorder type="SOLID" {side}/><hh:rightBorder type="SOLID" {side}/>'
            f'<hh:topBorder type="SOLID" {side}/><hh:bottomBorder type="SOLID" {side}/>'
            f'<hh:diagonal type="SOLID" width="0.1 mm" color="#000000"/>{brush}</hh:borderFill>')


B_TD, B_TH, B_KEY = 6, 7, 8  # 내용 셀 · 제목 행(짙은 녹색) · 항목 열(연녹색)
EXTRA_BORDER = [border_fill(B_TD, LINE, None), border_fill(B_TH, PRIMARY, PRIMARY), border_fill(B_KEY, LINE, TINT)]


def extend_header(header: str) -> str:
    def add(tag: str, items: list[str], h: str) -> str:
        m = re.search(rf'<hh:{tag} itemCnt="(\d+)">', h)
        n = int(m.group(1)) + len(items)
        h = h.replace(m.group(0), f'<hh:{tag} itemCnt="{n}">', 1)
        return h.replace(f"</hh:{tag}>", "".join(items) + f"</hh:{tag}>", 1)
    header = add("borderFills", EXTRA_BORDER, header)
    header = add("charProperties", EXTRA_CHAR, header)
    return add("paraProperties", EXTRA_PARA, header)


NUM_RE = re.compile(r"^[₩\d][\d,.\s~]*(원|개|건|초|분|%|MB|GB|쪽|명|회|kcal|g|mg)?$")


def col_align(values: list[str]) -> int:
    """열 단위 정렬: 숫자·금액 → 오른쪽, 짧은 단어·코드·분류 → 가운데, 서술형 → 왼쪽."""
    vals = [v for v in values if v]
    if vals and all(NUM_RE.match(v) for v in vals) and not all(len(v) <= 2 for v in vals):
        return P_TD_R
    if vals and max(len(v) for v in vals) <= 12 and all("\n" not in v for v in vals):
        return P_TD_C
    return P_TD_L


# ------------------------------------------------------------------ 산출물 본문 블록
class Doc:
    def __init__(self, width: int):
        self.width, self.parts, self.tbl_id = width, [], 2000

    def p(self, text: str, pp: int = P_BODY, cp: int = C_BODY) -> None:
        self.parts.append(para(text, pp, cp))

    def _tbl(self, rows_xml: str, rows: int, cols: int, height: int, wrap_pp: int, outer_bf: int = 3) -> None:
        self.tbl_id += 1
        tbl = (f'<hp:tbl id="{self.tbl_id}" zOrder="0" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" '
               f'lock="0" dropcapstyle="None" pageBreak="CELL" repeatHeader="1" rowCnt="{rows}" colCnt="{cols}" '
               f'cellSpacing="0" borderFillIDRef="{outer_bf}" noAdjust="0"><hp:sz width="{self.width}" widthRelTo="ABSOLUTE" '
               f'height="{height}" heightRelTo="ABSOLUTE" protect="0"/><hp:pos treatAsChar="0" affectLSpacing="0" '
               'flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="COLUMN" vertAlign="TOP" '
               'horzAlign="LEFT" vertOffset="0" horzOffset="0"/><hp:outMargin left="0" right="0" top="0" bottom="0"/>'
               f'<hp:inMargin left="{CELL_PAD_X}" right="{CELL_PAD_X}" top="{CELL_PAD_Y}" bottom="{CELL_PAD_Y}"/>'
               + rows_xml + "</hp:tbl>")
        self.parts.append(f'<hp:p {P_ATTR} paraPrIDRef="{wrap_pp}"><hp:run charPrIDRef="0">{tbl}<hp:t/></hp:run></hp:p>')
        # 표 바로 다음 문단은 위 여백이 표에 흡수되므로, 여백 문단을 하나 두어 표와 다음 제목 사이를 띄운다.
        self.parts.append(para("", P_TBL, C_BODY))

    @staticmethod
    def _tc(r: int, c: int, w: int, h: int, bf: int, body: str, head: bool = False, pad=(CELL_PAD_X, CELL_PAD_Y)) -> str:
        return (f'<hp:tc name="" header="{1 if head else 0}" hasMargin="1" protect="0" editable="0" dirty="0" borderFillIDRef="{bf}">'
                '<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" '
                'linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">'
                f'{body}</hp:subList><hp:cellAddr colAddr="{c}" rowAddr="{r}"/><hp:cellSpan colSpan="1" rowSpan="1"/>'
                f'<hp:cellSz width="{w}" height="{h}"/>'
                f'<hp:cellMargin left="{pad[0]}" right="{pad[0]}" top="{pad[1]}" bottom="{pad[1]}"/></hp:tc>')

    def title_box(self) -> None:
        """진행일지 양식과 같은 제목 표: 위·아래 굵은 선(테두리 4), 16pt 굵게 + 강조색."""
        body = (para("[K-Digital] 심화_생성형 AI와 AWS 클라우드를 활용한", 3, 2)
                + f'<hp:p {P_ATTR} paraPrIDRef="3"><hp:run charPrIDRef="2"><hp:t>{escape("풀스택 & 자동화 실무 개발 ")}</hp:t></hp:run>'
                  f'<hp:run charPrIDRef="{C_BOX}"><hp:t>Final-Project 산출물</hp:t></hp:run></hp:p>')
        self._tbl("<hp:tr>" + self._tc(0, 0, self.width, 4000, 4, body, pad=(CELL_PAD_X, 400)) + "</hp:tr>",
                  1, 1, 4000, 1)

    def table(self, header: list[str] | None, rows: list[list[str]], weights: list[float], key_col: bool = False) -> None:
        total = sum(weights)
        widths = [int(self.width * w / total) for w in weights]
        widths[-1] += self.width - sum(widths)
        aligns = [col_align([str(r[c]) for r in rows]) for c in range(len(weights))]
        all_rows = ([header] if header else []) + rows
        trs = []
        for r, row in enumerate(all_rows):
            tcs = []
            for c, val in enumerate(row):
                head = header is not None and r == 0
                key = key_col and c == 0
                if head:
                    bf, pp, cp = B_TH, P_TD_C, C_TH
                elif key:
                    bf, pp, cp = B_KEY, P_TD_C, C_TD_B
                else:
                    bf, pp, cp = B_TD, aligns[c], C_TD
                body = "".join(para(line, pp, cp) for line in str(val).split("\n"))
                tcs.append(self._tc(r, c, widths[c], 2800, bf, body, head))
            trs.append("<hp:tr>" + "".join(tcs) + "</hp:tr>")
        self._tbl("".join(trs), len(all_rows), len(weights), 2800 * len(all_rows), P_TBL, outer_bf=B_TD)


def build_output(path: Path, spec: dict, header_xml: str) -> None:
    entries = read_hwpx(TEMPLATES / path.name)
    sec = entries["Contents/section0.xml"][0].decode("utf-8")
    width = 59528 - 2 * int(re.search(r'<hp:margin [^>]*left="(\d+)"', sec).group(1))
    first_p_end = sec.index("</hp:p>") + len("</hp:p>")  # secPr 를 가진 첫 문단은 유지
    d = Doc(width)
    d.title_box()
    d.p(spec["title"], P_TITLE, C_TITLE)
    d.table(None, [[k, v] for k, v in spec["meta"]], [1.1, 4.9], key_col=True)
    for kind, *rest in spec["blocks"]:
        if kind == "h1":
            d.p(rest[0], P_H1, C_H1)
        elif kind == "h2":
            d.p(rest[0], P_H2, C_H2)
        elif kind == "h3":
            d.p(rest[0], P_H3, C_H3)
        elif kind == "p":
            d.p(rest[0])
        elif kind == "cap":
            d.p(rest[0], P_CAP, C_CAP)
        elif kind == "b":
            d.p("•  " + rest[0], P_BULLET)
        elif kind == "table":
            header, rows, weights = rest
            d.table(header, rows, weights)
    d.p("작성자: 홍기흥 (1인 프로젝트 · Full-stack Developer)", P_CAP, C_CAP)
    new_sec = sec[:first_p_end] + "".join(d.parts) + "</hs:sec>"
    entries["Contents/section0.xml"] = (new_sec.encode("utf-8"), entries["Contents/section0.xml"][1])
    entries["Contents/header.xml"] = (header_xml.encode("utf-8"), entries["Contents/header.xml"][1])
    write_hwpx(path, entries)


# ------------------------------------------------------------------ 한글 COM: 정리 저장 + PDF
def hwp_finalize(pdf: bool) -> None:
    """한글 COM(PowerShell)으로 열어 HWPX 정리 저장 + PDF 변환 (Python COM 은 PDF 저장 중 멈춤 현상이 있어 분리)."""
    import subprocess
    ps1 = Path(__file__).resolve().parent / "hwp_to_pdf.ps1"
    res = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)]
                         + ([] if pdf else ["-NoPdf"]), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(res.stdout.strip())
    if res.returncode:
        raise RuntimeError(res.stderr[-2000:])


def main() -> None:
    journals = sorted(DOCS.glob("프로젝트_진행일지_*.hwpx"))
    outputs = sorted(OUT_DIR.glob("*_산출물.hwpx"))
    template_header = read_hwpx(TEMPLATES / journals[0].name)["Contents/header.xml"][0].decode("utf-8")
    header_xml = extend_header(template_header)
    for f in journals:
        key = f.stem.replace("프로젝트_진행일지_", "")
        build_journal(f, JOURNAL[key])
        print("진행일지 작성:", f.name)
    for f in outputs:
        key = f.stem.replace("_산출물", "")
        build_output(f, OUTPUTS[key], header_xml)
        print("산출물 작성:", f.name)
    hwp_finalize(pdf="--no-pdf" not in sys.argv)


if __name__ == "__main__":
    main()
