#!/usr/bin/env python3
"""Imprime uma página com as informações da Epson L4150.

Lê ao vivo o Web Config da impressora (status, rede, Wi-Fi Direct, contadores de
páginas, hardware) e o CUPS (filas e driver), soma o histórico local de limpezas e
resets, gera pagina_info.ps e imprime na fila escolhida (padrão: L4150-WiFi).

Uso:
  ./pagina_info.py                 # gera e imprime em L4150-WiFi
  ./pagina_info.py --fila L4150-Series
  ./pagina_info.py --host 192.168.0.50   # endereço da impressora, se a busca falhar
  ./pagina_info.py --no-print      # só gera o .ps
"""
import html
import re
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "pagina_info.ps"
W, H = 595, 842
M = 0.55 * 72
X0, X1 = M, W - M


def fetch(host, page):
    url = f"http://{host}/PRESENTATION/ADVANCED/{page}/TOP"
    with urllib.request.urlopen(url, timeout=15) as r:
        s = r.read().decode("utf-8", "replace")
    s = re.sub(r"<script.*?</script>|<!--.*?-->", " ", s, flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "\n", s)).replace("\xa0", " ")
    return [l.strip() for l in s.splitlines() if l.strip()]


def pairs(lines, start=None, stop=None):
    """Converte linhas 'Chave :' seguidas do valor em lista de (chave, valor)."""
    if start:
        lines = lines[lines.index(start) + 1:] if start in lines else lines
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if stop and l == stop:
            break
        if l.endswith(":"):
            nxt = lines[i + 1] if i + 1 < len(lines) and not lines[i + 1].endswith(":") else ""
            out.append((l[:-1].strip(), nxt))
            i += 2 if nxt else 1
        else:
            i += 1
    return out


def discover():
    """Endereços IPv4 da L4150 anunciados por mDNS (avahi), sem o do Wi-Fi Direct."""
    out = subprocess.run(["avahi-browse", "-rpt", "_pdl-datastream._tcp"], capture_output=True, text=True).stdout
    ips = []
    for line in out.splitlines():
        f = line.split(";")
        if f[0] == "=" and len(f) > 7 and f[2] == "IPv4" and "L4150" in line and not f[7].startswith("192.168.223."):
            ips.append(f[7])
    return ips


def resolve_host():
    hosts = [sys.argv[sys.argv.index("--host") + 1]] if "--host" in sys.argv else discover()
    for h in hosts:
        try:
            fetch(h, "INFO_BEHAVIORINFO")
            return h
        except Exception:
            continue
    sys.exit("Impressora não encontrada na rede. Informe o endereço com --host IP.")


def collect():
    host = resolve_host()
    prt = fetch(host, "INFO_PRTINFO")
    net = fetch(host, "INFO_NWINFO")
    ment = fetch(host, "INFO_MENTINFO")
    hw = fetch(host, "INFO_BEHAVIORINFO")
    status = prt[prt.index("Printer Status") + 1] if "Printer Status" in prt else "?"
    keep = {"Firmware", "Root Certificate Version", "Serial Number", "Network MAC Address",
            "Wi-Fi Direct MAC Address", "Epson Connect Status", "Google Cloud Print Status"}
    produto = [("Modelo", "EPSON L4150 Series"), ("Status", status)] + \
        [(k, v) for k, v in pairs(prt) if k in keep]
    # A aba "Network" vem antes da "Wi-Fi Direct" na mesma página
    allnet = pairs(net)
    cut = next(i for i, (k, _) in enumerate(allnet) if k == "Connection Method") if \
        any(k == "Connection Method" for k, _ in allnet) else len(allnet)
    rede_keep = ["Device Name", "Connection Status", "Signal Strength", "SSID", "Channel", "Wi-Fi Mode",
                 "Security Level", "Obtain IP Address", "IP Address", "Subnet Mask", "Default Gateway",
                 "Primary DNS Server", "Secondary DNS Server", "MAC Address", "IPv6 Link-Local Address",
                 "IPv6 Stateless Address 1"]
    rede = [(k, v) for k, v in allnet[:cut - 1] if k in rede_keep]
    direct = [("Dispositivos conectados" if k.startswith("The number") else k, v) for k, v in allnet[cut - 1:]
              if k in ("Connection Method", "SSID", "IP Address", "Channel", "Security Level",
                       "The number of connected devices", "MAC Address")]
    cont = [(k, v) for k, v in pairs(ment) if v and re.fullmatch(r"[\d-]+", v)]
    hard = [(k, v) for k, v in pairs(hw)]
    return host, produto, rede, direct, cont, hard


def local_info():
    filas = []
    for line in subprocess.run(["lpstat", "-v"], capture_output=True, text=True).stdout.splitlines():
        m = re.match(r"\S+ de (\S+): (.+)", line) or re.match(r"device for (\S+): (.+)", line)
        if m and "L4150" in m.group(1):
            filas.append((m.group(1), m.group(2)))
    hist = []
    log = HERE / "limpezas.log"
    if log.exists():
        days = {}
        for l in log.read_text().splitlines():
            if re.search(r"limpeza \d", l):
                days[l[:10]] = days.get(l[:10], 0) + 1
        hist += [(f"Limpezas em {d}", str(n)) for d, n in sorted(days.items())]
    backups = sorted((HERE / "backups").glob("eeprom-*.json"))
    if backups:
        hist.append(("Último backup da EEPROM", backups[-1].name))
    hist.append(("Nível de tinta", "não medido pela L4150: conferir nos tanques"))
    return filas, hist


def esc(t):
    t = t.encode("latin-1", "replace").decode("latin-1")
    return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build(host, produto, rede, direct, cont, hard, filas, hist):
    o = ["%!PS-Adobe-3.0", f"%%BoundingBox: 0 0 {W} {H}", "%%Pages: 1", "%%Page: 1 1",
         # Helvetica com acentos (ISO Latin-1)
         "/Helvetica findfont dup length dict begin {1 index /FID ne {def} {pop pop} ifelse} forall "
         "/Encoding ISOLatin1Encoding def currentdict end /HelvL exch definefont pop",
         "/Helvetica-Bold findfont dup length dict begin {1 index /FID ne {def} {pop pop} ifelse} forall "
         "/Encoding ISOLatin1Encoding def currentdict end /HelvBL exch definefont pop"]
    y = H - M

    def text(x, yy, s, font="HelvL", size=8, gray=0):
        o.append(f"{gray} setgray /{font} findfont {size} scalefont setfont {x:.1f} {yy:.1f} moveto ({esc(s)}) show")

    o.append(f"0 setgray {X0} {y-26} {X1-X0} 26 rectfill")
    text(X0 + 8, y - 18, "EPSON L4150 - INFORMAÇÕES DA IMPRESSORA", "HelvBL", 14, 1)
    text(X1 - 140, y - 17, datetime.now().strftime("gerado em %d/%m/%Y %H:%M"), "HelvL", 8, 1)
    y -= 40
    colw = (X1 - X0) / 2 - 8

    def section(x, yy, title, rows, kw=120):
        text(x, yy, title, "HelvBL", 9)
        o.append(f"0.6 setgray 0.5 setlinewidth {x} {yy-3:.1f} moveto {x+colw:.1f} {yy-3:.1f} lineto stroke")
        yy -= 13
        for k, v in rows:
            text(x, yy, k, "HelvL", 7, 0.35)
            text(x + kw, yy, v or "-", "HelvL", 7.5)
            yy -= 10
        return yy - 8

    xl, xr = X0, X0 + colw + 16
    yl = section(xl, y, "PRODUTO", produto, 105)
    yl = section(xl, yl, "HARDWARE", hard, 105)
    yl = section(xl, yl, "WI-FI DIRECT", direct, 105)
    yl = section(xl, yl, "HISTÓRICO LOCAL (este PC)", hist, 105)
    yr = section(xr, y, f"REDE Wi-Fi (lido de {host})", rede, 105)
    yr = section(xr, yr, "CONTADORES DE PÁGINAS", cont, 175)
    yy = min(yl, yr)
    text(X0, yy, "FILAS NO CUPS DESTE PC", "HelvBL", 9)
    o.append(f"0.6 setgray 0.5 setlinewidth {X0} {yy-3:.1f} moveto {X1} {yy-3:.1f} lineto stroke")
    yy -= 13
    for name, uri in filas:
        text(X0, yy, name, "HelvBL", 7.5)
        text(X0 + 80, yy, uri[:110], "HelvL", 7)
        yy -= 10
    text(X0, yy - 2, "Driver: EPSON L4150 Series, Epson Inkjet Printer Driver (ESC/P-R) for Linux", "HelvL", 7, 0.35)
    text(X0, M, "Fontes: Web Config da impressora (Status e Network), CUPS (lpstat) e arquivos do projeto "
         "epson-l4150-reset.", "HelvL", 6, 0.4)
    o += ["showpage", "%%EOF"]
    return "\n".join(o) + "\n"


def main():
    fila = sys.argv[sys.argv.index("--fila") + 1] if "--fila" in sys.argv else "L4150-WiFi"
    data = collect()
    OUT.write_text(build(*data, *local_info()), encoding="latin-1", errors="replace")
    print(f"Gerado: {OUT}")
    if "--no-print" not in sys.argv:
        r = subprocess.run(["lp", "-d", fila, "-o", "media=A4", str(OUT)], capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())


if __name__ == "__main__":
    main()
