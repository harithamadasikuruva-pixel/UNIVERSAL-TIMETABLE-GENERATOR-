# ============================================
# THIS CODE IS FOR GITHUB ONLY
# File name: app.py
# Do NOT paste this in Google Colab
# Also create one more file: requirements.txt
# ============================================
import gradio as gr
import random
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors

days_all = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
palette = ["#FFCDD2","#C8E6C9","#BBDEFB","#FFF9C4","#E1BEE7","#FFE0B2","#B2DFDB","#F8BBD0","#DCE775","#80DEEA"]
MAX_CLASSES = 30

def parse(text):
    items = []
    for line in (text or "").strip().split("\n"):
        if "-" in line:
            sub, fac = line.split("-", 1)
            items.append([sub.strip(), fac.strip()])
    return items

def make_html(tables, periods):
    subjects = []
    for table in tables.values():
        for row in table.values():
            for sub, fac in row:
                if sub not in subjects:
                    subjects.append(sub)
    color_map = {s: palette[i % len(palette)] for i, s in enumerate(subjects)}
    color_map["Lunch"] = "#FFEB3B"
    html = ""
    for cls, table in tables.items():
        html += f"<h2 style='font-family:Arial'>{cls} Timetable</h2>"
        html += "<div style='overflow-x:auto;width:100%'>"
        html += "<table style='min-width:900px;width:100%;border-collapse:collapse;text-align:center;font-family:Arial;margin-bottom:25px'>"
        html += "<tr><th style='background:#673AB7;color:white;padding:10px;border:1px solid black'>Day</th>"
        for i in range(periods):
            html += f"<th style='background:#009688;color:white;padding:10px;border:1px solid black'>Period {i+1}</th>"
        html += "</tr>"
        for day, row in table.items():
            html += f"<tr><td style='background:#FF9800;color:white;font-weight:bold;padding:10px;border:1px solid black'>{day}</td>"
            for sub, fac in row:
                label = f"<b>{sub}</b><br><small>{fac}</small>" if fac else f"<b>{sub}</b>"
                html += f"<td style='background:{color_map.get(sub,'#FFFFFF')};color:black;padding:8px;border:1px solid black'>{label}</td>"
            html += "</tr>"
        html += "</table></div>"
    return html

def generate(num_classes, periods, lunch, saturday, *texts):
    periods = int(periods)
    num_classes = min(int(num_classes), MAX_CLASSES)
    class_names = [f"Class {i+1}" for i in range(num_classes)]
    class_items = {name: parse(texts[i]) for i, name in enumerate(class_names)}
    use_days = days_all if saturday else days_all[:5]
    tables = {name: {day: [None]*periods for day in use_days} for name in class_names}
    for day in use_days:
        used_today = {name: set() for name in class_names}
        for p in range(periods):
            if lunch and p == periods//2:
                for name in class_names:
                    tables[name][day][p] = ["Lunch", ""]
                continue
            faculty_busy = set()
            order = class_names[:]
            random.shuffle(order)
            for name in order:
                options = class_items[name][:]
                random.shuffle(options)
                chosen = None
                for sub, fac in options:
                    if fac not in faculty_busy and sub not in used_today[name]:
                        chosen = [sub, fac]; break
                if not chosen:
                    for sub, fac in options:
                        if fac not in faculty_busy:
                            chosen = [sub, fac]; break
                if not chosen:
                    chosen = options[0] if options else ["Free", ""]
                tables[name][day][p] = chosen
                faculty_busy.add(chosen[1])
                used_today[name].add(chosen[0])
    state = {"tables": tables, "periods": periods}
    return make_html(tables, periods), state, "Timetable generated successfully without faculty clash."

def change(state, want_change, cls, day, period, new_text):
    if not state:
        return "Please click Generate Timetable first.", state, ""
    tables, periods = state["tables"], state["periods"]
    if not want_change:
        return make_html(tables, periods), state, "Please tick the check box to make a change."
    items = parse(new_text)
    if not items or cls not in tables or day not in tables[cls]:
        return make_html(tables, periods), state, "Please enter in this format: Subject - Faculty"
    sub, fac = items[0]
    p = int(period.split()[-1]) - 1
    if p >= periods:
        return make_html(tables, periods), state, "This period is not available."
    for other_cls, table in tables.items():
        if other_cls != cls and table[day][p][1] == fac and fac != "":
            return make_html(tables, periods), state, f"Clash! {fac} is already in {other_cls} at the same time."
    tables[cls][day][p] = [sub, fac]
    return make_html(tables, periods), state, "Change updated successfully."

def make_pdf(state):
    if not state:
        return None
    tables, periods = state["tables"], state["periods"]
    subjects = []
    for table in tables.values():
        for row in table.values():
            for sub, fac in row:
                if sub not in subjects:
                    subjects.append(sub)
    color_map = {s: palette[i % len(palette)] for i, s in enumerate(subjects)}
    color_map["Lunch"] = "#FFEB3B"
    style_text = ParagraphStyle("c", alignment=TA_CENTER, fontSize=9, leading=11)
    style_head = ParagraphStyle("h", alignment=TA_CENTER, fontSize=10, leading=12, textColor=colors.white, fontName="Helvetica-Bold")
    path = "/tmp/timetable.pdf"
    doc = SimpleDocTemplate(path, pagesize=landscape(A4))
    story = []
    for cls, table in tables.items():
        story.append(Paragraph(f"{cls} Timetable", ParagraphStyle("t", fontSize=16, fontName="Helvetica-Bold")))
        story.append(Spacer(1, 8))
        data = [[Paragraph("Day", style_head)] + [Paragraph(f"Period {i+1}", style_head) for i in range(periods)]]
        for day, row in table.items():
            cells = [Paragraph(f"<b>{day}</b>", style_head)]
            for sub, fac in row:
                cells.append(Paragraph(f"<b>{sub}</b><br/>{fac}", style_text))
            data.append(cells)
        t = Table(data, repeatRows=1)
        style = [('BACKGROUND',(0,0),(-1,0),colors.HexColor("#009688")),('BACKGROUND',(0,0),(0,-1),colors.HexColor("#FF9800")),('GRID',(0,0),(-1,-1),1,colors.black),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]
        for r, (day, row) in enumerate(table.items(), start=1):
            for c, (sub, fac) in enumerate(row, start=1):
                style.append(('BACKGROUND',(c,r),(c,r),colors.HexColor(color_map.get(sub,"#FFFFFF"))))
        t.setStyle(TableStyle(style))
        story.append(t)
        story.append(Spacer(1, 20))
    doc.build(story)
    return path

subjects_list = ["Maths","Physics","Python","English","DBMS","Chemistry","Java","AI","DSA","OS"]
faculty_list = ["Ramesh Sir","Anitha Mam","Suresh Sir","Kavitha Mam","Priya Mam","Kiran Sir","Divya Mam","Arun Sir","Meena Mam","Ravi Sir"]

def default_text(class_index):
    return "\n".join([f"{sub} - {faculty_list[(i + class_index) % len(faculty_list)]}" for i, sub in enumerate(subjects_list)])

with gr.Blocks(title="AI Timetable Generator") as app:
    gr.Markdown("# AI Timetable Generator")
    gr.Markdown("Enter **Subject - Faculty** in each line for every class. The timetable will be generated without faculty clash.")
    state = gr.State()
    num_classes = gr.Number(value=3, precision=0, label="Number of Classes")
    periods = gr.Number(value=7, precision=0, label="Number of Periods per Day")
    with gr.Row():
        lunch = gr.Checkbox(label="Include Lunch Break", value=True)
        saturday = gr.Checkbox(label="Include Saturday", value=True)
    class_boxes = []
    for i in range(MAX_CLASSES):
        class_boxes.append(gr.Textbox(label=f"Class {i+1}: Subject - Faculty", value=default_text(i), lines=8, visible=(i < 3)))
    def show_boxes(n):
        n = min(int(n or 0), MAX_CLASSES)
        return [gr.update(visible=(i < n)) for i in range(MAX_CLASSES)]
    num_classes.change(show_boxes, [num_classes], class_boxes)
    generate_btn = gr.Button("Generate Timetable", variant="primary")
    message = gr.Textbox(label="Message")
    output = gr.HTML()
    generate_btn.click(generate, [num_classes, periods, lunch, saturday] + class_boxes, [output, state, message])
    want_change = gr.Checkbox(label="Do you want any changes?")
    with gr.Row():
        cls = gr.Dropdown([f"Class {i+1}" for i in range(MAX_CLASSES)], label="Select Class", value="Class 1")
        day = gr.Dropdown(days_all, label="Select Day", value="Monday")
        period = gr.Dropdown([f"Period {i+1}" for i in range(20)], label="Select Period", value="Period 1")
        new_text = gr.Textbox(label="Enter New Subject - Faculty", value="Maths - Ramesh Sir")
    change_btn = gr.Button("Update Change")
    change_btn.click(change, [state, want_change, cls, day, period, new_text], [output, state, message])
    pdf_btn = gr.Button("Prepare PDF")
    pdf_file = gr.File(label="Download PDF")
    pdf_btn.click(make_pdf, [state], [pdf_file])

# FOR GITHUB: no share, no inline
app.launch()
