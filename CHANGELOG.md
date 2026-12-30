# O que mudou

Cada versão publicada tem um trecho aqui. O GitHub Actions usa esse trecho na página da versão.

## 1.2.0 (2026-12-30)

- **`font-maker`: tamanho do desgaste.** Com `--worn-size`, as falhas da letra gasta ficam maiores e em menor número, e aparecem também em texto pequeno. Sem a opção, nada muda nas fontes que você já fez.

## 1.1.0 (2026-12-30)

- **Skill nova `typography`**, para jogos, sites e apps: sugere pares de fontes, compara desenhados lado a lado, monta os tamanhos e confere o arquivo da fonte.
- **117 famílias abertas medidas uma a uma:** acentos do português, licença, largura dos números, altura das letras e altura de linha para `Á` e `Ç` não encostarem na linha de cima.
- Para site: CSS, Tailwind, comandos para gerar WOFF2 e fonte reserva que não faz a página pular. Para jogo: tamanho mínimo em PC, TV e Steam Deck convertido para cada fonte, legenda, escala para Unity e Unreal e créditos das licenças.
- **Skill nova `font-maker`**, que cria fontes: de título, em pixel, da sua letra em uma foto, e completa acentos que faltam em fontes abertas. Traz receitas para terror, suspense, comédia, caricata, pós-apocalíptico e fliperama. Sai um TTF com todos os acentos do português e espaço ajustado entre as letras.
- **Endereço novo:** o repositório agora é `color-and-type`. O antigo continua redirecionando, e a pasta `.skill-cores/` dos projetos não muda.
- **Site com exemplos**, em `docs/`: troca de cores e fontes ao vivo e uma cena de jogo vista por quem é daltônico.
- `.skill-cores/config.toml` ganhou `[type]`. Quem já tem o arquivo não perde nada: a IA acrescenta a parte nova quando você aprovar uma fonte.
- Remover a instalação apaga o arquivo de escolhas quando ele está vazio, mesmo se foi criado por outra versão.

## 1.0.0 (2026-12-30)

- A skill `wada-palettes` virou quatro, com um objetivo cada: `color-palette` acha a combinação, `color-game` aplica no jogo, `color-site` no site ou app e `color-check` testa cores e imagens da tela.
- **Instalador** para Claude Code, OpenCode e Antigravity, em um comando. Atualiza, confere e remove.
- A paleta aprovada fica em `.skill-cores/config.toml`, e as skills partem dela.
- Arquivo único `color-palette.skill` para o app do Claude.
- 581 combinações dos volumes 1 e 2, com luz, sombra por material, contraste e simulação de daltonismo.
