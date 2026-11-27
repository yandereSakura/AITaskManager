"""Формирование PDF-отчёта по задачам (замена fpdf из методички: у FPDF.multi_cell нет параметра html)."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

pdfmetrics.registerFont(TTFont('DejaVu', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', 'C:/Windows/Fonts/arialbd.ttf'))

df = pd.read_csv("tasks_data.csv", encoding="utf-8-sig", parse_dates=["Дата создания"])
names = {"new": "Новая", "in_progress": "В процессе", "done": "Выполнена"}
by_status = df["Статус"].value_counts().reindex(names).fillna(0).astype(int)
per_day = df.groupby(df["Дата создания"].dt.date).size()

plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(7, 3))
ax.plot(per_day.index, per_day.values, marker="o", color="#0140AA")
ax.set_title("Задачи, созданные по дням"); ax.set_ylabel("Количество"); ax.grid(alpha=.3)
fig.autofmt_xdate(); fig.tight_layout(); fig.savefig("chart_per_day.png", dpi=150); plt.close(fig)

st = getSampleStyleSheet()
H = ParagraphStyle("H", parent=st["Title"], fontName="DejaVu-Bold", fontSize=16)
B = ParagraphStyle("B", parent=st["BodyText"], fontName="DejaVu", fontSize=10)
doc = SimpleDocTemplate("tasks_report.pdf", pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
rows = [["Статус", "Количество", "Доля"]] + [
    [names[k], int(v), f"{v / len(df):.1%}"] for k, v in by_status.items()
] + [["Всего", len(df), "100%"]]
t = Table(rows, colWidths=[6*cm, 4*cm, 4*cm])
t.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), "DejaVu"), ("FONTNAME", (0, 0), (-1, 0), "DejaVu-Bold"),
    ("FONTNAME", (0, -1), (-1, -1), "DejaVu-Bold"),
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#03255E")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), .5, colors.HexColor("#9BBBE8")), ("ALIGN", (1, 0), (-1, -1), "CENTER"),
]))
doc.build([
    Paragraph("Отчёт по задачам AITaskManager", H),
    Paragraph(f"Период: {per_day.index.min():%d.%m.%Y} – {per_day.index.max():%d.%m.%Y}. "
              f"Всего задач: {len(df)}. В среднем в день: {per_day.mean():.1f}.", B),
    Spacer(1, .5*cm), t, Spacer(1, .6*cm), Image("chart_per_day.png", width=16*cm, height=6.9*cm),
])
print("Отчёт успешно сформирован как tasks_report.pdf")
