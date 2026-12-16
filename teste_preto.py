#!/usr/bin/env python3
"""Página de manutenção com predominância de tinta PRETA (A4).

Cerca de 70% da área impressa é preto puro (K), para movimentar os bicos pretos.
Faixas finas de ciano, magenta e amarelo mantêm as outras cores em uso sem desperdício.
Gera teste_preto.ps e, com confirmação via kdialog, envia para a L4150.
"""
import subprocess
import sys
from pathlib import Path

PRINTER = "L4150-Series"
OUT = Path(__file__).resolve().parent / "teste_preto.ps"
W, H, M = 595, 842, 36  # A4 em pontos, margem de 0,5"


def ps():
    o = ["%!PS-Adobe-3.0", f"%%BoundingBox: 0 0 {W} {H}", "%%Pages: 1", "%%Page: 1 1",
         "/k {0 0 0 1 setcmykcolor} def",  # preto puro: só cartucho K
         "/r {rectfill} def"]
    x0, x1 = M, W - M
    w = x1 - x0
    y = H - M

    # Título
    o += ["k /Helvetica-Bold findfont 18 scalefont setfont",
          f"{x0} {y-18} moveto (EPSON L4150 - manutencao tinta preta) show"]
    y -= 30

    # 1) Bloco sólido preto grande
    o.append(f"k {x0} {y-200} {w} 200 r"); y -= 212

    # 2) Linhas finas pretas (exercitam bicos individuais)
    o.append("k 0.3 setlinewidth")
    for i in range(60):
        yy = y - i * 1.5
        o.append(f"{x0} {yy} moveto {x1} {yy} lineto stroke")
    y -= 100

    # 3) Gradiente de preto (0..100% K)
    steps = 40
    for i in range(steps):
        o.append(f"0 0 0 {(i+1)/steps:.3f} setcmykcolor {x0 + i*w/steps:.2f} {y-50} {w/steps+0.5:.2f} 50 r")
    y -= 62

    # 4) Texto preto denso
    o += ["k /Courier-Bold findfont 9 scalefont setfont"]
    line = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 " * 3
    for i in range(14):
        o.append(f"{x0} {y - 10 - i*10} moveto ({line[i % 10: i % 10 + 88]}) show")
    y -= 152

    # 5) Faixas de cor finas (ciano, magenta, amarelo) e mais um bloco preto
    cols = ["1 0 0 0", "0 1 0 0", "0 0 1 0"]
    bw = w / 3
    for i, c in enumerate(cols):
        o.append(f"{c} setcmykcolor {x0 + i*bw:.2f} {y-25} {bw:.2f} 25 r")
    y -= 35
    o.append(f"k {x0} {M} {w} {y - M} r")

    o += ["showpage", "%%EOF"]
    return "\n".join(o) + "\n"


def kd(*a):
    return subprocess.run(["kdialog", "--title", "Teste tinta preta", *a]).returncode == 0


def main():
    OUT.write_text(ps())
    print(f"Gerado: {OUT}")
    if "--no-print" in sys.argv:
        return
    if not kd("--yesno", "Imprimir a página de manutenção (predominância de preto) na L4150?\n"
              "Coloque uma folha A4 na bandeja."):
        return
    subprocess.run(["lp", "-d", PRINTER, "-o", "print-color-mode=color",
                    "-o", "media=A4", str(OUT)], check=True)
    kd("--passivepopup", "Página enviada para impressão.", "5")


if __name__ == "__main__":
    main()
