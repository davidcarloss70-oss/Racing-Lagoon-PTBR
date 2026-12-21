# Racing Lagoon PT-BR • prévia 0.4

Tradução parcial para PS1, SLPS-02038. A base desta compilação é a tradução inglesa v1.1 de Hilltop e equipe. Veja [os créditos completos](CREDITOS.md).

Abra Edicoes/Racing-Lagoon-PTBR.cue. No DuckStation, o README inglês recomenda desativar Culling Correction em PGXP para evitar travamentos.

## Patch incremental

Aplique [o PPF3](Patches/Racing-Lagoon-PTBR.ppf) a uma cópia da imagem inglesa v1.1. A versão japonesa precisa primeiro da tradução de Hilltop e equipe.

SHA-256 da base inglesa — a1e5c2bc12a9aec67164be8713d00fc8d3eccc40ddfe34cd9c97925f29acc989

SHA-256 do BIN PT-BR — 801cce2c129448dc329d74f1c933a7caf771b6228f5e04e94fe8ac0e9d19565f

## Cobertura da prévia 0.4

O catálogo contém 279 trechos de campanha, 46 registros de eventos, 98 mensagens de sistema e 128 rótulos. Há falas repetidas. A contagem não mede o percentual da campanha.

- A abertura recebeu seis legendas em português em 592 quadros. A faixa escura cobre o texto inglês e parte do cenário. Há inscrições japonesas na imagem e os outros vídeos ainda precisam de revisão.
- Ampliamos as conversas do prólogo, as cenas em Yokohama, o manual de pilotagem e as explicações sobre recompensas.
- Adaptamos 38 recursos gráficos nos arquivos DATA e SYSTEM. No teste, a tela inicial ainda mostrou “Push START button” e a lateral de opções mostrou “Option WINDOW”. Outras cópias desses gráficos continuam pendentes.
- No PCSX ReARMed testamos o início sem cartão, as legendas da abertura e as conversas antes da primeira corrida, inclusive a explicação de Kenzo sobre as peças. Falta testar a campanha inteira, o cartão e os demais caminhos.

Abra o CUE desde o início. Um estado anterior pode manter falas e gráficos antigos na memória.

![Abertura](Testes/vidfinal.png) ![Fim da abertura](Testes/v04.png)

![Makoto](Testes/fresh04.png) ![Kenzo](Testes/pr11.png)

## Compilação

Use Python 3.11 ou superior no Windows com Arial Bold instalada. Para recompilar, instale Pillow com `python -m pip install Pillow`. Aplique o PPF diretamente se quiser jogar sem recompilar.

1. Mantenha a base em `ROM/Racing Lagoon (English v1.1).bin` e o CUE de mesmo nome.
2. Execute `python Ferramentas/compilar.py`. O script valida a base e substitui as saídas em Edicoes e Patches. A fonte instalada pode afetar o resultado gráfico.
3. Execute `python Ferramentas/verificar.py` para comparar o disco com o PPF e verificar os quadros e os 930 setores de áudio da abertura.

Os JSON em Textos usam UTF-8. A barra vertical indica quebra de linha nos diálogos. Os comprimentos são fixos. O arquivo legendas.json usa quadro inicial, quadro final, coordenada vertical, altura e texto. A faixa deve respeitar a grade de 16 pixels do vídeo.

SHA-256 da versão japonesa para comparação futura — 3c475793e4090967d345d0763bb9c0eef0237c41dfb9f36bf33823c301d7036e
