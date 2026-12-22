# Roadmap

Estado em 2026-12-22: o programa com janela virou um projeto próprio, **Tinteiro Monitor**
(https://github.com/digilabtec/tinteiro-monitor, 0.4.0.dev0, genérico: lê o modelo da impressora), e é lá
que ele evolui; `monitor/` fica aqui na 0.3.2, sem funções novas. #543 mesclado no libcupsfilters; #544
aprovado pelo revisor e com as mudanças pedidas pelo mantenedor; pergunta sobre onde alocar o Tinteiro
Monitor aberta na discussão #553. Cadastro do AUR ainda fechado.

Legenda: **[dono]** precisa de ação ou decisão do dono · **[externo]** depende de terceiros.

## Próxima sessão (por ordem)

1. **[externo]** Esperar o Till: revisão final do #544 (README das páginas de teste enviado em 2026-12-22) e
   resposta na discussão #553 (onde alocar o Tinteiro Monitor). Responder em inglês.
2. **[dono]** Testar o Tinteiro Monitor neste PC (instalado: `tinteiro-monitor 0.4.0.dev0-2`) e decidir quando
   remover o Monitor L4150 (`pacman -R l4150-monitor`).
3. **[dono]** Informar os níveis de tinta no Tinteiro Monitor (o histórico migrado não traz níveis).
4. Seguir o roadmap do Tinteiro Monitor no repositório dele (`docs/PROPOSAL.md`): interface em inglês com
   tradução pt_BR, fila pelo polkit, capturas para o Flathub, release v0.4.0.
5. Ver se o cadastro do AUR reabriu (1.5).

## 1. Distribuição do programa

| # | Passo | Depende de | Aceite |
|---|---|---|---|
| 1.1 | ~~Escolher o nome novo.~~ Feito em 2026-12-22: **Tinteiro Monitor** (livre no PyPI, AUR, Debian, Flathub e GitHub). Antes: escolher o nome novo, sem marca registrada. "Epson", "EcoTank" e "L4150" são marcas da Seiko Epson. Opções: Ink Tank Monitor, TankJet Monitor, PrintHead Care. | — | nome registrado aqui |
| 1.2 | ~~Renomear.~~ Feito em 2026-12-22 no projeto novo (PR #4 do tinteiro-monitor): pacote `tinteiro_monitor`, ID `io.github.digilabtec.TinteiroMonitor`, migração dos dados do `l4150-monitor`, AppStream e man page. | 1.1 | CI verde; `.deb` instalado e iniciado no Debian 13 |
| 1.3 | Release no GitHub com o `.deb` e o pacote do Arch. | 1.2 | arquivos baixados do release e instalados em contêiner limpo |
| 1.4 | ~~Instalar o pacote neste PC.~~ Feito em 2026-12-16: `l4150-monitor 0.3.0-1` compilado com `makepkg` e instalado com `pacman -U`; reinkpy no ambiente do programa (`~/.local/share/l4150-monitor/venv`). Após a troca de nome, o pacote novo substitui este. | 1.3 | — |
| 1.5 | **[dono][externo]** Criar conta no AUR quando o cadastro reabrir (aviso em aur-general e archlinux.org/news). Chave SSH: a mesma do GitHub. | AUR | `ssh aur@aur.archlinux.org` responde com o usuário |
| 1.6 | Publicar no AUR: `.SRCINFO`, `namcap`, push. | 1.2, 1.5 | pacote visível no AUR e instalável com `yay`/`paru` |
| 1.7 | ~~Suporte a outras impressoras.~~ Feito no Tinteiro Monitor: modelo lido do Device ID IEEE 1284 (USB, SNMP) e do mDNS, nível de tinta do chip quando existe, botões só para o que a impressora faz. Falta testar em outros modelos (voluntários). | — | relatório por modelo |
| 1.8 | Flathub: manifesto, acesso ao USB justificado, metainfo, capturas. | 1.2, 1.7 | submissão aceita |
| 1.9 | Debian/Ubuntu oficiais. | 1.7, mantenedor voluntário | pacote no Debian |
| 1.10 | (opcional) Avisar o autor do `escp-utility` e oferecer o que ele não tem (status pela rede, proteção do USB, Wi-Fi). | — | contato feito |

Regras: o reset da almofada continua como complemento opcional (reinkpy instalada à parte, processo separado,
backup obrigatório, aviso claro). A descrição nas lojas diz que ele não substitui a limpeza ou troca das almofadas.

## 2. Páginas de teste (OpenPrinting/libcupsfilters#467)

| # | Passo | Depende de | Aceite |
|---|---|---|---|
| 2.1 | ~~Resposta do mantenedor.~~ Feito em 2026-12-21: enviar sempre a página colorida (a PB fica instalada para testes avançados, sem seleção automática) e dois PRs separados. | — | comentário na issue |
| 2.2 | ~~Fork, patch no master, commits em inglês, `make check`, PR.~~ Feito em 2026-12-21: #543 (`bannertopdf`, com teste que falha sem a correção) e #544 (página colorida estendida, página PB e teste). `make check`: 79 de 81 passam, 1 ignorado e 1 falha que também falha no master sem a mudança (`test-ghostscript-adobe-reader-ps.sh`). Pendente: revisão do mantenedor. | — | PRs mesclados |
| 2.3 | Teste da página PB (o `make check` não cobre). | 2.2 | teste novo no PR |
| 2.4 | Manter o repositório público enquanto a issue/PR estiver aberta (as prévias vêm dele). | — | — |

## 3. Monitor L4150: funções

| # | Passo | Aceite |
|---|---|---|
| 3.1 | **[dono]** Testar na impressora real o que hoje só foi simulado: limpeza guiada, alinhamento, reset da almofada, Wi-Fi, Wi-Fi Direct, limpeza das guias, página de teste do sistema, scan pelo botão. | cada função executada uma vez sem erro |
| 3.2 | ~~Estimativa de tinta.~~ Feito na 0.2.0: nível informado pelo usuário, desconto por páginas (7.500 P&B / 6.000 cor, folheto Epson) e limpezas, autocalibração e aviso abaixo de 20%. Pendente: medir o gasto real de uma limpeza (hoje 1% por tanque, valor inicial). | — |
| 3.3 | Regra udev para `/dev/usb/lp*` da Epson no pacote, para o status pelo USB funcionar sem o grupo `lp`. | status pelo USB num usuário fora do grupo `lp` |
| 3.4 | Tradução para inglês (necessária para AUR/Flathub fora do Brasil). | interface em inglês com `LANG=en_US` |
| 3.5 | Testes automáticos versionados. Parcial: `monitor/tests/` tem 11 testes (estimativa, leitura por foto, tela da foto). **O roteiro da janela com a impressora real (29 verificações) estava em `/tmp` e foi apagado no reboot de 2026-12-21**; precisa ser reescrito dentro do repositório. Regra: nada de teste em `/tmp`. | roteiro da janela em `monitor/tests/` |
| 3.6 | ~~Testar a leitura por foto com fotos reais.~~ Feito em 2026-12-21 com 3 fotos: o reconhecimento por cor falhava na L4150 real (as tintas aparecem cinza) e o magenta de uma foto escura lia 100%; corrigido na 0.3.1. Consistência entre as 3 fotos: 2,8 pontos em média, 4,2 no máximo. Pendente: exatidão contra um nível conhecido (ex.: fotografar logo depois de uma recarga até a linha superior). | foto de um tanque recém-cheio lendo ~100% |
| 3.7 | ~~Peso da tinta pela cobertura da página.~~ Feito na 0.3.2 para o que o programa imprime (PDF/PostScript, medido com Ghostscript; cinza e preto só no K). Pendente: medir o consumo real de uma página com cobertura conhecida e comparar com o nível lido pela foto; estender a jobs de outros programas só com um filtro do CUPS (exige administrador, decisão do dono). | tanque cai o previsto após um lote de páginas medidas |
| 3.8 | ~~Procurar contador de tinta por cor na EEPROM.~~ Feito em 2026-12-21 (dumps antes/depois de bloco ciano, magenta, amarelo, preto e ciano com metade da área): os endereços 130–131, 206–208, 212–214 e 216–217 sobem a cada página, mas misturam cores e não são proporcionais à cobertura (130–131: ciano cheio +42, metade +32, preto +14). Não há contador por tanque legível. Descartado. | — |

## 4. Impressora

| # | Passo | Aceite |
|---|---|---|
| 4.1 | **[dono]** Limpar o rolo de coleta e a base por onde o papel passa (deslocamento de 28 mm numa folha colorida). | página colorida sem deslocamento |
| 4.2 | Alinhamento da cabeça (faixas claras de ~8 mm no preto). | scan sem o padrão de 8 mm |
| 4.3 | Escanear uma referência de preto (laser ou revista) junto com a folha de teste. | densidade do scanner calibrada |
| 4.4 | **[dono]** Tanque externo de descarte ou troca das almofadas. | — |

## 5. Estação

| # | Passo | Aceite |
|---|---|---|
| 5.1 | Passar para o cofre (`with-cred`) os tokens em texto puro do `~/.kiro/settings/mcp.json` (obsidian, supermemory, atlassian) e apagar `/mnt/Projetos/credential.env`. | nenhum token em texto puro |
| 5.2 | `gh`: a conta ativa é `digilabtec`; voltar com `gh auth switch -u andreprado-egsys` para os projetos do trabalho. | — |
| 5.3 | (opcional) Desativar o Wi-Fi Direct da impressora e o Wi-Fi do PC (`nmcli radio wifi off`). | — |
