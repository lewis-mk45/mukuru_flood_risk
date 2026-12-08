"""Helpers for writing Markdown reports and converting them to PDF/DOCX."""
import subprocess
from pathlib import Path

import pandas as pd

import config as C


def md_table(df: pd.DataFrame, floatfmt="{:,.2f}") -> str:
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_float_dtype(df[c]):
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else floatfmt.format(v))
        elif pd.api.types.is_integer_dtype(df[c]):
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else f"{v:,}")
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for row in df.astype(str).values:
        lines.append("| " + " | ".join(v.replace("|", "\\|").replace("\n", " ") for v in row) + " |")
    return "\n".join(lines)


def publish(md_path: Path, formats=("pdf", "docx")):
    """Convert a Markdown file to PDF (via HTML + headless Chrome) and DOCX next to it."""
    try:
        _convert(md_path, formats)
    except (ImportError, OSError, RuntimeError, subprocess.CalledProcessError) as e:
        print(f"[reporting] skipped PDF/DOCX export of {Path(md_path).name}: {e}")


def _convert(md_path, formats):
    import pypandoc
    md_path = Path(md_path)
    css = C.ROOT / "docs" / "style.css"
    res = f"{md_path.parent}:{C.ROOT / 'docs'}"
    if "docx" in formats:
        pypandoc.convert_file(str(md_path), "docx", outputfile=str(md_path.with_suffix(".docx")),
                              extra_args=[f"--resource-path={res}"])
    if "pdf" in formats:
        html = md_path.with_suffix(".html")
        pypandoc.convert_file(str(md_path), "html", outputfile=str(html),
                              extra_args=["--standalone", "--embed-resources", f"--css={css}", f"--resource-path={res}"])
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={md_path.with_suffix('.pdf')}", str(html)],
                       check=True, capture_output=True)
        html.unlink()
