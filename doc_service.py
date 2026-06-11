from pathlib import Path
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

BASE_DIR = Path("backend/generated_docs")

FOLDERS = {
    "email": BASE_DIR / "emails",
    "note": BASE_DIR / "notes",
    "summary": BASE_DIR / "summaries",
    "report": BASE_DIR / "reports",
}

for folder in FOLDERS.values():
    folder.mkdir(parents=True, exist_ok=True)


def clean_filename(title: str):
    return "".join(c if c.isalnum() or c in " _-" else "_" for c in title).replace(" ", "_")


async def generate_file(title: str, content: str, fmt: str = "pdf", doc_type: str = "note"):
    folder = FOLDERS.get(doc_type, BASE_DIR / "notes")
    folder.mkdir(parents=True, exist_ok=True)

    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{clean_filename(title)}.{fmt}"
    filepath = folder / filename

    if fmt == "pdf":
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph(title, styles["Title"]))
        story.append(Spacer(1, 12))

        for line in content.split("\n"):
            if line.strip():
                safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(safe_line, styles["BodyText"]))
                story.append(Spacer(1, 6))

        doc.build(story)
        return str(filepath)

    filepath.write_text(content, encoding="utf-8")
    return str(filepath)