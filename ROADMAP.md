# Roadmap

Estado em 2026-12-21: Monitor L4150 0.3.2 (peso da tinta pela cobertura das páginas que o programa imprime; leitura por foto validada em fotos reais), proposta de páginas de teste aguardando o
OpenPrinting, cadastro do AUR fechado temporariamente.

Legenda: **[dono]** precisa de ação ou decisão do dono · **[externo]** depende de terceiros.

## Próxima sessão (por ordem)

1. ~~Foto real dos tanques.~~ Recebida em 2026-12-21 e validada (ver 3.6).
2. **[dono]** Informar os níveis atuais pela primeira vez: Status → Informar níveis → Ler de uma foto. **[dono]** Dizer qual é a "linha inferior" da janela: a barra mais baixa ou o triângulo ▼ (muda o 0% em cerca de 6 pontos).
3. Acompanhar os PRs OpenPrinting/libcupsfilters#543 (correção do `bannertopdf`) e #544 (páginas de teste); responder ao que o mantenedor pedir, em inglês.
4. **[dono]** Escolher o nome novo (1.1) e fazer a renomeação para 0.4.0 (1.2), depois o release no GitHub (1.3).
5. Levar o roteiro de teste da janela para `monitor/tests/` (3.5).
6. Ver se o cadastro do AUR reabriu (1.5).

## 1. Distribuição do programa

| # | Passo | Depende de | Aceite |
|---|---|---|---|
| 1.1 | **[dono]** Escolher o nome novo, sem marca registrada. "Epson", "EcoTank" e "L4150" são marcas da Seiko Epson. Opções: Ink Tank Monitor, TankJet Monitor, PrintHead Care. | — | nome registrado aqui |
| 1.2 | Renomear programa, pacote, ícone, `.desktop`, pastas de dados (`~/.config`, `~/.local/share`) com migração dos dados antigos. Versão 0.4.0. No PKGBUILD novo: `replaces=('l4150-monitor')` e `conflicts=('l4150-monitor')`, para o pacman trocar o pacote instalado. No `.desktop`: uma só categoria principal (`Categories=Settings;HardwareSettings;Printing;Qt;`), apontado pelo `desktop-file-validate`. | 1.1 | `docs-assert` verde, selftest e pacotes testados em contêiner |
| 1.3 | Release no GitHub com o `.deb` e o pacote do Arch. | 1.2 | arquivos baixados do release e instalados em contêiner limpo |
| 1.4 | ~~Instalar o pacote neste PC.~~ Feito em 2026-12-16: `l4150-monitor 0.3.0-1` compilado com `makepkg` e instalado com `pacman -U`; reinkpy no ambiente do programa (`~/.local/share/l4150-monitor/venv`). Após a troca de nome, o pacote novo substitui este. | 1.3 | — |
| 1.5 | **[dono][externo]** Criar conta no AUR quando o cadastro reabrir (aviso em aur-general e archlinux.org/news). Chave SSH: a mesma do GitHub. | AUR | `ssh aur@aur.archlinux.org` responde com o usuário |
| 1.6 | Publicar no AUR: `.SRCINFO`, `namcap`, push. | 1.2, 1.5 | pacote visível no AUR e instalável com `yay`/`paru` |
| 1.7 | Suporte a outras Epson: perfil por modelo (L3150, L3250, ET-2700…), detectar pelo ID IEEE 1284 e pelo SNMP. | 1.2 | ao menos um segundo modelo testado por um usuário |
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
