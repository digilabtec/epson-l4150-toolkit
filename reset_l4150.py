#!/usr/bin/env python3
"""Reset do contador da almofada de tinta residual (waste ink pad) da Epson L4150.

Uso:
  ./reset_l4150.py status    # detecta a impressora e lê a EEPROM (somente leitura)
  ./reset_l4150.py backup    # salva a EEPROM em backups/eeprom-<data>.json
  ./reset_l4150.py reset     # faz backup e zera os contadores (pede confirmação)

Aviso: isto zera apenas o contador em software. As almofadas físicas continuam
absorvendo tinta. Troque ou limpe as almofadas, ou ligue o tubo de descarte a um
recipiente externo, para evitar vazamento de tinta.
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import reinkpy

MODEL = "L4150"
BACKUP_DIR = Path(__file__).resolve().parent / "backups"


def kd(*args):
    """Executa kdialog; retorna True se o usuário confirmou (exit 0)."""
    return subprocess.run(["kdialog", "--title", "Epson L4150", *args]).returncode == 0


def find_printer():
    # O Epson Printer Utility aberto faz o ecbd consultar a impressora e gera "Resource busy".
    if subprocess.run(["pgrep", "-x", "epson-printer-u"], capture_output=True).returncode == 0:
        if not kd("--warningyesno", "O Epson Printer Utility está aberto e disputa o USB.\nFechar ele agora?"):
            sys.exit("Cancelado.")
        subprocess.run(["pkill", "-x", "epson-printer-u"])
        time.sleep(3)
    for attempt in range(3):  # o ecbd pode estar no meio de uma consulta; tenta de novo
        try:
            return _find_printer()
        except SystemExit:
            if attempt == 2:
                raise
            print("Impressora ocupada, tentando de novo em 5 s...")
            time.sleep(5)


def _find_printer():
    devs = [d for d in reinkpy.Device.find() if "L4150" in str(d)]
    if not devs:
        sys.exit("Impressora L4150 não encontrada. Ligue, conecte o USB e feche o spooler/app de impressão.")
    # Prefere USB direto; cai para /dev/usb/lpX se não houver.
    devs.sort(key=lambda d: 0 if "@usb:" in str(d) else 1)
    last = None
    for d in devs:
        e = d.epson
        e.configure(MODEL)
        try:
            e.read_eeprom(0)  # teste de acesso
            print(f"Usando: {d}")
            return d, e
        except Exception as ex:  # noqa: BLE001
            last = ex
            print(f"Falha em {d}: {ex}")
    sys.exit(f"Sem acesso à impressora ({last}). Veja 'Permissões' no README.md.")


def dump(e):
    return {str(a): v for a, v in e.read_eeprom(*range(256))}


def backup(e):
    BACKUP_DIR.mkdir(exist_ok=True)
    path = BACKUP_DIR / f"eeprom-{datetime.now():%Y%m%d-%H%M%S}.json"
    path.write_text(json.dumps(dump(e), indent=1, default=str))
    print(f"Backup salvo em {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["status", "backup", "reset"])
    ap.add_argument("-y", "--yes", action="store_true", help="não pedir confirmação")
    a = ap.parse_args()

    _, e = find_printer()
    if a.cmd == "status":
        print(json.dumps(dump(e), indent=1, default=str))
        return
    backup(e)
    if a.cmd == "backup":
        return
    if not a.yes:
        if not kd("--warningyesno",
                  "O reset zera só o contador em software.\n"
                  "As almofadas físicas continuam absorvendo tinta: troque/lave "
                  "ou use um recipiente externo.\n\nZerar os contadores agora?"):
            sys.exit("Cancelado.")
    e.reset_waste()
    msg = "Reset enviado.\nDesligue a impressora, espere 10 s e ligue de novo."
    print(msg)
    kd("--msgbox", msg)


if __name__ == "__main__":
    main()
