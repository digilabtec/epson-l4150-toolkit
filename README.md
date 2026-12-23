# epson-l4150-toolkit

Ferramentas para manter a Epson L4150 (USB `04b8:1135`) no Linux: reset do contador
de almofada, limpeza de cabeça, páginas de teste, scan com análise de qualidade,
configuração do Wi-Fi e página de informações da impressora.

Testado no CachyOS (base Arch), KDE Plasma, CUPS 2.4 e driver Epson ESC/P-R.
Histórico: [SESSAO_2026-12-15.md](SESSAO_2026-12-15.md), [SESSAO_2026-12-16.md](SESSAO_2026-12-16.md) e
[SESSAO_2026-12-16b.md](SESSAO_2026-12-16b.md).

## Situação atual

- **Monitor L4150 0.1.1** (programa com janela, em `monitor/`) publicado, com pacotes para Arch e Debian/Ubuntu.
- Aguardando resposta na issue
  [OpenPrinting/libcupsfilters#467](https://github.com/OpenPrinting/libcupsfilters/issues/467)
  (página de teste unificada e página PB). Próximos passos em [ROADMAP.md](ROADMAP.md).

## Fluxo de trabalho (skills)

Documentação → commit → tasks, nesta ordem: `skills/l4150-docs-sync`, `skills/l4150-commit`,
`skills/l4150-notion-sync`. O gate é `python3 scripts/docs-assert --secrets`; os padrões de dados pessoais que ele
procura ficam em `.privacy-patterns`, fora do git.

## Scripts

| Script | O que faz | Como rodar |
|---|---|---|
| `reset_l4150.py` | Lê, faz backup e zera os contadores de almofada (reinkpy). | `.venv/bin/python reset_l4150.py status\|backup\|reset` |
| `limpeza_turbo.py` | Teste de bicos → limpeza → espera → teste, guiado por kdialog. Modos Normal, Turbo e Profundo. Registra em `limpezas.log`. | `./limpeza_turbo.py` |
| `teste_preto.py` | Página com ~55% de preto (95% da tinta é K) para movimentar os bicos pretos. | `./teste_preto.py` |
| `teste_completo.py` | Página A4 cheia: texto 4–22 pt, gráficos, vetores, degradês, grade CMYK, linhas finas. `--preto` gera a v2 com blocos pretos extras. | `./teste_completo.py [--preto] [--no-print]` |
| `scan_analise.py` | Escaneia a 300 dpi, gira a imagem e mede faixas claras e densidade do preto. | `./scan_analise.py NOME` ou `./scan_analise.py --so-analise arquivo.png` |
| `pagina_teste_cups.py` | Troca a página de teste do sistema (botão "Imprimir página de teste" do KDE e do system-config-printer) pelo teste completo, com as informações do CUPS. | `./pagina_teste_cups.py [--instalar\|--restaurar]` |
| `configurar_wifi.py` | Configura o Wi-Fi da impressora pelos métodos do painel (WPS por botão, WPS por PIN, Wi-Fi Direct + Web Config), acha a impressora na rede e cria a fila `L4150-WiFi`. | `./configurar_wifi.py` |
| `pagina_info.py` | Lê o Web Config da impressora (status, rede, contadores de páginas) e o CUPS, e imprime uma página com tudo. | `./pagina_info.py [--fila FILA] [--host IP] [--no-print]` |

Os scripts de impressão e scan confirmam cada passo pelo kdialog.
`reset_l4150.py` usa o Python do `.venv` (reinkpy). Os outros usam o `python3` do sistema
(precisam de `numpy` e `pillow` para o scan).

## Instalação

```bash
git clone https://github.com/digilabtec/epson-l4150-toolkit.git
cd epson-l4150-toolkit
python -m venv .venv
.venv/bin/pip install "reinkpy[usb,net]@git+https://codeberg.org/atufi/reinkpy"
```

Pacotes usados (AUR no Arch/CachyOS):

- `epson-inkjet-printer-escpr`: driver da fila CUPS.
- `epsonscan2`: scanner (aplicativo e backend SANE).
- `epson-printer-utility`: monitor, teste de bicos e limpeza. Precisa do serviço `ecbd`.
- `kdialog`, `ghostscript`, `sane`, `avahi`, `networkmanager`.

## Pastas e arquivos gerados (fora do git)

- `backups/`: EEPROM antes e depois do reset (JSON endereço → valor).
- `scans/`: scans das páginas de teste e relatórios `*_analise.txt`.
- `limpezas.log`: cada limpeza de cabeça feita pelo script.
- `*.ps`, `*.pdf` na raiz: páginas geradas.
- `.sane/`: `dll.conf` só com o backend `epsonscan2`, usado pelo `scan_analise.py`.

## USB: conflitos e quedas

Só um programa por vez consegue falar com a impressora pelo USB.

| Situação | Efeito |
|---|---|
| Epson Printer Utility **aberto** | O `ecbd` consulta a impressora sem parar. O reset falha às vezes (`Resource busy`) e a fila pode travar. |
| Scanner acessado enquanto a impressora **ainda imprime** | O firmware reinicia o USB (`USB disconnect` no `journalctl -k`) e o scan falha. |
| Job cancelado no meio da impressão | Mesmo efeito: o USB reinicia em cerca de 10 s. |
| Impressora travada após muitos acessos seguidos | `Error during device I/O`. Só volta tirando da tomada. |

Regras:
- O `ecbd` pode ficar ativo. Sozinho ele não bloqueia nada.
- Feche o Epson Printer Utility antes de imprimir, escanear ou resetar. Os scripts perguntam e fecham.
- O CUPS dá o job por concluído quando entrega os dados, mas a impressora segue imprimindo
  (em `PLAIN_HIGH`, minutos). Espere a folha sair antes de escanear.
- `scan_analise.py` procura só o backend `epsonscan2`. O backend `epsonds` do SANE também
  abre a L4150 (como "ET-2700") e gera acesso USB à toa.
- Se der erro de E/S: desligue a impressora e tire da tomada por 30 s.

## Página de teste do sistema

O botão "Imprimir página de teste" imprime `/usr/share/cups/data/testprint`, um banner que o
filtro `bannertopdf` desenha sobre um modelo PDF, escrevendo por cima as informações do CUPS.
`pagina_teste_cups.py --instalar` (pede a senha pelo `pkexec`):

- grava o modelo em `/usr/share/cups/data/l4150-testpage.pdf` (o filtro só aceita essa pasta);
- guarda o `testprint` original em `testprint.orig`;
- adiciona `NoUpgrade = usr/share/cups/data/testprint` ao `/etc/pacman.conf`, para uma
  atualização não sobrescrever (o pacman grava a nova como `.pacnew`).

`--restaurar` desfaz tudo. O `testprint` vale para todas as impressoras do sistema.

## Wi-Fi

A L4150 não aceita SSID e senha pelo USB. `configurar_wifi.py` guia os métodos do painel
(manual da L4150, págs. 14 a 21). No Wi-Fi Direct o PC precisa de Wi-Fi: a impressora cria a
rede `DIRECT-...` e a senha sai na folha de status (segurar o botão **i** por 10 s). No Web
Config, a configuração fica em **Advanced Settings → Network → Wi-Fi → Setup**. A L4150 só
usa 2,4 GHz.

## Proposta para o OpenPrinting

A pasta [`upstream/`](upstream/) tem as páginas de teste propostas ao libcupsfilters: a
página padrão unificada (colorida), uma página para impressoras preto e branco e a correção do
`bannertopdf` para linhas longas. Veja [`upstream/LEIA-ME.md`](upstream/LEIA-ME.md).

## Programa gráfico: Tinteiro Monitor

O programa com janela começou aqui, na pasta [`monitor/`](monitor/) (Monitor L4150 0.3.2), e virou
um projeto próprio e genérico: **[Tinteiro Monitor](https://github.com/digilabtec/tinteiro-monitor)**.
Ele lê o modelo que a impressora informa, mostra o nível do chip quando existe e estima quando não
existe, e oferece só o que a impressora consegue fazer. A pasta `monitor/` fica como registro da
versão 0.3.2 e não recebe funções novas.

## Licença

[Apache License 2.0](LICENSE), a mesma do CUPS e do libcupsfilters.

`reset_l4150.py` usa a biblioteca [reinkpy](https://codeberg.org/atufi/reinkpy), que é
AGPL-3.0-or-later e não faz parte deste repositório (é instalada à parte, no `.venv`). Ao
rodar o script junto com ela, vale também a AGPL da reinkpy.

## Aviso

O reset zera só o contador em software. As almofadas continuam recebendo tinta.
Instale um tanque externo de descarte ou troque/lave as almofadas.
Cada limpeza de cabeça manda mais tinta para as almofadas.
Use por sua conta e risco.
A Phoenix Akili project. https://www.linkedin.com/company/phoenix-akili/
