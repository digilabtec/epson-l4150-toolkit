#!/usr/bin/env python3
"""Configura o Wi-Fi da Epson L4150, guiado por kdialog.

A L4150 não aceita SSID e senha pelo USB: a rede só é configurada pelos botões do
painel (manual da L4150, págs. 14 a 21). O script guia o método escolhido, procura
a impressora na rede e cria uma fila CUPS para ela.

Métodos:
  1. WPS por botão: botão WPS do roteador + botão Wi-Fi da impressora (3 s).
  2. WPS por PIN: imprime a folha de status com o PIN, que você digita no roteador.
  3. Wi-Fi Direct + Web Config: o PC conecta na rede da própria impressora e abre o
     Web Config (http://192.168.223.1) para escolher a rede e digitar a senha.
     Precisa de Wi-Fi no PC.
  4. Só procurar a impressora na rede (já configurada) e criar a fila.
  5. Restaurar as configurações de rede de fábrica.

Ao achar a impressora, cria a fila "L4150-WiFi" (driver ESC/P-R). A fila USB
"L4150-Series" continua como está.
"""
import re
import subprocess
import time

TITLE = "Wi-Fi da Epson L4150"
QUEUE = "L4150-WiFi"
PPD = "lsb/usr/epson-inkjet-printer-escpr/Epson-L4150_Series-epson-escpr-en.ppd"  # nome em `lpinfo -m`
DIRECT_IP = "192.168.223.1"
SEARCH_SECONDS = 180

# Botões do painel da L4150 (manual, págs. 14 e 15)
BTN_WIFI = "Wi-Fi (escrito \"Wi-Fi\", ao lado das luzes de rede)"
BTN_INFO = "i (ícone de rede com a letra i, à direita do Wi-Fi)"
BTN_STOP = "Parar (círculo com losango, à direita dos botões de cópia)"


def kd(*args):
    return subprocess.run(["kdialog", "--title", TITLE, *args], capture_output=True, text=True)


def yes(*args):
    return kd(*args).returncode == 0


def popup(msg, secs=6):
    subprocess.Popen(["kdialog", "--title", TITLE, "--passivepopup", msg, str(secs)])


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


# ---------------------------------------------------------------- busca na rede

def find_printer():
    """Procura a L4150 via mDNS (avahi) e pelos backends de rede do CUPS. Devolve (uri, ip) ou None."""
    out = run("avahi-browse", "-rpt", "_pdl-datastream._tcp").stdout + \
        run("avahi-browse", "-rpt", "_ipp._tcp").stdout + run("avahi-browse", "-rpt", "_printer._tcp").stdout
    ip = None
    for line in out.splitlines():
        f = line.split(";")
        if f[0] == "=" and len(f) > 7 and f[2] == "IPv4" and re.search(r"L4150|ET-2700", line, re.I):
            ip = f[7]
            break
    uri = None
    lst = run("lpinfo", "--include-schemes", "dnssd,socket", "--timeout", "10", "-v").stdout
    for line in lst.splitlines():
        u = line.split(None, 1)[-1]
        if re.search(r"L4150", u, re.I) and not u.startswith("usb"):
            uri = u
            break
    if not uri and ip:
        uri = f"socket://{ip}:9100"
    return (uri, ip) if uri else None


def wait_for_printer():
    """Mostra uma barra de progresso enquanto procura a impressora."""
    r = kd("--progressbar", "Procurando a L4150 na rede...", str(SEARCH_SECONDS))
    ref = r.stdout.split()
    if ref:
        run("qdbus", *ref, "showCancelButton", "true")
    t0 = time.time()
    found = None
    while time.time() - t0 < SEARCH_SECONDS:
        found = find_printer()
        if found:
            break
        if ref:
            if run("qdbus", *ref, "wasCancelled").stdout.strip() == "true":
                break
            run("qdbus", *ref, "Set", "", "value", str(int(time.time() - t0)))
        time.sleep(5)
    if ref:
        run("qdbus", *ref, "close")
    return found


def create_queue(uri, ip):
    if run("lpstat", "-p", QUEUE).returncode == 0:
        if not yes("--yesno", f"A fila {QUEUE} já existe.\nAtualizar o endereço dela para:\n{uri}?"):
            return
    r = run("lpadmin", "-p", QUEUE, "-E", "-v", uri, "-m", PPD, "-D", "EPSON L4150 Series (Wi-Fi)",
            "-L", ip or "rede", "-o", "printer-is-shared=false")
    if r.returncode != 0:  # usuário fora do grupo de administração do CUPS
        r = run("pkexec", "lpadmin", "-p", QUEUE, "-E", "-v", uri, "-m", PPD,
                "-D", "EPSON L4150 Series (Wi-Fi)", "-L", ip or "rede")
    if r.returncode != 0:
        kd("--error", f"Não consegui criar a fila:\n{r.stderr}")
        return
    msg = f"Fila {QUEUE} criada.\nEndereço: {uri}" + (f"\nIP: {ip}" if ip else "")
    if yes("--yesno", msg + "\n\nImprimir a página de teste por Wi-Fi agora?"):
        run("lp", "-d", QUEUE, "/usr/share/cups/data/testprint")
        popup("Página de teste enviada por Wi-Fi.")


def finish():
    found = wait_for_printer()
    if not found:
        kd("--sorry", "Não achei a L4150 na rede.\n\n"
           "Confira a luz Wi-Fi do painel:\n"
           "- acesa fixa: conectada (o PC pode estar em outra rede ou o roteador isola clientes);\n"
           "- piscando junto com a outra luz: erro. Aperte o botão Wi-Fi para limpar o erro.\n\n"
           f"Aperte e solte o botão {BTN_INFO} para imprimir o relatório de conexão, que mostra a causa.")
        return
    uri, ip = found
    if yes("--yesno", f"L4150 encontrada na rede.\nEndereço: {uri}" + (f"\nIP: {ip}" if ip else "") +
           f"\n\nCriar a fila de impressão {QUEUE}?"):
        create_queue(uri, ip)


# ---------------------------------------------------------------- métodos

def wps_button():
    if not yes("--yesno", "WPS por botão\n\n"
               "1. Aperte e segure o botão WPS do roteador até a luz de segurança dele piscar.\n"
               f"2. Em até 2 minutos, segure o botão {BTN_WIFI} da impressora por cerca de 3 s,\n"
               "   até as duas luzes de rede piscarem alternadas.\n"
               "3. Quando conectar, a luz Wi-Fi de cima fica acesa fixa.\n\n"
               "Clique em Sim depois de apertar os dois botões."):
        return
    finish()


def wps_pin():
    if not yes("--yesno", "WPS por PIN\n\n"
               "1. Coloque papel A4 na bandeja.\n"
               f"2. Segure o botão {BTN_INFO} por pelo menos 10 s.\n"
               "   Sai a folha de status da rede, com o campo [WPS-PIN Code] (8 dígitos).\n\n"
               "Clique em Sim quando a folha sair."):
        return
    if not yes("--yesno", f"3. Segure juntos o botão {BTN_WIFI}\n   e o botão {BTN_STOP}\n"
               "   até as duas luzes de rede piscarem alternadas.\n"
               "4. Em até 2 minutos, digite o PIN da folha na página de configuração do roteador\n"
               "   (área WPS / PIN do dispositivo).\n\nClique em Sim depois de digitar o PIN."):
        return
    finish()


def wifi_iface():
    for line in run("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "dev").stdout.splitlines():
        dev, typ, state = (line.split(":") + ["", "", ""])[:3]
        if typ == "wifi" and state != "unavailable":
            return dev
    return None


def wifi_direct():
    iface = wifi_iface()
    if not iface:
        kd("--sorry", "Este PC não tem Wi-Fi disponível (wlan0 indisponível ou desligado no rfkill).\n"
           "O modo Wi-Fi Direct precisa que o PC conecte na rede da impressora.\n\n"
           "Use WPS por botão ou por PIN, ou faça este passo pelo celular:\n"
           f"conecte o celular na rede DIRECT-...-EPSON e abra http://{DIRECT_IP}")
        return
    prev = run("nmcli", "-t", "-f", "NAME,DEVICE", "con", "show", "--active").stdout
    prev = next((l.split(":")[0] for l in prev.splitlines() if l.endswith(":" + iface)), None)
    if not yes("--yesno", "Wi-Fi Direct + Web Config\n\n"
               f"1. Segure juntos o botão {BTN_WIFI}\n   e o botão {BTN_INFO}\n"
               "   até as duas luzes de rede piscarem alternadas. Espere a luz de baixo acender.\n"
               "2. Coloque papel A4 e segure o botão "
               f"{BTN_INFO} por 10 s para imprimir a folha de status.\n"
               "   Nela estão o SSID (DIRECT-...) e a senha do Wi-Fi Direct.\n\n"
               "Clique em Sim quando tiver a folha."):
        return
    ssid = kd("--inputbox", "SSID do Wi-Fi Direct (da folha de status):", "DIRECT-").stdout.strip()
    if not ssid:
        return
    pwd = kd("--password", f"Senha do Wi-Fi Direct para {ssid}:").stdout.rstrip("\n")
    popup(f"Conectando em {ssid}...")
    r = run("nmcli", "dev", "wifi", "connect", ssid, "password", pwd, "ifname", iface)
    if r.returncode != 0:
        kd("--error", f"Não conectou em {ssid}:\n{r.stderr or r.stdout}")
        return
    subprocess.Popen(["xdg-open", f"http://{DIRECT_IP}/"])
    yes("--msgbox", "O Web Config da impressora abriu no navegador.\n\n"
        "Lá, vá em Configuração de rede / Wi-Fi, escolha a rede da sua casa e digite a senha.\n"
        "A impressora reinicia a rede e a luz Wi-Fi de cima acende.\n\n"
        "Clique em OK quando terminar. O PC volta para a rede anterior.")
    run("nmcli", "con", "down", ssid)
    run("nmcli", "con", "delete", ssid)
    if prev:
        run("nmcli", "con", "up", prev)
    time.sleep(5)
    finish()


def reset_network():
    kd("--msgbox", "Restaurar rede de fábrica\n\n"
       "1. Desligue a impressora.\n"
       f"2. Segure o botão {BTN_INFO}\n   e ligue a impressora sem soltar.\n"
       "3. Solte quando a impressora ligar e as duas luzes de rede piscarem alternadas.\n\n"
       "Depois rode este script de novo e escolha um método de configuração.")


def main():
    r = kd("--radiolist", "Como configurar o Wi-Fi da L4150?",
           "1", "WPS por botão (roteador com botão WPS)", "on",
           "2", "WPS por PIN (digitar PIN no roteador)", "off",
           "3", "Wi-Fi Direct + Web Config (precisa de Wi-Fi no PC)", "off",
           "4", "Só procurar a impressora na rede e criar a fila", "off",
           "5", "Restaurar rede de fábrica", "off")
    if r.returncode != 0:
        return
    {"1": wps_button, "2": wps_pin, "3": wifi_direct, "4": finish, "5": reset_network}[r.stdout.strip()]()


if __name__ == "__main__":
    main()
