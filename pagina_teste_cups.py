#!/usr/bin/env python3
"""Página de teste do sistema (CUPS) com o teste completo da L4150.

O botão "Imprimir página de teste" do KDE (e do system-config-printer) imprime
/usr/share/cups/data/testprint. Esse arquivo é um banner: o filtro bannertopdf
desenha o modelo PDF indicado em "Template" e escreve por cima as informações do
CUPS (impressora, job, datas, modelo/driver, área imprimível) em Courier 14 pt,
a partir de (83,7 pt; 335 pt), 17 pt por linha, no máximo 9 linhas.

Este script gera um modelo A4 com o teste completo em margens de 0,55 pol e uma
faixa livre (y 190 a 372 pt) para essas informações.

Uso:
  ./pagina_teste_cups.py              # gera o PDF e uma prévia com as infos do CUPS
  ./pagina_teste_cups.py --instalar   # instala como página de teste do sistema (pkexec)
  ./pagina_teste_cups.py --restaurar  # volta a página de teste original do CUPS

O modelo precisa ficar em /usr/share/cups/data (o bannertopdf recusa outro caminho).
O testprint é do pacote libcupsfilters; --instalar guarda o original em
testprint.orig e põe "NoUpgrade" no pacman.conf para uma atualização não
sobrescrever (o pacman grava a versão nova como testprint.pacnew).
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PS = HERE / "pagina_teste_cups.ps"
PDF = HERE / "pagina_teste_cups.pdf"
PREVIEW = HERE / "pagina_teste_cups_previa.pdf"
TEMPLATE_NAME = "l4150-testpage.pdf"
DATADIR = Path("/usr/share/cups/data")
PPD = Path("/usr/share/ppd/epson-inkjet-printer-escpr/Epson-L4150_Series-epson-escpr-en.ppd")
BANNER = ("#PDF-BANNER\n"
          f"Template {TEMPLATE_NAME}\n"
          "Show printer-name printer-info printer-location printer-make-and-model "
          "printer-driver-name printer-driver-version paper-size imageable-area job-id "
          "options time-at-creation time-at-processing\n")

W, H = 595, 842
M = 0.55 * 72  # margem 0,55 pol = 39,6 pt
X0, X1 = M, W - M
CW = X1 - X0
INFO_TOP, INFO_BOTTOM = 372, 188  # faixa reservada para o texto do bannertopdf

o = []


def P(*s):
    o.extend(s)


def esc(t):
    return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def text(x, y, s, font="Helvetica", size=8, color="0 0 0 1"):
    P(f"{color} setcmykcolor /{font} findfont {size} scalefont setfont {x:.2f} {y:.2f} moveto ({esc(s)}) show")


def label(x, y, s):
    text(x, y, s, "Helvetica-Bold", 7)


CORES = ["1 0 0 0", "0 1 0 0", "0 0 1 0", "0 0 0 1", "0 1 1 0", "1 0 1 0", "1 1 0 0"]


def header(y):
    h = 24
    P(f"0 0 0 1 setcmykcolor {X0} {y-h} {CW} {h} rectfill")
    text(X0 + 8, y - 17, "EPSON L4150 - PAGINA DE TESTE DO SISTEMA", "Helvetica-Bold", 14, "0 0 0 0")
    text(X1 - 150, y - 16, "A4 vetorial  CMYK + RGB  margem 0,55 pol", "Helvetica", 7, "0 0 0 0")
    return y - h - 7


def text_block(y):
    full = "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 !?@#$%&*+=/"
    short = "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789"
    label(X0, y - 7, "TEXTO E NUMEROS")
    y -= 11
    for sz in (4, 5, 6, 7, 8, 9, 10, 12):
        text(X0, y - sz, f"{sz:>2}pt {full if sz <= 9 else short}", "Helvetica", sz)
        y -= sz + 2.2
    for font, sz in (("Times-Roman", 10), ("Times-Bold", 10), ("Courier", 8.5), ("Courier-Bold", 8.5),
                     ("Helvetica-Oblique", 9)):
        text(X0, y - sz, f"{font}: The quick brown fox jumps over the lazy dog 1234567890", font, sz)
        y -= sz + 2.3
    text(X0, y - 18, "Aa Bb Cc 0123 4567 89", "Helvetica-Bold", 18)
    text(X0 + 250, y - 18, "Kk Mm Yy Cc", "Times-Bold", 18, "1 0 0 0")
    text(X0 + 370, y - 18, "RGB", "Helvetica-Bold", 18, "0 1 1 0")
    return y - 25


def graphics(y):
    """Uma linha com barras, pizza, senoides, estrela de Siemens, círculos e roda de cores."""
    h = 82
    label(X0, y - 7, "GRAFICOS E VETORES")
    top = y - 11
    cy = top - h / 2
    gap = (CW - (92 + 92 + 4 * h)) / 5
    x = X0
    # Barras
    bx, by, bw, bh = x + 10, top - h + 8, 82, h - 12
    P("0 0 0 1 setcmykcolor 0.5 setlinewidth",
      f"{bx} {by} moveto {bx} {by+bh} lineto stroke {bx} {by} moveto {bx+bw} {by} lineto stroke",
      "0 0 0 0.3 setcmykcolor 0.2 setlinewidth")
    for i in range(1, 5):
        yy = by + bh * i / 5
        P(f"{bx} {yy:.2f} moveto {bx+bw} {yy:.2f} lineto stroke")
        text(bx - 9, yy - 1.5, str(i * 20), size=4)
    vals = [62, 85, 40, 95, 70, 30, 55]
    gw = bw / len(vals)
    for i, v in enumerate(vals):
        P(f"{CORES[i]} setcmykcolor {bx + i*gw + 1.5:.2f} {by} {gw-3:.2f} {bh*v/100:.2f} rectfill")
        text(bx + i * gw + 2, by - 6, f"Q{i+1}", size=4)
    x += 92 + gap
    # Pizza
    cx, r = x + h / 2, h / 2 - 2
    a = 90.0
    for i, v in enumerate([30, 22, 18, 15, 10, 5]):
        b = a - 360 * v / 100
        P(f"{CORES[i]} setcmykcolor newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {b:.2f} {a:.2f} arc closepath fill",
          f"0 0 0 0 setcmykcolor 0.8 setlinewidth newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {b:.2f} {a:.2f} arc closepath stroke")
        m = math.radians((a + b) / 2)
        text(cx + math.cos(m) * r * 0.62 - 5, cy + math.sin(m) * r * 0.62 - 2, f"{v}%", "Helvetica-Bold", 6, "0 0 0 0")
        a = b
    x += h + gap
    # Senoides
    lx, ly, lw, lh = x, top - h + 4, 92, h - 8
    P("0 0 0 0.25 setcmykcolor 0.2 setlinewidth")
    for i in range(11):
        P(f"{lx + lw*i/10:.2f} {ly} moveto {lx + lw*i/10:.2f} {ly+lh} lineto stroke",
          f"{lx} {ly + lh*i/10:.2f} moveto {lx+lw} {ly + lh*i/10:.2f} lineto stroke")
    for c, f in (("1 0 0 0", math.sin), ("0 1 0 0", math.cos), ("0 0 0 1", lambda t: math.sin(2 * t) * 0.6)):
        pts = [(lx + lw * i / 80, ly + lh / 2 + f(i / 80 * 2 * math.pi) * lh * 0.42) for i in range(81)]
        P(f"{c} setcmykcolor 1 setlinewidth newpath {pts[0][0]:.2f} {pts[0][1]:.2f} moveto",
          " ".join(f"{px:.2f} {py:.2f} lineto" for px, py in pts[1:]) + " stroke")
    x += 92 + gap
    # Estrela de Siemens
    cx = x + h / 2
    P("0 0 0 1 setcmykcolor")
    for i in range(36):
        P(f"newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {i*10:.2f} {i*10+5:.2f} arc closepath fill")
    x += h + gap
    # Círculos concêntricos
    cx = x + h / 2
    cc = ["0 0 0 1", "1 0 0 0", "0 1 0 0", "0 0 1 0"]
    for i, rr in enumerate(range(int(r), 0, -3)):
        P(f"{cc[i % 4]} setcmykcolor {0.3 + (i % 3)*0.4:.1f} setlinewidth newpath {cx:.2f} {cy:.2f} {rr} 0 360 arc stroke")
    x += h + gap
    # Roda de cores HSB com estrela preta
    cx = x + h / 2
    for i in range(72):
        P(f"{i/72:.4f} 1 1 sethsbcolor newpath {cx:.2f} {cy:.2f} moveto {cx:.2f} {cy:.2f} {r:.2f} {i*5} {i*5+5.5} arc closepath fill")
    sp = []
    for i in range(14):
        rad = r * (0.45 if i % 2 == 0 else 0.2)
        a = math.radians(90 + i * 360 / 14)
        sp.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    P("0 0 0 1 setcmykcolor newpath " + f"{sp[0][0]:.2f} {sp[0][1]:.2f} moveto " +
      " ".join(f"{a:.2f} {b:.2f} lineto" for a, b in sp[1:]) + " closepath fill")
    return top - h - 6


def gradients(y):
    label(X0, y - 7, "DEGRADES")
    y -= 10
    rows = [("C", lambda v: f"{v} 0 0 0 setcmykcolor"), ("M", lambda v: f"0 {v} 0 0 setcmykcolor"),
            ("Y", lambda v: f"0 0 {v} 0 setcmykcolor"), ("K", lambda v: f"0 0 0 {v} setcmykcolor"),
            ("R", lambda v: f"{v} 0 0 setrgbcolor"), ("G", lambda v: f"0 {v} 0 setrgbcolor"),
            ("B", lambda v: f"0 0 {v} setrgbcolor")]
    rh, steps = 9, 64
    gx, gw = X0 + 11, CW - 11
    for name, col in rows:
        text(X0, y - rh + 2, name, "Helvetica-Bold", 7)
        for i in range(steps):
            v = (i + 1) / steps if name in "CMYK" else 1 - i / (steps - 1) * 0.9
            P(f"{col(f'{v:.3f}')} {gx + i*gw/steps:.2f} {y-rh} {gw/steps+0.3:.2f} {rh-1} rectfill")
        y -= rh
    return y - 5


def patches(y):
    label(X0, y - 7, "GRADE CMYK")
    y -= 10
    combos = [(c, m, yy, 0) for c in (0, 0.5, 1) for m in (0, 0.5, 1) for yy in (0, 0.5, 1) if (c, m, yy) != (0, 0, 0)]
    combos += [(0, 0, 0, k / 10) for k in range(1, 11)]
    pw, ph = CW / len(combos), 14
    for i, (c, m, yv, k) in enumerate(combos):
        P(f"{c} {m} {yv} {k} setcmykcolor {X0 + i*pw:.2f} {y - ph:.2f} {pw-1:.2f} {ph-1} rectfill")
    return y - ph - 6


def info_zone():
    P(f"0 0 0 0.35 setcmykcolor 0.4 setlinewidth {X0} {INFO_TOP} moveto {X1} {INFO_TOP} lineto stroke",
      f"{X0} {INFO_BOTTOM} moveto {X1} {INFO_BOTTOM} lineto stroke")
    label(X0, INFO_TOP - 10, "INFORMACOES DO CUPS (preenchidas na impressao pelo filtro bannertopdf)")


def lines(y):
    label(X0, y - 7, "LINHAS FINAS E PADROES")
    y -= 11
    half = CW / 2 - 6
    for i, lw in enumerate([0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3]):
        yy = y - 4 - i * 4.5
        P(f"0 0 0 1 setcmykcolor {lw} setlinewidth {X0} {yy:.2f} moveto {X0 + half - 30:.2f} {yy:.2f} lineto stroke")
        text(X0 + half - 26, yy - 1.5, f"{lw}pt", size=4.5)
    sx, cell = X0 + half + 12, 2.5
    for r_ in range(16):
        for c in range(40):
            if (r_ + c) % 2 == 0:
                P(f"0 0 0 1 setcmykcolor {sx + c*cell:.2f} {y - (r_+1)*cell:.2f} {cell} {cell} rectfill")
    dx = sx + 40 * cell + 8
    P(f"gsave newpath {dx:.2f} {y-40:.2f} {X1-dx:.2f} 40 rectclip 0 1 0 0 setcmykcolor 0.4 setlinewidth")
    for i in range(-50, int(X1 - dx) + 50, 3):
        P(f"{dx + i:.2f} {y-40:.2f} moveto {dx + i + 40:.2f} {y:.2f} lineto stroke")
    P("grestore")
    return y - 46


def footer(y):
    label(X0, y - 7, "BLOCO PRETO E TABELA NUMERICA")
    y -= 10
    bottom = M + 10
    rows = int((y - bottom) // 7.5)
    hgt = rows * 7.5
    bw = CW * 0.42
    P(f"0 0 0 1 setcmykcolor {X0} {y - hgt:.2f} {bw:.2f} {hgt:.2f} rectfill")
    text(X0 + 8, y - hgt / 2 - 4, "BLOCO PRETO 100% K", "Helvetica-Bold", 11, "0 0 0 0")
    tx, tw = X0 + bw + 6, CW - bw - 6
    P("0 0 0 0.15 setcmykcolor")
    for r_ in range(0, rows, 2):
        P(f"{tx:.2f} {y - (r_+1)*7.5 + 1:.2f} {tw:.2f} 7.5 rectfill")
    for r_ in range(rows):
        vals = "  ".join(f"{(r_*13 + c*7) % 1000:03d}.{(r_ + c) % 10}" for c in range(6))
        text(tx + 2, y - (r_ + 1) * 7.5 + 2.5, f"{r_+1:02d} | {vals}", "Courier", 6)
    text(X0, M + 1, "Verifique: falhas de linhas (bicos), cores trocadas, faixas no degrade, "
         "texto 4pt legivel, centro da estrela nitido.", "Helvetica-Oblique", 5.5)
    for x, yy in ((X0, H - M), (X1, H - M), (X0, M), (X1, M)):  # marcas de canto nas margens
        P(f"0 0 0 1 setcmykcolor 0.3 setlinewidth {x-6} {yy} moveto {x+6} {yy} lineto stroke "
          f"{x} {yy-6} moveto {x} {yy+6} lineto stroke")


def build():
    P("%!PS-Adobe-3.0", f"%%BoundingBox: 0 0 {W} {H}", "%%Pages: 1", "%%Page: 1 1",
      f"<< /PageSize [{W} {H}] >> setpagedevice")
    y = H - M - 3
    for f in (header, text_block, graphics, gradients, patches):
        y = f(y)
    if y < INFO_TOP + 4:
        sys.exit(f"Layout invade a faixa do CUPS: parte de cima termina em y={y:.1f}")
    info_zone()
    footer(lines(INFO_BOTTOM - 4))
    P("showpage", "%%EOF")
    return "\n".join(o) + "\n"


def generate():
    PS.write_text(build())
    subprocess.run(["ps2pdf", "-dPDFSETTINGS=/prepress", "-dAutoRotatePages=/None", str(PS), str(PDF)], check=True)
    # Prévia: roda o próprio bannertopdf com o modelo, como o CUPS fará
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "data").mkdir()
        shutil.copy(PDF, Path(tmp) / "data" / TEMPLATE_NAME)
        banner = Path(tmp) / "testprint"
        banner.write_text(BANNER)
        ppd = Path(tmp) / "l4150.ppd"
        ppd.write_bytes(subprocess.run(["zcat", "-f", str(PPD)], capture_output=True, check=True).stdout)
        env = dict(os.environ, PPD=str(ppd), CUPS_DATADIR=tmp, PRINTER="L4150-Series",
                   PRINTER_INFO="EPSON L4150 Series", PRINTER_LOCATION="previa")
        with PREVIEW.open("wb") as out:
            r = subprocess.run(["/usr/lib/cups/filter/bannertopdf", "0", os.environ.get("USER", "user"),
                                "previa", "1", "", str(banner)], stdout=out, stderr=subprocess.PIPE, env=env)
        if r.returncode != 0:
            sys.exit("bannertopdf falhou:\n" + r.stderr.decode(errors="replace")[-800:])
    print(f"Gerado: {PDF}\nPrévia com as informações do CUPS: {PREVIEW}")


INSTALL_SH = r'''set -e
D=/usr/share/cups/data
[ -f "$D/testprint.orig" ] || cp -p "$D/testprint" "$D/testprint.orig"
install -m 644 "$1" "$D/{tpl}"
install -m 644 "$2" "$D/testprint"
grep -q '^NoUpgrade *= *usr/share/cups/data/testprint' /etc/pacman.conf || {{
  cp -p /etc/pacman.conf /etc/pacman.conf.bak-testprint
  sed -i '/^\[options\]/a NoUpgrade = usr/share/cups/data/testprint' /etc/pacman.conf
}}
'''.format(tpl=TEMPLATE_NAME)

RESTORE_SH = r'''set -e
D=/usr/share/cups/data
[ -f "$D/testprint.orig" ] && mv "$D/testprint.orig" "$D/testprint"
rm -f "$D/{tpl}"
sed -i '\|^NoUpgrade = usr/share/cups/data/testprint$|d' /etc/pacman.conf
'''.format(tpl=TEMPLATE_NAME)


def install():
    generate()
    with tempfile.NamedTemporaryFile("w", suffix=".banner", delete=False) as f:
        f.write(BANNER)
    subprocess.run(["pkexec", "sh", "-c", INSTALL_SH, "sh", str(PDF), f.name], check=True)
    os.unlink(f.name)
    print("Instalado. O botão 'Imprimir página de teste' agora usa este teste.")


def restore():
    subprocess.run(["pkexec", "sh", "-c", RESTORE_SH], check=True)
    print("Página de teste original do CUPS restaurada.")


if __name__ == "__main__":
    if "--instalar" in sys.argv:
        install()
    elif "--restaurar" in sys.argv:
        restore()
    else:
        generate()
