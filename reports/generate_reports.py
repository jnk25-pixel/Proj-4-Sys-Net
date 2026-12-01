#!/usr/bin/env python3
"""Recreate the project reports from the recorded benchmark results.

Requires ReportLab. Run from the repository root: python3 reports/generate_reports.py
"""
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle', parent=styles['Title'], fontSize=19, leading=23, spaceAfter=12, textColor=colors.HexColor('#17324d')))
styles.add(ParagraphStyle(name='Sub', parent=styles['Heading2'], fontSize=11, leading=14, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor('#17324d')))
styles.add(ParagraphStyle(name='BodyReport', parent=styles['BodyText'], fontSize=10, leading=14, spaceAfter=7))
styles.add(ParagraphStyle(name='SmallReport', parent=styles['BodyText'], fontSize=8.5, leading=11, spaceAfter=5))
styles.add(ParagraphStyle(name='CenterSmall', parent=styles['SmallReport'], alignment=TA_CENTER))
P = lambda text: Paragraph(text, styles['BodyReport'])
H = lambda text: Paragraph(text, styles['Sub'])
S = lambda text: Paragraph(text, styles['SmallReport'])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#657588'))
    canvas.drawString(54, 37, 'COP4634 | Project 4: Memory Management')
    canvas.drawRightString(558, 37, str(doc.page))
    canvas.restoreState()


def document(filename, story):
    SimpleDocTemplate(filename, pagesize=(612, 792), leftMargin=54, rightMargin=54,
                      topMargin=48, bottomMargin=55, title=filename).build(story, onFirstPage=footer, onLaterPages=footer)


def table(rows, widths):
    t = Table(rows, colWidths=widths, hAlign='LEFT', repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e6edf3')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#17324d')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9), ('LEADING', (0,0), (-1,-1), 12),
        ('VALIGN', (0,0), (-1,-1), 'TOP'), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('LINEBELOW', (0,0), (-1,0), .6, colors.HexColor('#b5c6d3')),
        ('LINEBELOW', (0,1), (-1,-1), .25, colors.HexColor('#d5dfe6')),
    ]))
    return t


def chart():
    d = Drawing(500, 190)
    vals = [('Write row', .0219198), ('Write column', .3679004), ('Read row', .0228529), ('Read column', .2608819)]
    x0, width = 115, 305
    for i, (label, value) in enumerate(vals):
        y = 145 - i*32
        d.add(String(x0-8, y+7, label, textAnchor='end', fontName='Helvetica', fontSize=9))
        d.add(Rect(x0, y, width * value / .4, 19, fillColor=colors.HexColor('#2874a6') if 'row' in label else colors.HexColor('#e48643'), strokeColor=None))
        d.add(String(x0 + width*value/.4 + 5, y+5, '%.6f' % value, fontName='Helvetica', fontSize=9))
    d.add(Line(x0, 18, x0+width, 18, strokeColor=colors.HexColor('#8497a8')))
    for n in range(5):
        x=x0+n*width/4
        d.add(Line(x, 15, x, 21, strokeColor=colors.HexColor('#8497a8')))
        d.add(String(x, 3, '%.1f' % (n*.1), textAnchor='middle', fontName='Helvetica', fontSize=8))
    d.add(String(498, 3, 'seconds / pass', textAnchor='end', fontName='Helvetica', fontSize=8))
    return d


experiment = [
    Paragraph('Matrix access experiment', styles['ReportTitle']),
    P('COP4634 - Project 4 | Measurements recorded December 1, 2026'),
    H('Purpose and method'),
    P('The program compares row-major and column-major reads and writes of a global 20,480 by 4,096 character matrix (83,886,080 bytes, or 80 MiB). Each test visits every element, ten times. A monotonic clock measures the entire group of ten passes; the reported time is elapsed seconds divided by ten. The tests run in the order shown below, with no element values printed.'),
    P('The matrix is volatile so that the compiler must perform each access even in an optimized build. Its base is aligned to 4,096 bytes. The first row-write pass includes the cost of first touching the global array; later tests operate on memory that has already been touched.'),
    H('Test environment'),
    P('macOS 15.1 (build 24B2082), ARM64; Apple clang 16.0.0; build flags <font name="Courier">-std=c++11 -O2 -Wall -Wextra -Wpedantic</font>. The operating-system page size reported by <font name="Courier">getconf PAGESIZE</font> was 16,384 bytes, so each 4,096-byte aligned row fits within a page. If the matrix base is also 16 KiB aligned, four rows fit per page; otherwise the matrix spans one additional page.'),
    H('Results'),
    chart(),
    S('Figure 1. One program run; each bar is the mean of ten complete matrix passes. Shorter is faster.'),
    PageBreak(),
    Paragraph('Results and interpretation', styles['ReportTitle']),
    table([['Operation', 'Seconds / pass', 'Comparison'],
           ['Write row', '0.021919800', 'Baseline for writes'],
           ['Write column', '0.367900400', '16.78 times row-write time'],
           ['Read row', '0.022852900', 'Baseline for reads'],
           ['Read column', '0.260881900', '11.42 times row-read time']], [150, 145, 209]),
    H('Observations and implications'),
    P('Both column-major operations were slower on this run. C++ stores each row contiguously. A row-major traversal accesses neighboring bytes, so each fetched cache line can serve many consecutive accesses. A column-major traversal jumps 4,096 bytes between rows; it revisits adjacent bytes only after stepping through all 20,480 rows. This poor spatial and translation locality can increase cache and address-translation pressure. These results are consistent with those effects, but this program does not measure cache misses or page faults, so it cannot assign the slowdown to any one cause.'),
    P('For large row-major arrays, traversing consecutive columns in the inner loop can reduce memory-system overhead. When an algorithm needs column-oriented work, blocking the traversal into small tiles can improve locality. The best choice still depends on the machine and workload.'),
    H('Implementation and testing notes'),
    P('The measured code compiled without warnings with the flags above and completed all four tests. The primary measurement concern is preventing the optimizer from removing unused reads or redundant writes; volatile accesses address this, although they also limit optimization and make the results specific to this implementation. Clock-call errors produce a nonzero exit status.'),
    P('This is one run, not a statistical comparison across runs. Test order, first-touch costs, background activity, caching, processor behavior and the 16 KiB system pages can affect the timings. For a stronger comparison, repeat independent runs, vary or balance the test order, and separately measure first-touch and steady-state behavior. The theoretical page-fault calculation in the companion report uses the assignment\'s 4 KiB pages and is not a measurement from this Mac.'),
    H('Conclusion'),
    P('In this run, sequential row traversal was substantially faster than the corresponding strided column traversal for both reads and writes. Array layout and traversal order can therefore have a large practical effect on execution time.'),
]
document('reportExperiment.pdf', experiment)


def layout_diagram():
    d=Drawing(500, 145)
    d.add(String(0, 130, 'Each process: 10 physical frames', fontName='Helvetica-Bold', fontSize=10))
    for i in range(10):
        x = i*49
        fill = colors.HexColor('#cfdce8') if i<2 else colors.HexColor('#f8dfc9')
        d.add(Rect(x,70,45,45,fillColor=fill,strokeColor=colors.HexColor('#7e93a4')))
        d.add(String(x+22.5,96,'F%d' % i,textAnchor='middle',fontSize=8))
        d.add(String(x+22.5,81,'code' if i==0 else ('stack' if i==1 else 'array'),textAnchor='middle',fontSize=7))
    d.add(String(0,47,'2 frames reserved',fontSize=9))
    d.add(String(100,47,'8 frames available to matrix pages, managed by LRU',fontSize=9))
    d.add(String(0,18,'Virtual matrix: row 0 = page 0 | row 1 = page 1 | ... | row 20,479 = page 20,479',fontSize=8.5))
    return d

pf = [
    Paragraph('Page-fault analysis', styles['ReportTitle']),
    P('COP4634 - Project 4 | Processes A and B read the same-sized matrix independently.'),
    H('Model and assumptions'),
    P('Use the assignment\'s 4,096-byte pages and 20,480 rows of 4,096 one-byte characters. Assume the matrix begins on a page boundary, so each row occupies exactly one page. Each process has ten frames; code and stack occupy two throughout the analysis, leaving eight for matrix pages. LRU chooses among these eight. Count only matrix-data faults, starting with no matrix pages resident; code and stack loading faults are excluded. There is no sharing of resident pages between the separate processes.'),
    layout_diagram(),
    H('A: Read Row'),
    P('A accesses all 4,096 characters of row 0, then all of row 1, and so on. The first access to each row faults; the remaining 4,095 accesses in that row hit while its page is resident. Once A moves on, that row is not needed again during the pass. Thus each of the 20,480 matrix pages faults once.'),
    P('<b>A: 20,480 faults per full pass.</b>'),
    H('B: Read Column'),
    P('B accesses one character from row 0, then row 1, through row 20,479, before returning to row 0 for the next column. Each access in a column refers to a different page. Between two references to the same row page, B references 20,479 distinct other matrix pages. Since only eight matrix pages fit, LRU evicts that page long before it is needed again. Every matrix access faults.'),
    P('<b>B: 20,480 x 4,096 = 83,886,080 faults per full pass.</b>'),
    PageBreak(),
    Paragraph('LRU trace and totals', styles['ReportTitle']),
    P('The following simplified trace shows matrix-frame contents from least to most recently used. A dash marks an empty frame. Each reference shown is a matrix page; code and stack remain in their two reserved frames.'),
    table([['Reference', 'Result', 'Eight matrix frames after reference (LRU to MRU)'],
           ['page 0', 'fault', '0  -  -  -  -  -  -  -'],
           ['pages 1 through 7', '7 more faults', '0  1  2  3  4  5  6  7'],
           ['page 8', 'fault; evict 0', '1  2  3  4  5  6  7  8'],
           ['... page 20,479', 'fault', '20,472 ... 20,479'],
           ['next column: page 0', 'fault; evict 20,472', '20,473 ... 20,479  0']], [125, 115, 264]),
    Spacer(1, 12),
    P('For A, subsequent characters in the current row refer to the same page and hit. For B, the trace wraps after page 20,479 and starts at page 0 for each of the 4,096 columns. The reuse distance exceeds the eight available frames for every page.'),
    H('If each experiment repeats ten complete passes'),
    table([['Process', 'Faults per pass', 'Faults for 10 passes'],
           ['A: Read Row', '20,480', '204,800'],
           ['B: Read Column', '83,886,080', '838,860,800']], [190, 140, 174]),
    Spacer(1, 10),
    P('At the end of each pass only the final eight matrix pages can remain. The next pass starts at page 0 and evicts those pages before reaching them again, so every pass has the same fault count. This assumes the same eight-frame LRU model throughout.'),
    H('Scope'),
    P('These are theoretical data-page faults, not the measured hardware behavior of the benchmark. A different matrix alignment, page size, frame allocation, initial residency, replacement policy, or accounting for code and stack faults can change the total. In particular, the experiment machine reported 16 KiB pages; it is not the 4 KiB-page model used here.'),
]
document('reportPF.pdf', pf)
