# Proposta de páginas de teste para o OpenPrinting (libcupsfilters)

Issue: https://github.com/OpenPrinting/libcupsfilters/issues/467

## Histórico

1. **v1 (`v1-extended/`)**: página estendida separada, enviada na issue em 2026-12-16.
2. **Resposta do mantenedor (Till Kamppeter)**: a página não pode trazer problema de
   propriedade intelectual e deve ser gerada por um programa que a desenha (como no PR #460).
   Ele prefere **juntar** com a página atual, incluindo as réguas, para ter uma página
   universal. 20 KB a mais não é problema, e daria para escolher as páginas no `./configure`.
3. **v2 (`v2-unified/`)**: caminho escolhido pelo dono.

## v2: o que tem em `v2-unified/`

| Arquivo | Conteúdo |
|---|---|
| `libcupsfilters-testpages.patch` | Patch completo sobre o master (`git apply`). |
| `default-testpage.ps` / `.pdf` | Página padrão unificada: tudo da página atual (#460) e os padrões da v1. |
| `mono-testpage.ps` / `.pdf` | Página nova para impressoras preto e branco (só DeviceGray). |
| `testprint-mono` | Banner que aponta para a página PB. |
| `before-a4.png` | Página atual do upstream, com réguas (antes). |
| `color-a4.png`, `color-letter.png` | Página unificada, com réguas e a linha longa do driver. |
| `mono-a4.png`, `mono-letter.png` | Página PB, idem. |
| `REPLY.md` | Rascunho da resposta na issue (não enviado). |

O patch muda 7 arquivos:

- `data/default-testpage.ps` e `.pdf`: página unificada. PDF de 11 KB para 22 KB.
- `data/mono-testpage.ps` e `.pdf`, `data/testprint-mono`: página PB, PDF de 13 KB.
- `Makefile.am`: instala os arquivos novos em `$(CUPS_DATADIR)/data`.
- `cupsfilters/bannertopdf.c`: corrige as linhas de informação que passavam da borda
  direita. Cada linha é medida (Courier = 0,6 em, glifo de fallback = 1 em) e, se passar
  da área imprimível menos 6 pt, é comprimida na horizontal com o operador `Tz` do PDF
  (mínimo de 40%). O número de linhas não muda.

## Como foi testado

- libcupsfilters do master (commit `92ebb09`) compilado com pdfio 1.6.7, em pasta
  temporária (o sistema tem 1.6.6). `--disable-mutool`, porque o mutool não está instalado.
- Renderização com o `bannertopdf` do master (`testfilters`), com réguas, em A4 e Letter,
  usando o nome real do driver da L4150 (84 caracteres na linha "Make and Model"):
  - antes da correção a linha terminaria em ~789 pt (calculado: 83,7 + 84 × 8,4), fora da página;
  - depois termina em 579,7 pt (A4) e 588,5 pt (Letter), 6 pt antes da borda imprimível.
- `make check`: 61 testes, 60 passam, 1 pulado (OCR). Igual antes e depois das mudanças.
  O `test-bannertopdf-unicode.sh` lê o `data/default-testpage.pdf` do código-fonte
  (conferido com `strace`), então ele testou a página unificada. A página PB não tem teste.
- `make install DESTDIR=...`: os arquivos novos vão para `usr/share/cups/data`.
- O patch aplica limpo num clone novo do master e gera PDFs idênticos.
- `gs -sDEVICE=inkcov` na página PB: 0% de C, M e Y.
- Impresso na L4150 (jobs 50 e 51).
- **Não testado**: papel com margens grandes (0,5 pol ou mais) e impressora laser.

## Em aberto

- Como escolher a página PB: hoje só o `testprint` é usado pelos diálogos de impressão.
  Opções a discutir com o mantenedor: o `bannertopdf` escolher o modelo pelo
  `ColorDevice`/`color-supported` da impressora, os diálogos oferecerem as duas, ou opções
  no `./configure`.
- Contar na resposta que o código foi escrito com ajuda de IA (decisão do dono).
- Licença do repositório `digilabtec/epson-l4150-toolkit`.
