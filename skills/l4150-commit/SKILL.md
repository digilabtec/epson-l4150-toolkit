---
name: l4150-commit
description: "Commit e publicação do epson-l4150-toolkit só no GitHub digilabtec (digilabtec/epson-l4150-toolkit, público), com sanitização, gate e prova de publicação. Usar SOMENTE quando o dono pedir commit ou push."
---

# epson-l4150-toolkit — commit e publicação (tríade 2/3)

Ordem da tríade: `l4150-docs-sync` → **`l4150-commit`** → `l4150-notion-sync`.
Única skill da tríade que faz `git commit`/`git push`, e só com pedido explícito do dono.

## Remote único

| Remote | Repositório | Visibilidade | Recebe |
|---|---|---|---|
| `origin` | `git@github.com:digilabtec/epson-l4150-toolkit.git` | **público** | tudo que passa no gate |

- **Só a conta digilabtec.** Outro remote em `git remote -v`: **parar** e perguntar. Nunca usar `andreprado-egsys`.
- SSH com a chave pessoal **por comando**, sem mexer em `~/.ssh/config` nem `git config`:
  ```bash
  export GIT_SSH_COMMAND="ssh -o IdentitiesOnly=yes -o IdentityAgent=none -i ~/.ssh/id_ed25519_github_personal"
  ssh -o IdentitiesOnly=yes -o IdentityAgent=none -i ~/.ssh/id_ed25519_github_personal -T git@github.com   # → Hi digilabtec!
  ```
- **Autor** = André A. Prado `<digilabtec.hd@gmail.com>` (definido pelo dono) (com acento desde 2026-12-22; commits
  anteriores saíram como "Andre A. Prado" ou "André Prado" e o `.mailmap` mostra todos com o nome certo; o
  histórico não é reescrito), passado no próprio comando:
  `git -c user.name="André A. Prado" -c user.email="digilabtec.hd@gmail.com" commit …`. A configuração global (e-mail
  do trabalho) não é alterada.
- **Mensagens de commit em inglês** (pedido do mantenedor do OpenPrinting, que lê este repositório).
- `gh` tem duas contas; para issue/PR no upstream a ativa precisa ser `digilabtec` (`gh auth status`).

## Red lines (nunca)

- Versionar `backups/`, `scans/`, `limpezas.log`, `.privacy-patterns`, `.venv/`, `.sane/`, `*.ps`/`*.pdf` gerados na
  raiz, `monitor/dist/`, `__pycache__/`, `.env*`, chaves, `.kiro/`.
- Número de série, MAC, IP de casa, SSID ou senha de Wi-Fi, IPv6 público, e-mail do trabalho, token.
- `push --force`, reescrita de histórico, `reset --hard`, `--no-verify` sem pedido explícito.
- Mudar a visibilidade do repositório: enquanto a issue OpenPrinting/libcupsfilters#467 estiver aberta ele fica público.

## Fluxo

### F0 — Estado
```bash
git status --short; git remote -v
timeout 30 git ls-remote --heads origin main || echo "NÃO MEDIDO: origin"
```

### F1 — Higiene
- `git status --short --ignored`: nada proibido rastreado; se houver, `git rm --cached`.
- Stage seletivo por caminho, nunca `git add -A` às cegas.

### F2 — Gate (tudo verde, senão não commita)
```bash
python3 scripts/docs-assert --secrets          # VERDE (inclui py_compile, selftest e dados pessoais)
```
Mudança no programa pede também o teste da janela na impressora real, ou registrar "janela não testada" na saída.
Mudança de empacotamento pede `makepkg` e o `.deb` instalados em contêiner limpo.

### F3 — Segredos no que vai subir
```bash
gitleaks git --pre-commit --redact --staged --no-banner     # sem achados (o hook global também roda)
git diff --cached --stat                                    # revisar caminho a caminho
```

### F4 — Commit
Conventional Commits em inglês, um commit por intenção: `feat(monitor): …`, `fix(monitor): …`,
`docs: …`, `feat(upstream): …`, `chore(skills): …`. Versão nova do programa = tag `vX.Y.Z` anotada, com a mesma
versão em `__init__.py`, `pyproject.toml`, `PKGBUILD` e `monitor/README.md` (o `docs-assert` confere).

### F5 — Publicação
```bash
git push origin main [vX.Y.Z]      # sem force
```

### F6 — Prova de publicação
```bash
git rev-parse --short=12 HEAD
git ls-remote origin refs/heads/main | cut -c1-12            # tem de bater com o HEAD
git log -n 5 --format='%h %an <%ae> %s'
git status --short                                           # só arquivos locais ignorados
```

### F7 — Fechamento
Seguir para `l4150-notion-sync` com o sha publicado.

## Saída esperada
Tabela: sha local, sha no `origin`, autor, resultado do gate (docs-assert, gitleaks) e o que ficou fora (com motivo).
