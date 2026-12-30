# Skills de cores para jogos, sites e apps

São 4 skills que escolhem, aplicam e testam cores. As paletas vêm das 581 combinações dos dois livros do Sanzo Wada, *A Dictionary of Color Combinations*. O livro diz quais cores ficam bem juntas; as skills resolvem o resto: qual é a do inimigo, se o texto do botão dá para ler e se um daltônico distingue.

Você pede em português comum. As instruções e os nomes das skills estão em inglês, no padrão da Anthropic, mas elas respondem no seu idioma.

## 1. Instalar

Funciona com **Claude Code**, **OpenCode** e **Antigravity** (`agy`). Abra o terminal **na pasta do projeto** e rode:

**Linux e macOS**

```bash
curl -fsSL https://github.com/SawCunha/skill-cores/releases/latest/download/install.sh | sh
```

**Windows (PowerShell)**

```powershell
irm https://github.com/SawCunha/skill-cores/releases/latest/download/install.ps1 | iex
```

Ele cuida do uv e do Python, acha a raiz do projeto, pergunta para quais agentes instalar e copia as skills. Baixa sempre a **última versão publicada**, nunca o que está no repositório.

Depois, abra o agente na pasta do projeto e diga: *"Que cores combinam com este projeto? Mostra 3 opções."*

## 2. As 4 skills

| Skill | Para | Peça, por exemplo |
|---|---|---|
| `color-palette` | Achar a combinação, por clima, cor, estação ou tema, e folhear os livros | "Quero uma paleta calma que combine com #6b2d5c" |
| `color-game` | Dar um papel a cada cor no jogo, com luz, sombra e arquivos para Unity, Unreal, Krita e Aseprite | "Aplica a 194 no jogo, em cena noturna" |
| `color-site` | Montar o tema claro e o escuro, em CSS e Tailwind, com o contraste conferido | "Faz o tema escuro com a cor da minha marca" |
| `color-check` | Testar cores que já existem ou uma imagem da tela, incluindo daltonismo | "Dá para distinguir o inimigo da sucata nesta imagem?" |

```mermaid
flowchart LR
    P["color-palette<br>escolhe a combinação"] --> G["color-game<br>aplica no jogo"]
    P --> S["color-site<br>aplica no site ou app"]
    G --> C["color-check<br>testa na tela de verdade"]
    S --> C
```

As quatro usam o mesmo script e os mesmos dados, que ficam na `color-palette`. Por isso, instale sempre as quatro juntas.

**Junto com as [skills de jogo](https://github.com/SawCunha/skills-jogo):** os dois instaladores convivem no mesmo projeto. A direção de arte continua com a `art-direction-2d`; estas só fornecem as cores.

## 3. A paleta do projeto

O instalador cria `.skill-cores/config.toml`, vazio. Quando você aprova uma paleta, a IA anota ali, e a próxima conversa parte dela em vez de escolher de novo:

```toml
[palette]
tone = "vivid"   # "print" (suave, perto do livro) ou "vivid" (saturado, só volume 1)
game = "194"     # combinação do jogo
site = "v2-15"   # combinação do site ou app
brand = ""       # cor da marca que não pode mudar
```

## 4. Detalhes da instalação

| Agente | `--para` | Skills | Instruções |
|---|---|---|---|
| Claude Code | `claude` | `.claude/skills/` | `CLAUDE.md` |
| OpenCode | `opencode` | `.agents/skills/` | `AGENTS.md` |
| Antigravity | `agy` | `.agents/skills/` | `AGENTS.md` |

No `CLAUDE.md` e no `AGENTS.md` entra só um bloco marcado. No `.gitignore`, duas linhas. O resto do projeto não muda.

### Opções

Sem opções, ele pergunta. Para já dizer tudo, ponha as opções no fim:

```bash
curl -fsSL https://github.com/SawCunha/skill-cores/releases/latest/download/install.sh | sh -s -- --para claude,agy
```

```powershell
& ([scriptblock]::Create((irm https://github.com/SawCunha/skill-cores/releases/latest/download/install.ps1))) --para claude,agy
```

| Opção | Faz |
|---|---|
| `PASTA` | Instala exatamente nessa pasta, e não na raiz do projeto atual |
| `--para claude,opencode,agy` | Escolhe os agentes. `todos` também vale |
| `--simular` | Mostra o que faria, sem mudar nada |
| `--conferir` | Diz se está tudo certo, sem mudar nada |
| `--remover` | Desfaz a instalação. As paletas geradas e as escolhas ficam |
| `--sim` | Não pergunta nada |

**Atualizar** é rodar o mesmo comando de novo. Skill que você editou vai para `.skill-cores/previous/`, nunca é apagada. Para outra versão publicada, defina `SKILL_CORES_VERSAO=v1.0.0`.

### Outros jeitos

- **App do Claude** (web, celular ou computador): baixe [`color-palette.skill`](https://github.com/SawCunha/skill-cores/releases/latest/download/color-palette.skill), que traz as quatro em uma. Se você tem a `wada-palettes` antiga ali, apague-a: o nome mudou e as duas ficariam juntas.
- **Plugin do Claude Code**, para todos os projetos: `/plugin install color --marketplace SawCunha/skill-cores`. Lê o repositório, não a versão publicada. Escolha o plugin ou o instalador, não os dois.
- **`npx skills`**: `npx skills add SawCunha/skill-cores -a claude-code -a opencode -a antigravity`

## 5. Usar o script direto

Não precisa de nenhuma biblioteca. Com o conjunto instalado:

```bash
W=.claude/skills/color-palette/scripts/wada.py      # ou .agents/skills/...
uv run $W search --mode game --mood sombrio --limit 5
uv run $W build 194 --mode game --light night --lang pt --out paleta-194
uv run $W build 170 --mode site --brand "#6b2d5c" --lang pt --out paleta-170
uv run $W catalog --volume 2 --lang pt --out volume2.html
uv run $W --help
```

## 6. Limites

- Os arquivos para Unity, Unreal, Krita e Aseprite são gerados e conferidos no formato, mas **não** foram abertos dentro desses programas.
- O teste de daltonismo é um cálculo, não um teste com pessoas.
- Os climas ("calmo", "sombrio") são calculados pelas cores. O Wada não classificou as combinações assim.
- A 1.0.0 foi publicada sem esperar o teste do instalador no macOS.
- O volume 2 só existe no tom suave.
- O instalador não foi testado dentro do OpenCode nem do Antigravity: segue as pastas usadas pelas skills de jogo.

## 7. Mudar uma skill

Edite em `skills/NOME/`, em inglês. Para experimentar antes de publicar, rode do clone:

```bash
SKILL_CORES_VERSAO=local sh install.sh ~/projetos/meu-projeto
uv run package.py && uv run test_skills.py && uv run test_installer.py
```

**Publicar:** aumente o número em `VERSION`, escreva o que mudou no `CHANGELOG.md` em `## 1.1.0 (data)` e envie para a `main`. O GitHub Actions testa no Windows e no Linux, gera os pacotes e publica a versão. Se um desses testes falha, nada é publicado. O macOS é testado à parte e não segura a publicação. Se o número não mudou, ele só testa.

## 8. Créditos

As combinações são de Sanzo Wada. Os dados digitais vêm de projetos abertos com licença MIT: [dictionary-of-colour-combinations](https://github.com/mattdesl/dictionary-of-colour-combinations), [a-dictionary-of-color-combinations](https://github.com/Asia-Dev-Team/a-dictionary-of-color-combinations) e [sanzo-color](https://github.com/wassilyevich/sanzo-color). Os textos das licenças, os estudos e as fontes estão em [`sources.md`](skills/color-palette/references/sources.md).
