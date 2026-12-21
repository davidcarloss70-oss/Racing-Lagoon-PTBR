# Racing Lagoon PT-BR • prévia 0.2

Tradução parcial para PS1, SLPS-02038. A base desta compilação é a tradução inglesa v1.1 de Hilltop e equipe. Veja [os créditos completos](CREDITOS.md).

Abra Edicoes/Racing-Lagoon-PTBR.cue. No DuckStation, o README inglês recomenda desativar Culling Correction em PGXP para evitar travamentos.

## Patch incremental

Aplique [o PPF3](Patches/Racing-Lagoon-PTBR.ppf) a uma cópia da imagem inglesa v1.1. A versão japonesa precisa primeiro da tradução de Hilltop e equipe.

SHA-256 da base inglesa — a1e5c2bc12a9aec67164be8713d00fc8d3eccc40ddfe34cd9c97925f29acc989

SHA-256 do BIN PT-BR — ca2bedebefe7edbea854d5736c276ddbf99814df78b881f67ec9a537cec8df76

## Cobertura

97 mensagens de ajuda, opções e gerenciamento de dados em SYSTEM.BIN e 46 trechos da pista do Spencer e diálogos em EVENT.BIN, além de 29 rótulos de categorias e pistas. A maior parte do jogo permanece em inglês. A fonte foi adaptada em três bancos. Conferimos o til de cartão no emulador. A largura das letras, os diálogos e as categorias ainda precisam de testes em contexto. Os títulos gráficos dos menus permanecem em inglês.

No PCSX ReARMed, testamos o início de um novo jogo até a escolha de slot, a troca de slot e o aviso de cartão ausente. Faltam validar gravação, escolhas, eventos e campanha.

![Novo jogo](Testes/rpt10.png)
![Cartão ausente](Testes/rpt11.png)

## Compilação

Execute python Ferramentas/compilar.py com Python 3.11+ na raiz. O script confere a base inglesa pelo SHA-256, lê Textos e substitui as saídas em Edicoes e Patches. Barras verticais indicam quebras de linha. O compilador atual acrescenta Sim e Nao às perguntas de sistema. Os comprimentos são fixos. As duas imagens originais permanecem em ROM.

SHA-256 da versão japonesa para comparação futura — 3c475793e4090967d345d0763bb9c0eef0237c41dfb9f36bf33823c301d7036e
