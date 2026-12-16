#!/usr/bin/env python3
"""Limpeza turbo dos cabeçotes da Epson L4150, guiada por kdialog.

Ciclo: teste de bicos -> você diz se há falhas -> limpeza -> espera -> teste de bicos.
Para assim que o teste sair perfeito, ou ao atingir o limite de ciclos escolhido.
Cada limpeza gasta tinta e enche as almofadas, por isso o script só limpa se você
disser que há falhas, e registra cada limpeza em limpezas.log.
"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

PRINTER = "L4150-Series"
LOG = Path(__file__).resolve().parent / "limpezas.log"
WAIT_AFTER_CLEAN = 45  # segundos para a tinta assentar antes do novo teste
MODES = {"1": ("Normal (até 1 ciclo)", 1), "2": ("Turbo (até 3 ciclos)", 3),
         "3": ("Profundo (até 5 ciclos)", 5)}


def kd(*args):
    return subprocess.run(["kdialog", "--title", "Limpeza turbo L4150", *args],
                          capture_output=True, text=True)


def escputil(flag):
    r = subprocess.run(["escputil", "-P", PRINTER, "-u", flag], capture_output=True, text=True)
    if r.returncode != 0:
        kd("--error", f"escputil falhou:\n{r.stderr or r.stdout}")
        sys.exit(1)


def wait_queue():
    """Espera a fila de impressão esvaziar."""
    time.sleep(3)
    while subprocess.run(["lpstat", "-o", PRINTER], capture_output=True, text=True).stdout.strip():
        time.sleep(2)
    time.sleep(3)


def log(msg):
    with LOG.open("a") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")


def today_count():
    if not LOG.exists():
        return 0
    d = f"{datetime.now():%Y-%m-%d}"
    return sum(1 for l in LOG.read_text().splitlines() if l.startswith(d) and "limpeza" in l)


def main():
    # O Epson Printer Utility aberto segura o USB e trava a fila de impressão.
    if subprocess.run(["pgrep", "-x", "epson-printer-u"], capture_output=True).returncode == 0:
        if kd("--warningyesno", "O Epson Printer Utility está aberto e bloqueia a impressora.\n"
              "Fechar ele agora?").returncode != 0:
            return
        subprocess.run(["pkill", "-x", "epson-printer-u"])
        time.sleep(2)
    n = today_count()
    if n >= 3 and kd("--warningyesno", f"Já houve {n} limpezas hoje.\n"
                     "Mais limpezas gastam muita tinta e enchem as almofadas.\nContinuar mesmo assim?").returncode != 0:
        return
    r = kd("--radiolist", "Escolha o modo:", *[x for k, (t, _) in MODES.items()
                                                for x in (k, t, "on" if k == "2" else "off")])
    if r.returncode != 0:
        return
    label, cycles = MODES[r.stdout.strip()]
    if kd("--yesno", f"Modo: {label}\n\nColoque papel A4 na bandeja.\nIniciar com o teste de bicos?").returncode != 0:
        return

    for i in range(1, cycles + 1):
        escputil("-n")
        wait_queue()
        ok = kd("--yesno", "Olhe o teste impresso.\nAs linhas de TODAS as cores estão completas, sem falhas?",
                "--yes-label", "Perfeito", "--no-label", "Há falhas").returncode == 0
        if ok:
            log(f"teste ok após {i - 1} limpeza(s) neste ciclo")
            kd("--msgbox", "Cabeçotes OK. Nenhuma limpeza adicional necessária.")
            return
        if i == cycles:
            break
        escputil("-c")
        log(f"limpeza {i}/{cycles - 1} (modo {label})")
        kd("--passivepopup", f"Limpeza {i}/{cycles - 1} enviada. Aguardando {WAIT_AFTER_CLEAN}s...", "10")
        wait_queue()
        time.sleep(WAIT_AFTER_CLEAN)

    log(f"falhas persistem após {cycles - 1} limpeza(s)")
    kd("--sorry", "Falhas persistem.\n\nDeixe a impressora DESLIGADA por 6 a 12 horas "
       "(a tinta amolece o entupimento) e rode de novo.\nSe continuar, a cabeça pode estar "
       "com ar ou seca; considere limpar com solução própria.")


if __name__ == "__main__":
    main()
