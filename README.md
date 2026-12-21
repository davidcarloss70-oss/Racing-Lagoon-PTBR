# Racing Lagoon PT-BR • prévia 0.3

Tradução parcial para PS1, SLPS-02038. A base desta compilação é a tradução inglesa v1.1 de Hilltop e equipe. Veja [os créditos completos](CREDITOS.md).

Abra Edicoes/Racing-Lagoon-PTBR.cue. No DuckStation, o README inglês recomenda desativar Culling Correction em PGXP para evitar travamentos.

## Patch incremental

Aplique [o PPF3](Patches/Racing-Lagoon-PTBR.ppf) a uma cópia da imagem inglesa v1.1. A versão japonesa precisa primeiro da tradução de Hilltop e equipe.

SHA-256 da base inglesa — a1e5c2bc12a9aec67164be8713d00fc8d3eccc40ddfe34cd9c97925f29acc989

SHA-256 do BIN PT-BR — 0939fa4e0e28f4979a0a42cafe695e9479c6b526e5ca367848f98c070da7b98d

## Cobertura

A prévia inclui 98 mensagens de sistema, 128 rótulos de menu, categorias e pistas, 46 registros de eventos e 156 trechos de campanha. Há repetições entre cenas. Essa contagem não representa um percentual da história.

No PCSX ReARMed conferimos opções, som, criação de jogo sem cartão, identificação do piloto e diálogos do prólogo com Makoto, Akira e Kenzo. A campanha completa e a gravação em cartão ainda precisam de testes. Boa parte das falas, vídeos, títulos gráficos, barras laterais e comandos desenhados permanece em inglês. A fonte dos menus gráficos ainda não apresenta todos os acentos.

![Opções](Testes/op03.png)

![Prólogo](Testes/intro03.png) ![Kenzo](Testes/k1.png)

![Identificação](Testes/profile03.png)

## Compilação

Execute python Ferramentas/compilar.py com Python 3.11+ na raiz. O script confere a base inglesa pelo SHA-256, lê Textos e substitui as saídas em Edicoes e Patches. Barras verticais indicam quebras de linha. O compilador atual acrescenta Sim e Nao às perguntas de sistema. Os comprimentos são fixos. As duas imagens originais permanecem em ROM.

SHA-256 da versão japonesa para comparação futura — 3c475793e4090967d345d0763bb9c0eef0237c41dfb9f36bf33823c301d7036e
