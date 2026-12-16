# Proposta de página de teste estendida para o OpenPrinting (libcupsfilters)

## O que tem nesta pasta

| Arquivo | Para quê |
|---|---|
| `extended-testpage.ps` | Fonte da página, em PostScript, no padrão do upstream (licença Apache 2.0, sem marca, em inglês). |
| `extended-testpage.pdf` | PDF gerado com `ps2pdf12 extended-testpage.ps extended-testpage.pdf`. |
| `testprint-extended` | Arquivo banner que o CUPS imprime, apontando para o PDF acima. |
| `preview-a4.png`, `preview-letter.png` | Prévias com as informações do CUPS preenchidas pelo `bannertopdf`, para anexar na issue. |
| `ISSUE.md` | Rascunho da issue em inglês. |

## Como enviar

1. Revise o `ISSUE.md` e ajuste o que quiser.
2. Abra uma issue em https://github.com/OpenPrinting/libcupsfilters/issues/new com o
   título da primeira linha do `ISSUE.md` e o resto do texto no corpo.
3. Arraste `preview-a4.png` e `preview-letter.png` para o campo de texto, para anexar.
4. Espere a resposta dos mantenedores. Se aceitarem, o pull request leva:
   - `data/extended-testpage.ps` e `data/extended-testpage.pdf`;
   - `data/testprint-extended`;
   - as duas entradas no `Makefile.am`, junto de `default-testpage.*` e `testprint`.

Pelo `gh` (GitHub CLI), depois de revisar:

```bash
gh issue create -R OpenPrinting/libcupsfilters \
  --title "Proposal: optional extended test page with print-quality diagnostics" \
  --body-file <(tail -n +3 ISSUE.md)
```

O `gh` não anexa imagens. Adicione as prévias depois, pelo navegador.

## Diferenças em relação à página instalada neste PC

A página em `/usr/share/cups/data/l4150-testpage.pdf` (gerada por `../pagina_teste_cups.py`)
continua sendo a da L4150, com título e margens de 0,55 pol. A versão desta pasta é genérica:
- sem marca e em inglês;
- margem esquerda e inferior de 55 pt, livres para as réguas do `bannertopdf` do upstream;
- não usa a parte de baixo para a tabela numérica: no lugar há áreas sólidas grandes para
  ver faixas (banding);
- inclui degraus de cinza de 10%, como a página atual do upstream.

## Observação

Ao rodar o `bannertopdf` local direto, sem o CUPS, com `PageSize=Letter`, a página saiu com
595 × 792 pt em vez de 612 × 792 pt. A página padrão do CUPS sai igual, então não é coisa
deste modelo. Não investiguei se acontece também dentro do CUPS. Por isso deixei fora da issue.
