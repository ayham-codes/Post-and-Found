"""Builds every written deliverable (.docx + .pdf) from the markup sources in docs/src.

    python scripts/build_docs.py            # all documents
    python scripts/build_docs.py --no-pdf   # .docx only (no LibreOffice needed)

Citations are renumbered per document in order of first appearance, and each document gets
its own IEEE reference list containing exactly the sources it cites. LibreOffice (headless, via
UNO) is used to refresh the table of contents / lists of figures and tables and to export PDF.
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mdocx import build  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SRC = DOCS / "src"
OUT = DOCS / "deliverables"
TITLE = "MarketMind: An AI-Powered Virtual Marketing Agency for Egyptian Small and Medium Enterprises"


def read(name: str) -> str:
    return (SRC / name).read_text(encoding="utf-8")


def section(text: str, start: str, stop: str | None = None) -> str:
    """Lines from the heading starting with `start` up to (not including) the heading starting with `stop`."""
    lines = text.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.lstrip("#").strip().startswith(start))
    j = len(lines)
    if stop:
        j = next((k for k, ln in enumerate(lines[i + 1:], i + 1) if ln.lstrip("#").strip().startswith(stop)), j)
    return "\n".join(lines[i:j])


def standalone(text: str) -> str:
    """Appendix used as a stand-alone document: drop the 'Appendix X: ' prefix of its title."""
    return re.sub(r"^# Appendix [A-H]: ", "# ", text, count=1, flags=re.M)


REFS = {int(m.group(1)): m.group(2) for m in re.finditer(r"^\[(\d+)\] (.+)$", read("07_refs.md"), re.M)}


def with_references(parts: list[str]) -> list[str]:
    order: list[int] = []
    for t in parts:
        for m in re.finditer(r"\[(\d+)\]", t):
            n = int(m.group(1))
            if n in REFS and n not in order:
                order.append(n)
    if not order:
        return parts
    new = {old: i + 1 for i, old in enumerate(order)}
    sub = lambda t: re.sub(r"\[(\d+)\]", lambda m: f"[{new[int(m.group(1))]}]" if int(m.group(1)) in new else m.group(0), t)  # noqa: E731
    refs = "# References\n\n" + "\n\n".join(f"[{new[o]}] {REFS[o]}" for o in order)
    return [sub(t) for t in parts] + [refs]


def title_block(doc_title: str, subtitle: str = "") -> list[tuple[str, float, bool]]:
    return [("", 12, False), ("[University Name]", 16, True), ("Faculty of [Faculty Name]", 13, False),
            ("Department of [Department Name]", 13, False), ("", 12, False), ("", 12, False),
            (doc_title, 20, True), (subtitle, 13, False), ("", 12, False), (TITLE, 14, True), ("", 12, False),
            ("Graduation Project 1 (GRAD 1)", 12, False), ("", 12, False),
            ("Prepared by", 12, True), ("[Student Name 1] — [ID]", 12, False), ("[Student Name 2] — [ID]", 12, False),
            ("[Student Name 3] — [ID]", 12, False), ("[Student Name 4] — [ID]", 12, False), ("", 12, False),
            ("Supervised by", 12, True), ("[Supervisor Name]", 12, False), ("", 12, False), ("December 2026", 12, False)]


TOC = "# Table of Contents\n\n[[TOC]]\n"
LISTS = "# List of Figures\n\n[[LOF]]\n\n# List of Tables\n\n[[LOT]]\n"
CH = [read(f) for f in ("01_ch1.md", "02_ch2.md", "03_ch3.md", "04_ch4.md", "05_ch5.md", "06_ch6.md")]
APP = {k: read(f) for k, f in zip("ABCDEFGH", ("a_plan.md", "b_logs.md", "c_risk.md", "d_extra.md", "e_api.md",
                                               "f_tests.md", "g_manual.md", "h_install.md"))}


def documents():
    yield ("09_Final_Thesis", "Graduation Project Thesis", "",
           [read("00_front.md")] + CH + [read("07_refs.md")] + list(APP.values()), False)
    yield ("01_Project_Charter_Risk_Ethics_Gantt", "Project Charter", "Risk & Ethics Sheet and Gantt Chart",
           [TOC, read("x_charter.md"), APP["A"], APP["C"]], True)
    yield ("02_Phase1_Report", "Phase 1 Report", "Problem, Users, Objectives and Scope",
           [TOC, CH[0], "# Gap Analysis\n\n" + section(CH[1], "2.4 ", "2.7 ")], True)
    yield ("03_Literature_Survey", "Literature Survey", "", [TOC, CH[1]], True)
    yield ("04_System_Analysis_Architecture_Pack", "System Analysis & Architecture Pack", "", [TOC, LISTS, CH[2],
           section(APP["D"], "Appendix D", "D.3 ").replace("# Appendix D: Additional Diagrams and Model Card", "# Additional Diagrams")], True)
    yield ("05_AI_Design_Dossier", "AI Design Dossier", "Data, Models, Evaluation and Responsible AI",
           [TOC, LISTS, CH[3], "# Model Card\n\n" + section(APP["D"], "D.3 ")], True)
    yield ("06_Methodology_Implementation", "Methodology & Implementation Document", "",
           [TOC, LISTS, CH[4], APP["E"]], True)
    yield ("07_MVP_Package", "MVP Package", "Build, Screenshots, Metrics and Repository",
           [TOC, read("x_mvp.md"), APP["H"]], True)
    yield ("08_Risk_Change_Log_Weekly_Logs_Gantt", "Risk & Change Log, Weekly Logs and Gantt", "Updated at week 14",
           [TOC, APP["B"], APP["C"], APP["A"]], True)
    yield ("10_User_Admin_Manual", "User and Administrator Manual", "", [TOC, standalone(APP["G"]),
           standalone(APP["H"])], True)
    yield ("13_Defense_Script_QA", "Live Defense & Demo Preparation", "", [read("x_defense.md")], True)


def build_all() -> list[Path]:
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for name, title, subtitle, parts, refs in documents():
        parts = with_references(parts) if refs else parts
        p = build(OUT / f"{name}.docx", parts, DOCS, header="MarketMind — " + title, title=title_block(title, subtitle))
        print("built", p.relative_to(ROOT)); out.append(p)
    return out


def libreoffice_finalize(paths: list[Path]) -> None:
    """Refresh indexes/fields with LibreOffice and export PDF next to each .docx."""
    import uno  # system python3 with LibreOffice bindings
    from com.sun.star.beans import PropertyValue

    def prop(n, v):
        p = PropertyValue(); p.Name = n; p.Value = v; return p

    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore",
                             "--accept=socket,host=127.0.0.1,port=2002;urp;"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        resolver = uno.getComponentContext().ServiceManager.createInstanceWithContext(
            "com.sun.star.bridge.UnoUrlResolver", uno.getComponentContext())
        for _ in range(60):
            try:
                ctx = resolver.resolve("uno:socket,host=127.0.0.1,port=2002;urp;StarOffice.ComponentContext"); break
            except Exception:  # noqa: BLE001
                time.sleep(0.5)
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        for p in paths:
            doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(str(p)), "_blank", 0, (prop("Hidden", True),))
            for _ in range(2):  # second pass fixes page numbers shifted by the first index update
                idx = doc.getDocumentIndexes()
                for i in range(idx.getCount()):
                    idx.getByIndex(i).update()
                doc.getTextFields().refresh()
            doc.storeToURL(uno.systemPathToFileUrl(str(p)), (prop("FilterName", "MS Word 2007 XML"),))
            doc.storeToURL(uno.systemPathToFileUrl(str(p.with_suffix(".pdf"))), (prop("FilterName", "writer_pdf_Export"),))
            doc.close(True)
            print("finalized", p.with_suffix(".pdf").relative_to(ROOT))
    finally:
        try:
            desktop.terminate()
        except Exception:  # noqa: BLE001
            pass
        proc.wait(timeout=30)


if __name__ == "__main__":
    built = build_all()
    if "--no-pdf" not in sys.argv:
        libreoffice_finalize(built)
