---
name: l4150-docs-sync
description: "Docs-as-Code do epson-l4150-toolkit (digilabtec/epson-l4150-toolkit) com número medido por execução. Usar ao atualizar README, monitor/README, sessão ou proposta upstream. Não commita."
---

# epson-l4150-toolkit — documentação (tríade 1/3, roda primeiro)

Ordem da tríade: **`l4150-docs-sync`** (documenta) → `l4150-commit` (versiona e publica) →
`l4150-notion-sync` (registra as tasks). Esta skill **não faz commit nem push**.

## Princípios

1. **Número medido, não lembrado:** contagem de testes, versão, contadores da impressora, tamanho de pacote e
   resultado de scan saem de comando executado **nesta sessão**. Número antigo só fica com data ("medido em …").
2. **Repositório público:** tudo o que é versionado é sanitizado. Nunca versionar número de série, MAC, IP da rede
   de casa, nome ou senha de Wi-Fi, IPv6 público, e-mail do trabalho, token. Os padrões pessoais ficam em
   `.privacy-patterns` (git-ignored) e o `scripts/docs-assert` confere.
3. **Testado ≠ simulado ≠ não testado:** doc diz qual dos três. Função que imprime, limpa, zera ou troca rede só é
   "testada" se rodou na impressora real nesta ou numa sessão registrada.
4. **Upstream em inglês:** tudo o que vai para o OpenPrinting (issue, PR, commits, `upstream/**`) é em inglês e
   desenhado por programa. O resto do projeto pode ser em português.
5. **Um só GitHub:** `digilabtec/epson-l4150-toolkit`. Doc não cita a conta do trabalho.

## Mapa do que documentar

| Camada | Arquivos | Versionado |
|---|---|---|
| Visão e scripts | `README.md` (tabela de scripts, conflitos de USB, licença) | sim |
| Programa | `monitor/README.md` (abas, instalação, testado/simulado, limitações) | sim |
| Sessões | `SESSAO_<AAAA-MM-DD>.md` na raiz, sanitizado | sim |
| Proposta upstream | `upstream/LEIA-ME.md`, `upstream/v2-unified/*` | sim |
| Ferramental | `scripts/docs-assert`, `skills/` | sim |
| Dados da impressora | `backups/`, `scans/`, `limpezas.log`, `.privacy-patterns` | **não** |
| Memória | Obsidian `Sessões/`; Supermemory (`[epson-l4150] …`) | fora do repo |

## Checklist

1. **Medir** (copiar a saída):
   ```bash
   python3 scripts/docs-assert --secrets          # → "docs-assert: VERDE (...)" ou uma linha por problema
   git status --short | wc -l                     # volume do que vai para o commit
   git describe --tags --abbrev=0                 # última versão publicada
   ```
   Se a sessão mexeu no programa, também:
   ```bash
   cd monitor/src && QT_QPA_PLATFORM=offscreen python3 -m l4150_monitor --selftest
   ```
   Pacotes: `makepkg` (Arch) e `monitor/packaging/debian/build-deb.sh` em contêiner, com a instalação testada em
   contêiner limpo; sem isso, escrever "pacote não testado nesta sessão".
2. **Atualizar o versionado** com o que mudou: README (tabela de scripts), `monitor/README.md` (abas, testado ×
   simulado, versão do `.deb`), `upstream/LEIA-ME.md` (estado da issue/PR).
3. **Sessão** `SESSAO_<AAAA-MM-DD>.md`: objetivo, o que mudou, métricas com o comando de origem, decisões,
   pendências e os **4 quadrantes**: Q1 erros e omissões · Q2 requisitos explícitos do dono · Q3 correções
   aplicadas · Q4 evoluções futuras. Sem dado pessoal.
4. **Memória:** nota `Sessões/<data> epson-l4150 <título>.md` no Obsidian e destilação curta no Supermemory com
   prefixo `[epson-l4150]`, sem credencial nem dado pessoal.
5. **Porta de saída:** `docs-assert` VERDE. Só então passar a `l4150-commit`.

## Saída esperada
Tabela de arquivos alterados, métricas medidas com o comando de origem e o próximo passo: `l4150-commit`.
