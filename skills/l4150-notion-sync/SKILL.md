---
name: l4150-notion-sync
description: "Registro do epson-l4150-toolkit no Notion: página-mestra, página de sessão e Task List. Usar ao registrar bloco, task ou sessão, depois da publicação."
---

# epson-l4150-toolkit — registro no Notion (tríade 3/3)

Ordem da tríade: `l4150-docs-sync` → `l4150-commit` → **`l4150-notion-sync`**.
Roda depois da publicação: registra **o que foi publicado**, com o sha que existe no `origin`
(`digilabtec/epson-l4150-toolkit`).

## Destinos fixos

| Destino | Id |
|---|---|
| Página-mestra `epson-l4150-toolkit — Manutenção da Epson L4150 no Linux` | `439ddfb8-bc0c-816b-bc65-f7916ce38855` |
| Task List | checklist (`to_do`) na seção "Task List" da mestra |
| Páginas de sessão | filhas da mestra, título `AAAA-MM-DD — <título>` |

Este projeto não usa Jira.

## Regras

1. **Buscar antes de criar.** Mestra e páginas de sessão são procuradas pelo título (`API-post-search`); existindo,
   atualizar. Nunca duplicar.
2. **Só número medido:** testes, versão, sha e contagens vêm do relatório do `l4150-docs-sync` e da prova de
   publicação do `l4150-commit` desta sessão.
3. **Sanitização:** sem número de série, MAC, IP, nome ou senha de Wi-Fi, token, e-mail, caminhos locais.
   Linguagem de equipe de produto.
4. **Um só GitHub:** `digilabtec/epson-l4150-toolkit`. Upstream citado só pelo link público
   (`OpenPrinting/libcupsfilters#467`).
5. **Testado × simulado:** a task só fica `checked` com evidência real; o que foi só simulado fica aberto, com
   "simulado" na descrição.
6. **Conteúdo enxuto:** callout de estado, listas curtas, no máximo uma tabela.

## Fluxo

1. **Coletar:** título do bloco, data, sha publicado (`git ls-remote origin refs/heads/main`), versão/tag, resultado
   do gate, testes, pendências e decisões abertas do dono, estado da issue upstream (`gh issue view 467 -R
   OpenPrinting/libcupsfilters`).
2. **Ler a mestra** (`API-retrieve-page-markdown`) e achar a seção Task List e os itens pelo texto.
3. **Página de sessão** (filha da mestra): callout (estado, sha, gate); o que mudou (5–10 itens); medições;
   decisões e pendências; quadrantes Q1–Q4 resumidos.
4. **Task List:** marcar o que foi entregue (com o sha) e acrescentar tasks novas no fim.
   Formato: `[Área] Título. Aceite: critério mensurável. Evidência: commit <sha>.`
   Áreas: `[Impressora]`, `[Monitor]`, `[Pacotes]`, `[Upstream]`, `[Projeto]`.
5. **Mestra:** atualizar só o que mudou (callout com data da última sync, estado, roadmap).
6. **Confirmar** lendo de volta e informar os links.

## Saída esperada
Links da mestra e da página de sessão, tasks marcadas/criadas e o que mudou na mestra.
