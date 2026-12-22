# Proposta de páginas de teste para o OpenPrinting (libcupsfilters)

Issue: https://github.com/OpenPrinting/libcupsfilters/issues/467

## Histórico

1. **v1 (`v1-extended/`)**: página estendida separada, enviada na issue em 2026-12-16.
2. **Resposta do mantenedor (Till Kamppeter)**: a página não pode trazer problema de
   propriedade intelectual e deve ser gerada por um programa que a desenha (como no PR #460).
   Ele prefere **juntar** com a página atual, incluindo as réguas, para ter uma página
   universal. 20 KB a mais não é problema, e daria para escolher as páginas no `./configure`.
3. **v2 (`v2-unified/`)**: caminho escolhido pelo dono, publicado na issue em 2026-12-16.
4. **Decisão do mantenedor (2026-12-17)**: enviar sempre a página colorida (os filtros e o
   firmware fazem a conversão para cinza); a página PB fica instalada só para testes
   avançados; a correção do `bannertopdf` e as páginas novas vão em **dois PRs separados**.
5. **PRs abertos em 2026-12-21** (em inglês, `Signed-off-by` e `Assisted-by`, aviso de uso de IA):
   - [#543](https://github.com/OpenPrinting/libcupsfilters/pull/543): correção do `bannertopdf`
     (linhas largas com `Tz`) e `test-bannertopdf-long-line.sh`, que falha sem a correção.
   - [#544](https://github.com/OpenPrinting/libcupsfilters/pull/544): página colorida estendida,
     página PB e `test-bannertopdf-testpages.sh`.
   Os PRs saem do fork `digilabtec/libcupsfilters` (ramos `fix-bannertopdf` e `new-test-pages`).

6. **2026-12-21**: #543 **mesclado** pelo Till. No #544 ele pediu para tirar o `Makefile.am` e o programa de
   teste (testes gerados por IA para cada correção deixariam o CI impossível de manter); o PR ficou só com os
   arquivos de dados, e o revisor Dhirenderchoudhary aprovou.
7. **2026-12-22**: o Till pediu que a página PB seja instalada: voltaram só as 3 linhas de instalação no
   `Makefile.am` (`make check`: 84 testes, 83 passam, 1 pulado, 0 falhas; o `make distcheck` tem as mesmas
   44 falhas do master sem mudança). Depois ele perguntou onde está descrito como as páginas foram feitas e
   como reproduzi-las: seção "TEST PAGES" nova no `README.md` do libcupsfilters, em commit separado.
8. **2026-12-22**: aberta a discussão [#553](https://github.com/OpenPrinting/libcupsfilters/discussions/553)
   perguntando se o Tinteiro Monitor faz sentido no ecossistema e onde alocá-lo. Sem resposta ainda.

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
| `REPLY.md` | Texto da resposta publicada na issue em 2026-12-16. |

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
- `make check` no master de 2026-12-21 (`c08aae1`) mais cada PR, com `mutool` e pdfio 1.7.0 (prefixo local):
  81 testes, 79 passam, 1 pulado e 1 falha, em cada ramo. A falha é `test-ghostscript-adobe-reader-ps.sh`,
  que também falha no master sem as mudanças (Ghostscript do sistema).
- `test-bannertopdf-long-line.sh` falha sem a correção do `bannertopdf.c` e passa com ela (medido nos dois estados).
- `test-bannertopdf-testpages.sh`: as duas páginas passam pelo `bannertopdf` e dão 1 página; o template PB tem
  C = M = Y = 0 e o colorido usa os três. O banner inteiro **não** é sem cor: o `bannertopdf` desenha o texto e as
  réguas em preto RGB (`0 0 0 rg`). Isso foi dito ao mantenedor e não foi alterado.
- Os PDFs versionados renderizam igual ao que o `ps2pdf12` gera dos `.ps`.
- `make install DESTDIR=...`: os arquivos novos vão para `usr/share/cups/data`.
- O patch aplica limpo num clone novo do master e gera PDFs idênticos.
- `gs -sDEVICE=inkcov` na página PB: 0% de C, M e Y.
- Impresso na L4150 (jobs 50 e 51).
- **Não testado**: papel com margens grandes (0,5 pol ou mais) e impressora laser.

## Em aberto

- #544: aprovado pelo revisor; esperando o Till avaliar o README "TEST PAGES" (enviado em 2026-12-22) e
  mesclar.
- Discussão #553: esperando a resposta sobre onde alocar o Tinteiro Monitor.
- Pergunta feita ao mantenedor: trocar o preto RGB do `bannertopdf` por `0 g` (cinza) para o banner PB sair
  sem tinta colorida em todo driver. Não foi feito, para não aumentar o escopo.
- Responder em inglês ao que for pedido, mantendo o autor `André A. Prado`.
