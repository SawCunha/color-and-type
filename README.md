# Cores e tipografia para jogos, sites e apps

Seis skills para o seu agente de código escolher, testar e criar cores e fontes. Funcionam com Claude Code, OpenCode e Antigravity. Você pede em português comum; elas mostram opções, medem e entregam os arquivos.

**[Veja funcionando no site](https://sawcunha.github.io/color-and-type/)**, feito com as próprias skills, inclusive a fonte dos títulos.

[![Página de exemplos, com o título sobre azul claro e as cores da combinação em faixas](docs/img/site.png)](https://sawcunha.github.io/color-and-type/)

**Ir direto para:** [instalar](#1-instalar) · [as skills](#2-as-6-skills) · [exemplos](#3-exemplos) · [criar uma fonte](#4-criar-uma-fonte) · [escolhas do projeto](#5-as-escolhas-ficam-no-projeto) · [detalhes](#6-detalhes-da-instalação) · [limites](#8-limites)

## 1. Instalar

Abra o terminal **na pasta do projeto** e rode:

**Linux e macOS**

```bash
curl -fsSL https://github.com/SawCunha/color-and-type/releases/latest/download/install.sh | sh
```

**Windows (PowerShell)**

```powershell
irm https://github.com/SawCunha/color-and-type/releases/latest/download/install.ps1 | iex
```

Ele cuida do uv e do Python, acha a raiz do projeto, pergunta para quais agentes instalar e copia as skills. Baixa sempre a **última versão publicada**. Para atualizar, rode de novo.

Depois, abra o agente na mesma pasta e diga: *"Que cores e fontes combinam com este projeto? Mostra 3 opções de cada."*

## 2. As 6 skills

O agente escolhe sozinho a skill certa. Você também pode chamar pelo nome, como `/color-palette`.

| Skill | Para | Peça, por exemplo |
|---|---|---|
| `color-palette` | Achar a combinação, entre as 581 dos livros de Sanzo Wada, por clima, cor, estação ou tema | "Quero uma paleta calma que combine com #6b2d5c" |
| `color-game` | Dar um papel a cada cor no jogo, com luz, sombra e arquivos para Unity, Unreal, Krita e Aseprite | "Aplica a 194 no jogo, em cena noturna" |
| `color-site` | Montar o tema claro e o escuro, em CSS e Tailwind, com o contraste conferido | "Faz o tema escuro com a cor da minha marca" |
| `color-check` | Testar cores que já existem ou uma imagem da tela, incluindo daltonismo | "Dá para distinguir o inimigo da sucata nesta imagem?" |
| `typography` | Escolher entre 117 fontes abertas, montar tamanhos e legendas, conferir acento e licença | "Que fonte usar no jogo? Vai rodar no Steam Deck" |
| `font-maker` | Criar uma fonte de título, em pixel ou da sua letra, e completar acentos que faltam | "Cria uma fonte gasta e pesada para o título" |

```mermaid
flowchart LR
    P["color-palette<br>escolhe as cores"] --> G["color-game<br>aplica no jogo"]
    P --> S["color-site<br>aplica no site ou app"]
    F["font-maker<br>cria uma fonte"] --> T["typography<br>escolhe e mede as fontes"]
    T --> G
    T --> S
    G --> C["color-check<br>testa na tela de verdade"]
    S --> C
```

As instruções e os nomes estão em inglês, no padrão da Anthropic, mas as skills respondem no seu idioma.

## 3. Exemplos

A mesma cena, vista por quem tem deuteranopia. À esquerda, verde, vermelho e amarelo escolhidos no chute: jogador, inimigos e sucata viram a mesma cor. À direita, a combinação 194.

| No chute | Combinação 194 |
|---|---|
| ![Todos os carros e a sucata em tons de amarelo escuro](docs/img/chute.png) | ![Carro do jogador azul, inimigos amarelos e sucata branca](docs/img/194.png) |

Outros exemplos do que é conferido:

- **O til.** A Orbitron tem o `ã`, mas o desenho parece `à`: "não" vira "nào".
- **O acento na maiúscula.** Em título apertado, o `Ç` de uma linha bate no `Á` da linha de baixo. A altura de linha é calculada para cada fonte.
- **O número que muda.** Se os algarismos têm larguras diferentes, o contador treme. A lista diz quais fontes não têm esse problema.
- **O tamanho no jogo.** O mínimo de TV, PC e Steam Deck é convertido para cada fonte, porque 24 px de uma não é igual a 24 px de outra.

### Apps que já usaram

As cores destes apps foram conferidas com a skill, e as mudanças entraram nas versões de 30/12/2026. O número é a distância entre as duas cores mais parecidas, no pior tipo de visão. Abaixo de 12, o par precisa também de texto ou forma.

| App | O que mudou | Antes | Depois |
|---|---|---|---|
| [Cuidado Todo Dia](https://cuidadotododia.sawcunhaos.com.br) | Selos de gravidade com degraus maiores, e turnos do dia com a combinação 294 | 8 | 15 |
| [Riscaí](https://riscai.sawcunhaos.com.br/) | No escuro, "Subiu" mais longe da cor de erro | 4 | 9 |
| [Fucim](https://fucim.sawcunhaos.com.br) | No escuro, cada bicho com um tom próprio | 4 | 6 |

## 4. Criar uma fonte

Terror, suspense, comédia, caricata, pós-apocalíptico, fliperama, pixel art ou o que o seu jogo pedir. Todas estas saíram da `font-maker`:

![Oito fontes criadas pela font-maker, uma para cada gênero, cada uma com a frase que a pediu](docs/img/fontes.png)

| Você tem | Peça |
|---|---|
| Uma ideia de título | "Cria uma fonte de terror, escorrendo, para o título do meu jogo" |
| Um jogo em pixel art | "Cria uma fonte em pixel para o meu jogo" |
| A sua letra, no papel ou no tablet | "Quero transformar a minha letra em fonte" |
| Uma fonte aberta sem o `ã` | "Completa os acentos desta fonte" |

### Como ela é feita

![As seis etapas: esqueleto, espessura, contorno, gotas, acento e espaço](docs/img/processo.png)

Você descreve a ideia. A IA escolhe o ponto de partida pelo gênero, muda as letras do título, olha o resultado desenhado e corrige antes de entregar. Não há IA geradora de imagem: a fonte é desenhada por cálculo, e o mesmo comando sempre dá a mesma fonte.

Sai um arquivo TTF com todos os acentos do português, o espaço entre as letras ajustado e uma página de prova. A fonte criada é sua: você decide se guarda os direitos ou se libera com licença aberta.

Serve para título, placar e texto curto. Para texto longo, use uma fonte pronta, que a `typography` ajuda a escolher.

## 5. As escolhas ficam no projeto

O instalador cria `.skill-cores/config.toml`, vazio. Quando você aprova uma paleta ou uma fonte, a IA anota ali, e a próxima conversa parte dela:

```toml
[palette]
tone = "vivid"   # "print" (suave, perto do livro) ou "vivid" (saturado, só volume 1)
game = "194"     # combinação do jogo
site = "v2-15"   # combinação do site ou app
brand = ""       # cor da marca que não pode mudar

[type]
title = "Sucata"
text = "Barlow"
numbers = ""     # só se os números usarem outra
```

## 6. Detalhes da instalação

| Agente | `--para` | Skills | Instruções |
|---|---|---|---|
| Claude Code | `claude` | `.claude/skills/` | `CLAUDE.md` |
| OpenCode | `opencode` | `.agents/skills/` | `AGENTS.md` |
| Antigravity | `agy` | `.agents/skills/` | `AGENTS.md` |

No `CLAUDE.md` e no `AGENTS.md` entra só um bloco marcado. No `.gitignore`, duas linhas. O resto do projeto não muda.

Sem opções, ele pergunta. Para já dizer tudo, ponha as opções no fim:

```bash
curl -fsSL https://github.com/SawCunha/color-and-type/releases/latest/download/install.sh | sh -s -- --para claude,agy
```

```powershell
& ([scriptblock]::Create((irm https://github.com/SawCunha/color-and-type/releases/latest/download/install.ps1))) --para claude,agy
```

| Opção | Faz |
|---|---|
| `PASTA` | Instala exatamente nessa pasta, e não na raiz do projeto atual |
| `--para claude,opencode,agy` | Escolhe os agentes. `todos` também vale |
| `--simular` | Mostra o que faria, sem mudar nada |
| `--conferir` | Diz se está tudo certo, sem mudar nada |
| `--remover` | Desfaz a instalação. O que você gerou e as escolhas ficam |
| `--sim` | Não pergunta nada |

Skill que você editou vai para `.skill-cores/previous/`, nunca é apagada. Para outra versão publicada, defina `SKILL_CORES_VERSAO=v1.0.0`.

**Outros jeitos de instalar:**

- **App do Claude** (web, celular ou computador): baixe [`color-palette.skill`](https://github.com/SawCunha/color-and-type/releases/latest/download/color-palette.skill), que traz as quatro de cores em uma, [`typography.skill`](https://github.com/SawCunha/color-and-type/releases/latest/download/typography.skill) e [`font-maker.skill`](https://github.com/SawCunha/color-and-type/releases/latest/download/font-maker.skill). Se você tem a `wada-palettes` antiga ali, apague-a.
- **Plugin do Claude Code**, para todos os projetos: `/plugin install color --marketplace SawCunha/color-and-type`. Lê o repositório, não a versão publicada. Escolha o plugin ou o instalador, não os dois.
- **`npx skills`**: `npx skills add SawCunha/color-and-type -a claude-code -a opencode -a antigravity`

As quatro de cores usam o mesmo script, que fica na `color-palette`, então instale-as juntas. A `typography` e a `font-maker` funcionam sozinhas.

**Junto com as [skills de jogo](https://github.com/SawCunha/game-production-skills):** a partir da 1.4.1, o instalador delas já traz as de cores. Para ter também a `typography` e a `font-maker`, rode o instalador daqui.

## 7. Usar os scripts direto

```bash
S=.claude/skills      # ou .agents/skills

# Cores
uv run $S/color-palette/scripts/wada.py search --mode game --mood sombrio --limit 5
uv run $S/color-palette/scripts/wada.py build 194 --mode game --light night --lang pt --out paleta-194
uv run $S/color-palette/scripts/wada.py build 170 --mode site --brand "#6b2d5c" --lang pt --out paleta-170

# Fontes
uv run $S/typography/scripts/typo.py pairs --mode game --mood industrial
uv run $S/typography/scripts/typo.py compare "Black Ops One + Barlow" "Staatliches + Public Sans" --out opcoes --download
uv run $S/typography/scripts/typo.py build --title "Black Ops One" --text Barlow --mode game --platform pc,deck --out fontes --download
uv run $S/typography/scripts/typo.py check MinhaFonte.ttf --for game

# Criar
uv run $S/font-maker/scripts/fontmaker.py strokes --name "Sucata" --author "Seu nome" --weight 170 --stencil --worn 5 --out fonte-sucata
uv run $S/font-maker/scripts/fontmaker.py template --out folha.png
uv run $S/font-maker/scripts/fontmaker.py trace foto.jpg --name "Minha Letra" --author "Seu nome" --out minha-letra
```

Cada um explica as opções com `--help`. Os de cores e de tipografia não precisam de nenhuma biblioteca. O de criar fontes baixa quatro na primeira vez, pelo uv.

## 8. Limites

- Os arquivos para Unity, Unreal, Krita e Aseprite são gerados e conferidos no formato, mas **não** foram abertos dentro desses programas.
- O teste de daltonismo é um cálculo, não um teste com pessoas.
- O clima das cores é calculado, e o das fontes é leitura nossa. O Wada não classificou as combinações assim. Par de fontes é gosto: veja desenhado antes de decidir.
- O volume 2 só existe no tom suave.
- As fontes prontas não vêm junto: o `--download` busca no repositório do Google Fonts, com a licença. Em fonte paga, quem decide é o contrato.
- A `font-maker` faz um peso só, sem itálico verdadeiro, em letras latinas. A leitura da foto da sua letra foi testada com uma foto simulada.
- A 1.0.0 foi publicada sem esperar o teste do instalador no macOS. Ele também não foi testado dentro do OpenCode nem do Antigravity.

## 9. Mudar uma skill

Edite em `skills/NOME/`, em inglês. Para experimentar antes de publicar, rode do clone:

```bash
SKILL_CORES_VERSAO=local sh install.sh ~/projetos/meu-projeto
uv run package.py && uv run test_skills.py && uv run test_installer.py
```

**Site:** fica em `docs/`. Edite `tools/site.html` e rode `python3 tools/site.py`, que refaz as cores, os tamanhos e os números com os scripts. `tools/fonts.py` refaz a lista de fontes medidas.

**Publicar:** aumente o número em `VERSION`, escreva o que mudou no `CHANGELOG.md` em `## 1.2.0 (data)` e envie para a `main`. O GitHub Actions testa no Windows e no Linux, gera os pacotes e publica a versão. Se um desses testes falha, nada é publicado. O macOS é testado à parte e não segura a publicação.

## Créditos

- **Cores:** as combinações são de Sanzo Wada. Os dados digitais vêm de projetos abertos com licença MIT: [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations), [a-dictionary-of-color-combinations](https://github.com/Asia-Dev-Team/a-dictionary-of-color-combinations) e [sanzo-color](https://github.com/wassilyevich/sanzo-color). Licenças e estudos em [`sources.md`](skills/color-palette/references/sources.md).
- **Fontes:** nomes e licenças vêm do [google/fonts](https://github.com/google/fonts); as medidas foram feitas aqui. O projeto não é ligado ao Google, e cada fonte tem a própria licença. Estudos em [`sources.md`](skills/typography/references/sources.md).
- **Calafrio, Penumbra, Gargalhada, Narigudo, Sucata, Letreiro, Blocos e Faixa** foram criadas pela `font-maker` e estão em [`docs/fonts`](docs/fonts), com licença aberta (OFL).
