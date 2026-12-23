"""Versione inglese delle schede di wp-content/uploads/2015/07/tutteleschede.pdf.

Genera schede.html (accanto a questo file) e lo stampa in PDF con Edge headless:
    python tools/schede_en/schede.py
Uscita: wp-content/uploads/2015/07/tutteleschede-en.pdf
"""
import subprocess
from pathlib import Path

QUI = Path(__file__).resolve().parent
REPO = QUI.parent.parent
PDF = REPO / "wp-content/uploads/2015/07/tutteleschede-en.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def v(s):  # variabile in corsivo
    return f"<i>{s}</i>"


def frac(n, d):
    return f'<span class="fr"><span>{n}</span><span>{d}</span></span>'


def sup(s):
    return f"<sup>{s}</sup>"


MENO = "\u2212"

PARERE = """
<p class="parere-tit">Please give us your opinion on this worksheet:</p>
<table class="parere">
<tr><td class="n">1.</td><td class="q">How did you find the instructions on this worksheet? Use a scale from 1 to 10, where 1 = very easy, 10 = very difficult:</td><td></td></tr>
{righe}
<tr><td class="n">{n4}.</td><td class="q">Did you like the activity? Use a scale from 1 to 10, where 1 = I didn’t like it at all, 10 = I liked it very much:<br>Any comments?</td><td></td></tr>
</table>"""
PARERE_4 = PARERE.format(
    righe='<tr><td class="n">2.</td><td class="q">Did you have any difficulties?</td><td></td></tr>\n'
          '<tr><td class="n">3.</td><td class="q">If so, where?</td><td></td></tr>', n4=4)
PARERE_3 = PARERE.format(
    righe='<tr><td class="n">2.</td><td class="q">Did you have any difficulties? If so, where?</td><td></td></tr>', n4=3)


def tabella(voci, larg="38%", sigle=None):
    righe = []
    for i, t in enumerate(voci):
        s = sigle[i] if sigle else f"{i + 1})"
        righe.append(f'<tr><td class="n">{s}</td><td style="width:{larg}">{t}</td><td></td></tr>')
    return '<table class="voci">' + "".join(righe) + "</table>"


def righe_scrittura(n=15):
    return '<div class="righe">' + '<div></div>' * n + "</div>"


def blocchi(voci, sottorighe=4, larg="16%", sigle="abcd"):
    righe = []
    for i, t in enumerate(voci):
        for k in range(sottorighe):
            if k == 0:
                righe.append(f'<tr><td class="n" rowspan="{sottorighe}">{sigle[i]})</td>'
                             f'<td rowspan="{sottorighe}" style="width:{larg}">{t}</td><td></td></tr>')
            else:
                righe.append("<tr><td></td></tr>")
    return '<table class="blocchi">' + "".join(righe) + "</table>"


schede = []

# 1
schede.append(("From natural language to formal language with numbers", f"""
<p><b>Translate the following sentences from English into mathematical language</b><br>
<span class="rosso">Careful!</span> We are not interested in you working out the result. e.g. <i>add 7 to 5</i> becomes 5 + 7</p>
{tabella(["Subtract 3 from 7", "From 3 take away 7", "Calculate the product of 10 and 5", "Double 13",
          "Double the sum of 3 and 5", "Add 3 to double 5", "Calculate the square of three times 2",
          "Calculate three times the square of 4", "Subtract 3 from four times 15", "Subtract four times 3 from 15"], "42%")}
{PARERE_4}"""))

# 2
schede.append(("From natural language to formal language in algebra", f"""
<p><b>Translate the following sentences from English into mathematical language</b></p>
{tabella([f"Subtract {v('x')} from {v('y')}", f"Write the product of {v('a')} and {v('b')}", f"Double {v('n')}",
          f"Double the sum of {v('a')} and {v('b')}", f"Add {v('a')} to double {v('b')}", f"Write the square of {v('x')}",
          f"Write the square of three times {v('x')}", f"Write three times the square of {v('x')}",
          f"Write the successor of {v('z')}", f"Subtract {v('t')} from four times {v('s')}",
          f"Subtract four times {v('t')} from {v('s')}"], "42%")}
{PARERE_4}"""))

# 3
a, b, x, y, n = v("a"), v("b"), v("x"), v("y"), v("n")
schede.append(("From algebraic language to natural language", f"""
<p><b>Translate the following sentences from mathematical language into English</b></p>
{tabella([f"{frac(1, 2)}{a}", frac(a, 2), f"{a} ÷ 2", f"{x} + 3{y}", f"({a} + {b}) × 3",
          f"({a} + {b}){sup(2)}", f"{a}{sup(2)} + {b}{sup(2)}"], "37%")}"""))

# 4
schede.append(("From natural language to algebraic language and vice versa", f"""
<p>Find the mathematical sentences that correspond to these translations:</p>
<ol class="frasi">
<li>The sum of {y} and the cube of three times {x}</li>
<li>The sum of 3 and half of {x}</li>
<li>The product of the square of {x} and the cube of the difference between {a} and {b}</li>
</ol>
<p>choosing them from the following:</p>
{tabella([f"{frac(1, 2)}{x} + 3", f"{x}{sup(2)}({a} {MENO} {b}){sup(3)}", f"{y} + (3{x}){sup(3)}",
          f"[{x}{sup(2)}({a} {MENO} {b})]{sup(3)}", f"(3 + {x}){frac(1, 2)}", f"{y} + 3{x}{sup(3)}"],
         "21%", sigle=[f"{c})" for c in "abcdef"])}"""))

# 5
schede.append(("From natural language to algebraic language: relations between data", f"""
<p>Translate the following sentences from natural language into algebraic language:</p>
{tabella([f"{a} is double {b}", f"{a} is half of {b}", f"{a} is the successor of {b}",
          f"{a} is 5 more than {b}", f"{a} is the square of {b}",
          f"double {a} is the number that comes just before {b}"], "32%")}"""))

# 6-8
situazioni = [
    ("Anna, Beatrice and Clara are sisters. We know that Anna is the eldest, and that Beatrice is 2 years younger than Anna "
     "and 3 years older than Clara.<br>"
     '<span class="rientro">a) use three letters for the sisters’ ages and write formulas for the relationships between their ages</span><br>'
     '<span class="rientro">b) if the three sisters together are 35 years old, can you work out how old each of them is?</span><br>'
     "Explain your reasoning."),
    ("<b>In our school, there are 6 times as many students as teachers.<br>"
     "Choose two letters to stand for the number of students and the number of teachers.<br>"
     "Write a formula for the relationship between the number of students and the number of teachers.<br><br>"
     "Explain your reasoning.</b>"),
    ("<b>At the school café, for every 5 mini pizzas sold, 3 coffees are made.<br>"
     "Choose 2 letters to stand for the number of mini pizzas and the number of coffees.<br>"
     "Write a formula for the relationship between the number of mini pizzas and the number of coffees.<br><br>"
     "Explain your reasoning.</b>"),
]
for i, t in enumerate(situazioni):
    schede.append(("Expressing relations between data", f"""
<p>Situation {i + 1}</p>
<p class="situazione">{t}</p>
{righe_scrittura()}"""))

# 9
schede.append(("Arguing", f"""
<p>If {n} is odd, what can you say about:</p>
{tabella([f"{n} + 1", f"{n} {MENO} 1", f"2{n}", f"3{n}", f"2{n} + 1", f"3{n} + 1", f"{n}{sup(2)}"], "15%",
         sigle=[f"{c})" for c in "abcdefg"])}"""))

# 10
def caso(t):
    return t


righe10 = []
casi = [
    f"You know that<br>{a} = {b} + 7<br>and that<br>{b} = 5.<br>What can you deduce?",
    f"You know that<br>{a} + {b} = 117<br>What can you say about<br>{a} + {b} + 2",
    f"You know that<br>{n} {MENO} 318 = 572<br>What can you say about<br>{n} {MENO} 319",
    f"You know that {a} + {b} = {v('c')}<br>and that<br>{a} + {b} + {v('c')} = 50<br>What can you deduce?",
]
for i, t in enumerate(casi):
    righe10.append(f'<tr><td class="n" rowspan="4">{i + 1})</td><td rowspan="4" style="width:35%">{t}</td><td></td></tr>'
                   + "<tr><td></td></tr>" * 3)
schede.append(("Arguing", f"""
<p>EXPLAIN YOUR REASONING:</p>
<table class="blocchi stretti">{''.join(righe10)}</table>
{PARERE_3}"""))

# 11
schede.append(("Arguing", f"""
<p>How can you choose {a} and {b} so that 27 + {a} + {b} is:</p>
{blocchi(["Even", "Odd"])}"""))

# 12
schede.append(("Arguing", f"""
<p>You know that {n} is a natural number. For which values of {n} is the expression 5{n} + 3:</p>
{blocchi(["Even", "A multiple of 3", "A multiple of 5", "Odd"])}"""))

CSS = """
@page { size: A4; margin: 11mm 16mm 10mm 16mm; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Times New Roman', Times, serif; font-size: 11pt; color: #000; }
.scheda { page-break-after: always; }
.scheda:last-child { page-break-after: auto; }
.testata { display: flex; align-items: center; justify-content: center; gap: 4mm; height: 19mm; }
.testata img { height: 17mm; }
.motto { color: #E2231A; font-family: 'Arial Narrow', Arial, sans-serif; font-size: 10.5pt; line-height: 1.05; margin-top: 5mm; }
.marchio { font-family: Georgia, 'Times New Roman', serif; color: #2B2178; font-size: 30pt; line-height: 1; }
.marchio small { font-family: Arial, sans-serif; font-size: 17pt; letter-spacing: .5pt; margin-left: 2mm; }
h1 { font-family: Cambria, Georgia, serif; font-weight: normal; color: #17365D; font-size: 17pt; text-align: center;
     margin: 2mm 0 0; padding-bottom: 1.5mm; border-bottom: 1.2pt solid #4F81BD; }
.attivita { font-family: Cambria, Georgia, serif; font-style: italic; letter-spacing: 1pt; text-align: center; margin: 5mm 0 5mm; }
p { margin: 0 0 4mm; }
.rosso { color: #E2231A; }
table { border-collapse: collapse; width: 100%; margin-bottom: 4mm; }
td { border: .8pt solid #000; padding: 1.5mm 2mm; vertical-align: middle; }
td.n { width: 7mm; white-space: nowrap; }
.voci td { height: 11mm; }
table.voci + .parere-tit, .parere-tit { margin: 5mm 0 0; }
.parere td { vertical-align: top; height: 17mm; padding: 1mm 1.5mm; }
.parere td.q { width: 38%; }
.blocchi td { height: 9.5mm; }
.blocchi.stretti td { height: 7.5mm; }
.fr { display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; font-size: .9em; margin-right: .5mm; }
.fr span:first-child { border-bottom: .7pt solid #000; padding: 0 .5mm; }
sup { font-size: .65em; }
ol.frasi { font-style: italic; margin: 0 0 4mm 10mm; padding-left: 4mm; }
.situazione { font-style: italic; font-family: Calibri, Arial, sans-serif; font-size: 10pt; line-height: 1.35; }
.rientro { padding-left: 12mm; }
.righe { margin-top: 6mm; }
.righe div { height: 9mm; border-bottom: .8pt solid #555; }
"""

TESTATA = f"""<div class="testata"><img src="icona.png" alt="">
<div class="motto">paths through arithmetic<br>to foster pre-algebraic thinking</div>
<div class="marchio">ArAl<small>Project</small></div></div>"""


def main():
    corpo = []
    for i, (att, html) in enumerate(schede, 1):
        corpo.append(f'<section class="scheda">{TESTATA}<h1>Worksheet no. {i}</h1>'
                     f'<p class="attivita">Activity: {att}</p>{html}</section>')
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>ArAl Project – Worksheets</title>'
           f'<style>{CSS}</style></head><body>{"".join(corpo)}</body></html>')
    out = QUI / "schede.html"
    out.write_text(doc, encoding="utf-8")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", out.as_uri()], check=True, capture_output=True)
    print(PDF, PDF.stat().st_size)


if __name__ == "__main__":
    main()
