#!/usr/bin/env python3
"""Escaneia uma página de teste na L4150 e mede faixas e densidade de cor.

Uso:
  ./scan_analise.py NOME            # pede via kdialog, escaneia a 300 dpi e analisa
  ./scan_analise.py --so-analise ARQUIVO.png   # só analisa um scan existente

Saída: scans/NOME_300dpi.png (já girado 180°) e scans/NOME_analise.txt.

Faixas: procura linhas claras dentro de áreas escuras (gap de bicos ou de avanço
do papel) e calcula o espaçamento entre elas. Na sessão de 2026-12-15 o período
foi ~96 px (~8,1 mm a 300 dpi).
Densidade: reflexão relativa ao papel (1,0 = papel). Bom preto fica perto de 0,10.

Feche o Epson Printer Utility antes (o script pergunta e fecha). O serviço ecbd
pode ficar ativo: sozinho ele não bloqueia o scanner.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

DIR = Path(__file__).resolve().parent / "scans"
SANE_CFG = Path(__file__).resolve().parent / ".sane"  # dll.conf só com epsonscan2
DPI = 300


def kd(*a):
    return subprocess.run(["kdialog", "--title", "Scanner L4150", *a]).returncode == 0


def close_utility():
    """O Epson Printer Utility aberto faz o ecbd consultar a impressora sem parar e bloqueia o USB."""
    if subprocess.run(["pgrep", "-x", "epson-printer-u"], capture_output=True).returncode == 0:
        if not kd("--warningyesno", "O Epson Printer Utility está aberto e disputa o USB.\nFechar ele agora?"):
            sys.exit("Cancelado.")
        subprocess.run(["pkill", "-x", "epson-printer-u"])
        time.sleep(3)


def fail(msg):
    print(msg, file=sys.stderr)
    kd("--error", msg)
    sys.exit(1)


def find_scanner(wait=30):
    """Procura só o backend epsonscan2. Com o dll.conf padrão, o backend epsonds também
    abre a impressora (como "ET-2700") e o net/v4l são sondados: acesso USB à toa."""
    env = dict(os.environ, SANE_CONFIG_DIR=f"{SANE_CFG}:")
    for _ in range(wait // 3):
        out = subprocess.run(["scanimage", "-f", "%d%n"], capture_output=True, text=True, env=env).stdout
        dev = next((l for l in out.splitlines() if l.startswith("epsonscan2")), None)
        if dev:
            return dev
        time.sleep(3)
    return None


def scan(name):
    close_utility()
    if subprocess.run(["lpstat", "-o"], capture_output=True, text=True).stdout.strip():
        fail("Ainda há trabalhos na fila de impressão. Espere terminar e rode de novo.")
    # O CUPS dá o job por concluído quando entrega os dados, mas a impressora segue imprimindo
    # (em PLAIN_HIGH, minutos). Acessar o scanner nesse meio tempo faz o firmware reiniciar o USB.
    if not kd("--yesno", "A impressora já terminou de imprimir e está parada?\n\n"
              "Coloque a página virada para baixo no vidro, encostada no canto da seta.\n\nEscanear?"):
        sys.exit("Cancelado.")
    SANE_CFG.mkdir(exist_ok=True)
    (SANE_CFG / "dll.conf").write_text("epsonscan2\n")
    DIR.mkdir(exist_ok=True)
    raw = DIR / f"{name}_raw.png"
    err = ""
    for attempt in range(1, 4):
        dev = find_scanner()
        if not dev:
            fail("Scanner não encontrado após 30 s.\nVerifique cabo e energia da impressora.")
        r = subprocess.run(["scanimage", "-d", dev, "--resolution", str(DPI), "--format=png", "-o", str(raw)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            break
        err = r.stderr.strip()
        print(f"Tentativa {attempt} falhou: {err}", file=sys.stderr)
        time.sleep(10)  # após uma queda o firmware leva ~10 s para reaparecer no USB
    else:
        fail(f"Falha no scan após 3 tentativas:\n{err}\n\n"
             "Desligue a impressora, tire da tomada 30 s e tente de novo.")
    out = DIR / f"{name}_300dpi.png"
    Image.open(raw).rotate(180).save(out)  # o vidro devolve a página de cabeça para baixo
    raw.unlink()
    return out


def bands(gray):
    """Linhas claras entre vizinhos escuros (10 px acima e abaixo)."""
    a = gray.astype(int)
    d = 10
    up, mid, dn = a[:-2 * d], a[d:-d], a[2 * d:]
    score = ((up < 120) & (dn < 120) & (mid - np.maximum(up, dn) > 25)).sum(1)
    ys = [i + d for i, s in enumerate(score) if s > 40]
    groups = []
    for y in ys:
        if groups and y - groups[-1][-1] <= 4:
            groups[-1].append(y)
        else:
            groups.append([y])
    centers = [round(sum(g) / len(g)) for g in groups]
    diffs = np.diff(centers)
    # período: diferença mais comum entre 60 e 140 px (ignora ruído de texto)
    cand = [x for x in diffs if 60 <= x <= 140]
    period = int(np.median(cand)) if cand else None
    return centers, period


def analyse(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im)
    g = np.asarray(im.convert("L"))
    paper = np.percentile(a.reshape(-1, 3), 97, axis=0)  # aproxima o branco do papel
    dark = a[g < 90]
    lines = [f"Arquivo: {path}", f"Tamanho: {im.size[0]}x{im.size[1]} px @ {DPI} dpi",
             f"Papel (RGB): {tuple(int(x) for x in paper)}"]
    if len(dark):
        k = dark.mean(0) / paper
        lines.append(f"Preto mais escuro (reflexão R,G,B vs papel): {tuple(round(float(x), 2) for x in k)}"
                     "  (bom: ~0,10)")
    centers, period = bands(g)
    lines.append(f"Linhas claras detectadas em áreas escuras: {len(centers)}")
    if period:
        lines.append(f"Período típico: {period} px = {period / DPI * 25.4:.1f} mm")
    lines.append(f"Posições (px): {centers}")
    rep = "\n".join(lines)
    txt = Path(path).with_name(Path(path).stem.replace("_300dpi", "") + "_analise.txt")
    txt.write_text(rep + "\n")
    print(rep)
    if "--sem-dialogo" not in sys.argv:
        kd("--msgbox", rep[:1500])


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--so-analise":
        analyse(sys.argv[2])
    elif len(sys.argv) == 2:
        analyse(scan(sys.argv[1]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
