"""PDF export of the final strategy report."""
from fpdf import FPDF

from .agents import AGENTS

TITLES = {"validation": "Idea Validation", "market": "Market Research",
          "competition": "Competitor Analysis", "business": "Business Model",
          "finance": "Financial Plan", "pitch": "Investor Pitch"}


def clean(value) -> str:
    text = str(value)
    for old, new in {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
                     "\u2013": "-", "\u2014": "-", "\u2011": "-", "\u2022": "-",
                     "\u2192": "->", "\u2248": "~", "\u202f": " "}.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


def build_pdf(idea: str, results: dict) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(True, 15)
    pdf.add_page()

    def write(text, size=11, style="", gap=1):
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(0, size * 0.5, clean(text), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(gap)

    def label(key):
        return key.replace("_", " ").title()

    write("Startup Strategy Report", 22, "B", 3)
    write(idea, 11, "I", 4)
    for name in AGENTS:
        write(TITLES[name], 15, "B", 2)
        for key, value in results[name].items():
            write(label(key), 11, "B")
            if key == "forecast":
                for r in value:
                    write(f"Month {r['month']}: revenue ${r['revenue']:,}, expenses "
                          f"${r['expenses']:,}, cash ${r['cash']:,}", 9, gap=0)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        item = "; ".join(f"{label(k)}: {v}" for k, v in item.items())
                    write(f"- {item}")
            else:
                write("Not reached" if value is None else value)
    write("AI-generated estimates. Verify market, competitor and financial figures.", 9, "I")
    return bytes(pdf.output())
