"""Excel-отчёт по задачам AITaskManager (домашнее задание лаб. 8, вариант Excel)."""
import pandas as pd
from datetime import timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.worksheet.properties import PageSetupProperties

df = pd.read_csv("tasks_data.csv", encoding="utf-8-sig", parse_dates=["Дата создания"])
F = "Arial"
hdr_fill = PatternFill("solid", fgColor="03255E")
hdr_font = Font(name=F, bold=True, color="FFFFFF")
thin = Side(style="thin", color="9BBBE8")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
inp = Font(name=F, color="0000FF")  # введённые вручную значения

wb = Workbook()

# ---------- Лист "Данные" ----------
ws = wb.active
ws.title = "Данные"
heads = ["ID", "Название", "Описание", "Статус", "Дата создания", "День"]
ws.append(heads)
for i, r in enumerate(df.itertuples(index=False), start=2):
    ws.append([r[0], r[1], r[2], r[3], r[4].to_pydatetime(), f"=INT(E{i})"])
last = len(df) + 1
for c in ws[1]:
    c.font, c.fill, c.border = hdr_font, hdr_fill, box
    c.alignment = Alignment(horizontal="center", vertical="center")
for row in ws.iter_rows(min_row=2, max_row=last):
    for c in row:
        c.font, c.border = Font(name=F), box
    row[4].number_format = "DD.MM.YYYY HH:MM"
    row[5].number_format = "DD.MM.YYYY"
for col, w in zip("ABCDEF", [6, 28, 52, 14, 20, 14]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:F{last}"

# ---------- Лист "Сводка" ----------
sm = wb.create_sheet("Сводка")
sm["A1"] = "Сводный отчёт по задачам AITaskManager"
sm["A1"].font = Font(name=F, bold=True, size=14, color="0140AA")
sm["A2"] = "Источник: лист «Данные» (имитационные данные, структура как у export_tasks.py). Синий цвет — вводимые значения."
sm["A2"].font = Font(name=F, italic=True, size=9, color="555555")

# Показатели по статусам
sm["A4"], sm["B4"], sm["C4"], sm["D4"] = "Статус (в БД)", "Название", "Количество", "Доля"
status_rows = [("new", "Новая"), ("in_progress", "В процессе"), ("done", "Выполнена")]
for i, (k, name) in enumerate(status_rows, start=5):
    sm[f"A{i}"], sm[f"B{i}"] = k, name
    sm[f"A{i}"].font = inp
    sm[f"C{i}"] = f"=COUNTIF(Данные!$D$2:$D${last},A{i})"
    sm[f"D{i}"] = f"=IF($C$8=0,0,C{i}/$C$8)"
    sm[f"D{i}"].number_format = "0.0%"
sm["B8"], sm["C8"], sm["D8"] = "Всего", "=SUM(C5:C7)", "=SUM(D5:D7)"
sm["D8"].number_format = "0.0%"
sm["F4"], sm["G4"] = "Показатель", "Значение"
sm["F5"], sm["G5"] = "Задач в день: среднее", "=AVERAGE(C13:C42)"
sm["F6"], sm["G6"] = "Задач в день: минимум", "=MIN(C13:C42)"
sm["F7"], sm["G7"] = "Задач в день: максимум", "=MAX(C13:C42)"
sm["F8"], sm["G8"] = "Доля выполненных", "=D7"
sm["G5"].number_format = "0.0"
sm["G8"].number_format = "0.0%"

# Задачи по дням
sm["A11"] = "Динамика создания задач по дням"
sm["A11"].font = Font(name=F, bold=True, size=12, color="0140AA")
sm["A12"], sm["B12"], sm["C12"] = "Дата", "День недели", "Создано задач"
first_day = df["Дата создания"].min().normalize()
sm["E11"] = "Первая дата периода (ввод):"
sm["E11"].font = Font(name=F, size=9)
sm["F11"] = first_day.to_pydatetime()
sm["F11"].number_format = "DD.MM.YYYY"
sm["F11"].font = inp
for k in range(30):
    r = 13 + k
    sm[f"A{r}"] = "=$F$11" if k == 0 else f"=A{r-1}+1"
    sm[f"A{r}"].number_format = "DD.MM.YYYY"
    sm[f"B{r}"] = f'=CHOOSE(WEEKDAY(A{r},2),"пн","вт","ср","чт","пт","сб","вс")'
    sm[f"C{r}"] = f"=COUNTIF(Данные!$F$2:$F${last},A{r})"
for rng in ("A4:D4", "F4:G4", "A12:C12"):
    for row in sm[rng]:
        for c in row:
            c.font, c.fill, c.border = hdr_font, hdr_fill, box
            c.alignment = Alignment(horizontal="center", wrap_text=True)
for rng in ("A5:D8", "F5:G8", "A13:C42"):
    for row in sm[rng]:
        for c in row:
            c.border = box
            if c.font != inp:
                c.font = Font(name=F, bold=(c.row == 8 and rng == "A5:D8"))
for r in range(5, 8):
    sm[f"A{r}"].font = inp
for col, w in zip("ABCDEFG", [16, 16, 16, 12, 30, 26, 12]):
    sm.column_dimensions[col].width = w

# Диаграммы
line = LineChart()
line.title = "Задачи, созданные по дням"
line.y_axis.title, line.x_axis.title = "Количество задач", "Дата"
line.add_data(Reference(sm, min_col=3, min_row=12, max_row=42), titles_from_data=True)
line.set_categories(Reference(sm, min_col=1, min_row=13, max_row=42))
line.x_axis.number_format = "DD.MM"
line.legend = None
for ser in line.series:
    ser.smooth = False
    ser.marker.symbol = "circle"
line.height, line.width = 8.5, 20
line.roundedCorners = False
line.title.overlay = False
line.x_axis.delete = False
line.y_axis.delete = False
sm.add_chart(line, "I4")

bar = BarChart()
bar.type = "col"
bar.title = "Задачи по статусам"
bar.y_axis.title = "Количество задач"
bar.add_data(Reference(sm, min_col=3, min_row=4, max_row=7), titles_from_data=True)
bar.set_categories(Reference(sm, min_col=2, min_row=5, max_row=7))
bar.legend = None
bar.dataLabels = DataLabelList()
bar.dataLabels.showVal = True
bar.dataLabels.showSerName = False
bar.dataLabels.showCatName = False
bar.dataLabels.showLegendKey = False
bar.height, bar.width = 8.5, 12
bar.roundedCorners = False
bar.title.overlay = False
bar.x_axis.delete = False
bar.y_axis.delete = False
sm.add_chart(bar, "I22")

for sh in (ws, sm):
    sh.page_setup.orientation = "landscape"
    sh.page_setup.fitToWidth = 1
    sh.page_setup.fitToHeight = 0
    sh.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
wb.save("tasks_report.xlsx")
print("Сохранено: tasks_report.xlsx")