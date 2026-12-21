# Racing Lagoon PT-BR • protótipo 0.1

Tradução parcial para PS1, SLPS-02038. A base desta compilação é a tradução inglesa v1.1 de Hilltop e equipe. Veja [os créditos completos](CREDITOS.md).

Abra Edicoes/Racing-Lagoon-PTBR.cue. No DuckStation, o README inglês recomenda desativar Culling Correction em PGXP para evitar travamentos.

## Cobertura

97 mensagens de ajuda, opções e gerenciamento de dados em SYSTEM.BIN e 14 textos da pista do Spencer em EVENT.BIN. A maior parte do jogo permanece em inglês. Fonte sem acentos nesta etapa.

No PCSX ReARMed, testamos o início de um novo jogo até a escolha de slot, a troca de slot e o aviso de cartão ausente. Faltam validar gravação, escolhas, eventos e campanha.

![Novo jogo](Testes/rpt5.png)
![Cartão ausente](Testes/rpt8.png)

## Compilação

Execute python Ferramentas/compilar.py com Python 3.11+ na raiz. O script confere a base inglesa pelo SHA-256, lê Textos e substitui somente as saídas em Edicoes. Barras verticais indicam quebras de linha. O compilador atual acrescenta Sim e Nao às perguntas de sistema. Os comprimentos são fixos. As duas imagens originais permanecem em ROM.

SHA-256 da versão japonesa para comparação futura — 3c475793e4090967d345d0763bb9c0eef0237c41dfb9f36bf33823c301d7036e
