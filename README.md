# Racing Lagoon PT-BR • versão 0.9 (roteiro completo, em teste)

Tradução de fã para PS1 (SLPS-02038), feita sobre a tradução inglesa v1.1 de Hilltop e equipe. Veja [os créditos](CREDITOS.md).

**O roteiro do jogo está em português. A campanha ainda não foi jogada até o fim.** O teste foi do jogo novo até a largada da primeira corrida. Se algo travar ou sair errado mais adiante, anote a noite e o local e abra uma issue.

## Como jogar

1. Tenha a imagem **inglesa v1.1** (SHA-256 `a1e5c2bc12a9aec67164be8713d00fc8d3eccc40ddfe34cd9c97925f29acc989`). A japonesa precisa antes do patch inglês.
2. Aplique [Patches/Racing-Lagoon-PTBR.ppf](Patches/Racing-Lagoon-PTBR.ppf) a uma cópia dela com um aplicador de PPF3.
3. Abra pelo CUE. No DuckStation, desative *Culling Correction* do PGXP (recomendação do patch inglês).
4. Comece um jogo novo ou carregue pelo cartão de memória. Estados salvos (*save states*) de versões anteriores guardam fonte e falas antigas.

SHA-256 do BIN em português: `5b9678cfc52c94c05241beb33639e78d147c1df8f36772d4a34338f0ce036f88`

![Prólogo](Testes/prologo-0.9.png)

## O que está em português

- Roteiro das cenas: 7.439 textos distintos em 243 blocos (história, conversas, escolhas, tutoriais, avisos de corrida e prêmios).
- Mensagens do sistema, rótulos de categorias e de resultados, menus gráficos das oficinas.
- Legendas da abertura e do vídeo de demonstração.
- Letras acentuadas próprias, com o espaçamento corrigido.

## O que continua em inglês ou japonês

- Imagens com texto: menu do título (*New GAME / Continue*), tela de nome (*END / BACK / INPUT*), aviso inicial, cartões de capítulo, apresentação das corridas, painel de corrida e a lateral *Option WINDOW*.
- Demais vídeos: não foram revisados.
- Menus de depuração e sobras em japonês que o jogo normal não mostra.
- Alguns rótulos curtos do sistema estão sem acento.

A tradução partiu do inglês, fala por fala, sem ver cada cena na tela. Pode haver frases fora de tom ou de contexto.

## Corrigir um texto

Abra `Editor.bat` (Python 3.11+). Ele mostra o inglês, lido da sua imagem, ao lado do português. Depois de salvar, recompile:

1. Coloque a base em `ROM/Racing Lagoon (English v1.1).bin`, com o CUE de mesmo nome.
2. `python -m pip install Pillow` (Windows com Arial Bold).
3. `python Ferramentas/compilar.py`
4. `python Ferramentas/verificar.py`

O compilador quebra as linhas sozinho e recusa a geração se uma cena não couber no disco. Avisos de leiaute ficam em `Edicoes/avisos-leiaute.txt`. **Linha longa demais trava o jogo**: não aumente os limites de `LETRAS` em `Ferramentas/roteiro.py` sem testar.

## Arquivos

- `Textos/roteiro.json`: português, identificado por um resumo (hash) do original. O roteiro inglês não é distribuído.
- `Textos/rotulos.json`: primeiras linhas de caixa (títulos de menu e nomes).
- `Textos/blocos.json`: posições das cenas no `EVENT.BIN`.
- `Textos/sistema.json`, `categorias.json`, `resultado.json`, `graficos.json`, `legendas.json`, `demonstracao.json`, `avulsos.json`.

O repositório não contém ROM, imagem de disco nem o roteiro original.
