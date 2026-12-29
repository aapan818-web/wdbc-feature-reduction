#!/usr/bin/env python3
"""Package already generated LaTeX sources using an explicit file allowlist.

Run after compiling the matching PDF. This does not publish anything or certify
human review. Public mode reads only the public profile and public report files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import re
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def package(public: bool) -> dict:
    folder = ROOT / ("public_report" if public else "report")
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    files = [folder / name for name in ("main.tex", "results_macros.tex", "references.bib")]
    body = (folder / "main.tex").read_text(encoding="utf-8")
    tables = re.findall(r"\\input\{(tables/[a-z_]+\.tex)\}", body)
    figures = re.findall(r"\\chart\{([a-z_]+)\}", body)
    if not tables or not figures:
        raise ValueError("Missing report inputs")
    files += [folder / name for name in tables]
    files += [folder / "figures" / (name + ".pdf") for name in figures]
    if not (folder / "tables").is_dir() or not (folder / "figures").is_dir():
        raise FileNotFoundError("Generate the report sources before packaging")
    if not all(file.is_file() for file in files):
        raise FileNotFoundError("Required report source is missing")
    pdf = folder / "main.pdf"
    reader = pdfium.PdfDocument(pdf)
    if not len(reader):
        raise ValueError("Compiled report has no pages")
    if public:
        if profile.get("public_report_approved") is not True:
            raise ValueError("Public report has not been approved")
        macros = (folder / "results_macros.tex").read_text(encoding="utf-8")
        for command in (r"\newcommand{\StudentID}{}", r"\newcommand{\Institution}{}"):
            if command not in macros:
                raise ValueError("Public identity macros must be empty")
        text = "\n".join(page.get_textpage().get_text_range() for page in reader)
        if profile.get("public_report_author", "").strip() not in text or "学号" in text:
            raise ValueError("Public PDF identity does not match the approved edition")
    readme = f"""# 乳腺肿块良恶性分类中的特征减量

以 XeLaTeX 编译 main.tex。上传 ZIP 到 Overleaf 后，请选择 XeLaTeX。
本地也可以使用 tectonic main.tex。使用 BibTeX 时，顺序为
xelatex main.tex、bibtex main、xelatex main.tex、xelatex main.tex。

压缩包包含正文、结果宏、{len(tables)} 张表、{len(figures)} 幅矢量图与参考文献。
中文排版使用 Fandol 字体。复现分析的 Python 脚本和说明在项目仓库中。
"""
    readme += "版本为公开署名版。\n" if public else "版本为课程提交版，含学号和学院。\n"
    entries = {file.relative_to(folder).as_posix(): file.read_bytes() for file in files}
    entries["README.md"] = readme.encode("utf-8")
    (folder / "README.md").write_text(readme, encoding="utf-8")
    archive = folder / "overleaf_source.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as output:
        for name, data in sorted(entries.items()):
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            output.writestr(info, data)
    with ZipFile(archive) as check:
        if check.testzip() is not None or set(check.namelist()) != set(entries):
            raise ValueError("Archive validation failed")
        if any(check.read(name) != data for name, data in entries.items()):
            raise ValueError("Archived source differs from the source file")
    manifest = {
        "visibility": "public" if public else "local_private",
        "archive": archive.name, "archive_sha256": digest(archive.read_bytes()),
        "compiled_pdf_sha256": digest(pdf.read_bytes()), "pdf_pages": len(reader),
        "entries": [{"path": name, "sha256": digest(data)} for name, data in sorted(entries.items())],
        "source_only": True, "font_files_bundled": False,
        "online_overleaf_compilation_tested": False,
        "online_overleaf_status_scope": "This archive revision is not certified online by the packaging script",
    }
    (folder / "package_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"folder": folder.name, "entries": len(entries), "pdf_pages": len(reader), "archive_sha256": manifest["archive_sha256"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-only", action="store_true")
    args = parser.parse_args()
    if not args.public_only:
        print(json.dumps(package(False), ensure_ascii=False))
    print(json.dumps(package(True), ensure_ascii=False))
