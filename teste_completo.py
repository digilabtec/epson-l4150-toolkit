#!/usr/bin/env python3
"""Página de teste completa A4 para a Epson L4150 (vetorial, PostScript).

Preenche a folha com: texto em vários tamanhos e fontes, números, gráficos
(barras, pizza, linhas), vetores (estrela de Siemens, círculos, rosácea, estrela),
roda de cores, degradês C/M/Y/K/R/G/B, grade de cores CMYK e linhas finas.
Gera teste_completo.ps e, com confirmação via kdialog, envia para a impressora.
"""
import math
import subprocess
import sys
from pathlib import Path

PRINTER = "L4150-Series"
PRETO = "--preto" in sys.argv  # variante com blocos pretos extras
OUT = Path(__file__).resolve().parent / ("teste_completo_preto.ps" if PRETO else "teste_completo.ps")
W, H, M = 595, 842, 14  # A4 em pontos; margem ~5 mm
X0, X1 = M, W - M
CW = X1 - X0

o = []


def P(*s):
    o.extend(s)


def esc(t):
    return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def text(x, y, s, font="Helvetica", size=8, color="0 0 0 1"):
    P(f"{color} setcmykcolor /{font} findfont {size} scalefont setfont {x:.2f} {y:.2f} moveto ({esc(s)}) show")


def label(x, y, s):
    text(x, y, s, "Helvetica-Bold", 7)


# ---------- seções (cada uma recebe o topo y e devolve o novo y) ----------

def header(y):
    h = 26
    P(f"0 0 0 1 setcmykcolor {X0} {y-h} {CW} {h} rectfill")
    text(X0 + 8, y - 18, "EPSON L4150 - PAGINA DE TESTE COMPLETA", "Helvetica-Bold", 15, "0 0 0 0")
    text(X1 - 150, y - 17, "A4 vetorial  CMYK + RGB  " + ("v2 preto" if PRETO else "v1"), "Helvetica", 8, "0 0 0 0")
    return y - h - 8


def text_block(y):
    sample = "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 !?@#$%&*+=/"
    label(X0, y - 7, "TEXTO E NUMEROS")
    y -= 12
    for sz in (4, 5, 6, 7, 8, 9, 10, 12):
        text(X0, y - sz, f"{sz:>2}pt {sample}", "Helvetica", sz)
        y -= sz + 2.2
    for font, sz in (("Times-Roman", 11), ("Times-Bold", 11), ("Courier", 9), ("Courier-Bold", 9),
                     ("Helvetica-Oblique", 10)):
        text(X0, y - sz, f"{font}: The quick brown fox jumps over the lazy dog 1234567890", font, sz)
        y -= sz + 2.5
    text(X0, y - 22, "Aa Bb Cc 0123 4567 89", "Helvetica-Bold", 22)
    text(X0 + 290, y - 22, "Kk Mm Yy Cc", "Times-Bold", 22, "1 0 0 0")
    text(X0 + 430, y - 22, "RGB", "Helvetica-Bold", 22, "0 1 1 0")
    return y - 30


def charts(y):
    h = 100 if PRETO else 120
    label(X0, y - 7, "GRAFICOS")
    top = y - 12
    w = CW / 3 - 8
    cols = ["1 0 0 0", "0 1 0 0", "0 0 1 0", "0 0 0 1", "0 1 1 0", "1 0 1 0", "1 1 0 0"]
    # Barras
    bx, by, bw, bh = X0 + 16, top - h + 12, w - 20, h - 22
    P("0 0 0 1 setcmykcolor 0.6 setlinewidth",
      f"{bx} {by} moveto {bx} {by+bh} lineto stroke {bx} {by} moveto {bx+bw} {by} lineto stroke",
      "0 0 0 0.3 setcmykcolor 0.2 setlinewidth")
    for i in range(1, 5):
        yy = by + bh * i / 5
        P(f"{bx} {yy:.2f} moveto {bx+bw} {yy:.2f} lineto stroke")
        text(bx - 14, yy - 2, str(i * 20), size=5)
    vals = [62, 85, 40, 95, 70, 30, 55]
    gw = bw / len(vals)
    for i, v in enumerate(vals):
        P(f"{cols[i]} setcmykcolor {bx + i*gw + 2:.2f} {by} {gw-4:.2f} {bh*v/100:.2f} rectfill")
        text(bx + i * gw + 3, by - 7, f"Q{i+1}", size=5)
    # Pizza
    cx, cy, r = X0 + w + 8 + w / 2, top - h / 2 - 2, h / 2 - 8
    a = 90.0
    for i, v in enumerate([30, 22, 18, 15, 10, 5]):
        b = a - 360 * v / 100
        P(f"{cols[i]} setcmykcolor newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {b:.2f} {a:.2f} arc closepath fill",
          f"0 0 0 0 setcmykcolor 1 setlinewidth newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {b:.2f} {a:.2f} arc closepath stroke")
        m = math.radians((a + b) / 2)
        text(cx + math.cos(m) * r * 0.62 - 6, cy + math.sin(m) * r * 0.62 - 3, f"{v}%",
             "Helvetica-Bold", 7, "0 0 0 0")
        a = b
    # Linhas
    lx, ly, lw, lh = X0 + 2 * (w + 8) + 10, top - h + 12, w - 10, h - 22
    P("0 0 0 0.25 setcmykcolor 0.2 setlinewidth")
    for i in range(11):
        P(f"{lx + lw*i/10:.2f} {ly} moveto {lx + lw*i/10:.2f} {ly+lh} lineto stroke",
          f"{lx} {ly + lh*i/10:.2f} moveto {lx+lw} {ly + lh*i/10:.2f} lineto stroke")
    for k, (c, f) in enumerate([("1 0 0 0", math.sin), ("0 1 0 0", math.cos),
                                ("0 0 0 1", lambda t: math.sin(2 * t) * 0.6)]):
        pts = [(lx + lw * i / 80, ly + lh / 2 + f(i / 80 * 2 * math.pi) * lh * 0.42) for i in range(81)]
        P(f"{c} setcmykcolor 1.1 setlinewidth newpath {pts[0][0]:.2f} {pts[0][1]:.2f} moveto",
          " ".join(f"{px:.2f} {py:.2f} lineto" for px, py in pts[1:]) + " stroke")
    return top - h - 6


def vectors(y):
    h = 110 if PRETO else 130
    label(X0, y - 7, "VETORES")
    cy = y - 12 - h / 2
    w = CW / 4
    r = h / 2 - 4
    # Estrela de Siemens
    cx = X0 + w / 2
    P("0 0 0 1 setcmykcolor")
    n = 36
    for i in range(n):
        a0, a1 = 360 * 2 * i / (2 * n), 360 * (2 * i + 1) / (2 * n)
        P(f"newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {a0:.2f} {a1:.2f} arc closepath fill")
    # Círculos concêntricos alternando cores
    cx = X0 + w * 1.5
    cc = ["0 0 0 1", "1 0 0 0", "0 1 0 0", "0 0 1 0"]
    for i, rr in enumerate(range(int(r), 0, -3)):
        P(f"{cc[i % 4]} setcmykcolor {0.3 + (i % 3)*0.4:.1f} setlinewidth newpath {cx:.2f} {cy:.2f} {rr} 0 360 arc stroke")
    # Rosácea (hipotrocoide)
    cx = X0 + w * 2.5
    R, rr_, d = 5.0, 3.0, 5.0
    pts = []
    for i in range(0, 1081):
        t = i / 1080 * 6 * math.pi
        x = (R - rr_) * math.cos(t) + d * math.cos((R - rr_) / rr_ * t)
        yv = (R - rr_) * math.sin(t) - d * math.sin((R - rr_) / rr_ * t)
        pts.append((cx + x * r / 7, cy + yv * r / 7))
    P("0 1 0 0 setcmykcolor 0.5 setlinewidth newpath " + f"{pts[0][0]:.2f} {pts[0][1]:.2f} moveto " +
      " ".join(f"{a:.2f} {b:.2f} lineto" for a, b in pts[1:]) + " closepath stroke")
    # Roda de cores (HSB) com centro em estrela
    cx = X0 + w * 3.5
    for i in range(72):
        P(f"{i/72:.4f} 1 1 sethsbcolor newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {i*5} {i*5+5.5} arc closepath fill")
    sp = []
    for i in range(14):
        rad = r * (0.45 if i % 2 == 0 else 0.2)
        a = math.radians(90 + i * 360 / 14)
        sp.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    P("0 0 0 1 setcmykcolor newpath " + f"{sp[0][0]:.2f} {sp[0][1]:.2f} moveto " +
      " ".join(f"{a:.2f} {b:.2f} lineto" for a, b in sp[1:]) + " closepath fill")
    return y - 12 - h - 6


def gradients(y):
    label(X0, y - 7, "DEGRADES")
    y -= 11
    rows = [("C", lambda v: f"{v} 0 0 0 setcmykcolor"), ("M", lambda v: f"0 {v} 0 0 setcmykcolor"),
            ("Y", lambda v: f"0 0 {v} 0 setcmykcolor"), ("K", lambda v: f"0 0 0 {v} setcmykcolor"),
            ("R", lambda v: f"{v} 0 0 setrgbcolor"), ("G", lambda v: f"0 {v} 0 setrgbcolor"),
            ("B", lambda v: f"0 0 {v} setrgbcolor")]
    rh, steps = 11, 64
    gx, gw = X0 + 12, CW - 12
    for name, col in rows:
        text(X0, y - rh + 3, name, "Helvetica-Bold", 8)
        for i in range(steps):
            v = (i + 1) / steps if name in "CMYK" else 1 - i / (steps - 1) * 0.9
            P(f"{col(f'{v:.3f}')} {gx + i*gw/steps:.2f} {y-rh} {gw/steps+0.3:.2f} {rh-1} rectfill")
        y -= rh
    return y - 6


def patches(y):
    label(X0, y - 7, "GRADE CMYK")
    y -= 11
    combos = []
    for c in (0, 0.5, 1):
        for m in (0, 0.5, 1):
            for yy in (0, 0.5, 1):
                if (c, m, yy) != (0, 0, 0):
                    combos.append((c, m, yy, 0))
    combos += [(0, 0, 0, k / 10) for k in range(1, 11)]
    per = 18
    pw = CW / per
    ph = 16
    for i, (c, m, yv, k) in enumerate(combos):
        r_, col = divmod(i, per)
        P(f"{c} {m} {yv} {k} setcmykcolor {X0 + col*pw:.2f} {y - (r_+1)*ph:.2f} {pw-1:.2f} {ph-1} rectfill")
    rows = math.ceil(len(combos) / per)
    return y - rows * ph - 6


def lines(y):
    label(X0, y - 7, "LINHAS FINAS E PADROES")
    y -= 12
    half = CW / 2 - 6
    for i, lw in enumerate([0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3]):
        yy = y - 4 - i * 5
        P(f"0 0 0 1 setcmykcolor {lw} setlinewidth {X0} {yy:.2f} moveto {X0 + half - 30:.2f} {yy:.2f} lineto stroke")
        text(X0 + half - 26, yy - 2, f"{lw}pt", size=5)
    # Xadrez fino e diagonais
    sx = X0 + half + 12
    cell = 2.5
    for r_ in range(18):
        for c in range(40):
            if (r_ + c) % 2 == 0:
                P(f"0 0 0 1 setcmykcolor {sx + c*cell:.2f} {y - (r_+1)*cell:.2f} {cell} {cell} rectfill")
    dx = sx + 40 * cell + 8
    P(f"gsave newpath {dx:.2f} {y-45:.2f} {X1-dx:.2f} 45 rectclip 0 1 0 0 setcmykcolor 0.4 setlinewidth")
    for i in range(-50, int(X1 - dx) + 50, 3):
        P(f"{dx + i:.2f} {y-45:.2f} moveto {dx + i + 45:.2f} {y:.2f} lineto stroke")
    P("grestore")
    return y - 50


def footer(y):
    # Tabela numérica até o fim da folha
    label(X0, y - 7, "TABELA NUMERICA")
    y -= 10
    rows = int((y - M - 10) // 8)
    tx, tw, ncol = X0, CW, 14
    if PRETO:
        bw = CW * 0.45
        P(f"0 0 0 1 setcmykcolor {X0} {y - rows*8} {bw:.2f} {rows*8} rectfill")
        text(X0 + 8, y - rows * 4, "BLOCO PRETO 100% K", "Helvetica-Bold", 12, "0 0 0 0")
        tx, tw, ncol = X0 + bw + 6, CW - bw - 6, 7
    P("0 0 0 0.15 setcmykcolor")
    for r_ in range(rows):
        if r_ % 2 == 0:
            P(f"{tx:.2f} {y - (r_+1)*8 + 1:.2f} {tw:.2f} 8 rectfill")
    for r_ in range(rows):
        vals = "  ".join(f"{(r_*13 + c*7) % 1000:03d}.{(r_ + c) % 10}" for c in range(ncol))
        text(tx + 2, y - (r_ + 1) * 8 + 3, f"{r_+1:02d} | {vals}", "Courier", 6.5)
    yb = M + 2
    text(X0, yb, "Verifique: falhas de linhas (bicos), cores trocadas, faixas no degrade, "
         "texto 4pt legivel, centro da estrela nitido.", "Helvetica-Oblique", 6)
    for x, yy in ((X0, H - M), (X1, H - M), (X0, M), (X1, M)):  # marcas de canto
        P(f"0 0 0 1 setcmykcolor 0.3 setlinewidth {x-6} {yy} moveto {x+6} {yy} lineto stroke "
          f"{x} {yy-6} moveto {x} {yy+6} lineto stroke")


def build():
    P("%!PS-Adobe-3.0", f"%%BoundingBox: 0 0 {W} {H}", "%%Pages: 1", "%%Page: 1 1")
    y = H - M
    for f in (header, text_block, charts, vectors, gradients, patches, lines):
        y = f(y)
        if PRETO and f is not lines:  # faixa preta sólida entre seções
            P(f"0 0 0 1 setcmykcolor {X0} {y - 6} {CW} 6 rectfill")
            y -= 10
    footer(y)
    P("showpage", "%%EOF")
    return "\n".join(o) + "\n"


def kd(*a):
    return subprocess.run(["kdialog", "--title", "Teste completo L4150", *a]).returncode == 0


def main():
    OUT.write_text(build())
    print(f"Gerado: {OUT}")
    if "--no-print" in sys.argv:
        return
    if not kd("--yesno", ("[v2 com blocos pretos] " if PRETO else "") + "Imprimir a página de teste completa na L4150?\nColoque uma folha A4 na bandeja."):
        return
    subprocess.run(["lp", "-d", PRINTER, "-o", "print-color-mode=color", "-o", "media=A4",
                    "-o", "fit-to-page=false", str(OUT)], check=True)
    kd("--passivepopup", "Página de teste enviada.", "5")


if __name__ == "__main__":
    main()
