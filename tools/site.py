#!/usr/bin/env python3
"""Refaz o site em docs/ com as próprias skills: as cores, os números e as fontes dos exemplos saem dos scripts.

  python3 tools/site.py           só a página
  python3 tools/site.py --fontes  também baixa e converte as fontes (precisa de internet e do uv)
"""
import importlib.util, json, pathlib, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[1]
DOCS, REPO = RAIZ / "docs", "SawCunha/color-and-type"
sys.dont_write_bytecode = True


def modulo(nome, caminho):
    s = importlib.util.spec_from_file_location(nome, RAIZ / "skills" / caminho)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


wada, typo = modulo("wada", "color-palette/scripts/wada.py"), modulo("typo", "typography/scripts/typo.py")


def roda(script, *args):
    r = subprocess.run([sys.executable, str(RAIZ / "skills" / script), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "FAIL" not in r.stdout, r.stdout


# Combinação, cor que toma conta da abertura e de onde ela vem
CARTOES = [("v2-32", "Pale King's Blue", "junho"), ("v2-131", "Yellow Ocher", "roupas e acessórios"), ("145", "Citron Yellow", "volume 1"), ("v2-186", "Grenadine Pink", "livros e cartazes")]
# Fontes criadas pela font-maker para este site: nome, opções e o pedido que levaria a elas
CRIADAS = [("Calafrio", "Terror", "strokes --weight 128 --width .8 --corner sharp --contrast .85 --space 1.15 --rough 3 --drip 6", "Cria uma fonte de terror, escorrendo, para o título do meu jogo"),
           ("Penumbra", "Suspense", "strokes --weight 88 --width .66 --radius .6 --contrast .5 --xheight .64 --space 1.5 --slice", "Quero uma fonte de suspense, fina, como se uma lâmina tivesse cortado as letras"),
           ("Gargalhada", "Comédia", "strokes --weight 165 --width 1.05 --ends round --radius 1 --bounce 7 --xheight .8", "Cria uma fonte engraçada, gordinha, com as letras dançando"),
           ("Narigudo", "Caricata", "strokes --weight 170 --width .92 --radius 1 --contrast .62 --flare -6 --bounce 4 --xheight .84", "Faz uma fonte caricata, cabeçuda e de pé pequeno, tipo desenho animado"),
           ("Sucata", "Pós-apocalíptico", "strokes --weight 170 --width .8 --corner cut --radius .35 --stencil --worn 5", "Cria uma fonte pesada e gasta, de estêncil"),
           ("Letreiro", "Fliperama", "strokes --weight 150 --radius .9 --inline --slant 10", "Cria uma fonte inclinada, com uma linha por dentro, como letreiro de fliperama"),
           ("Blocos", "Pixel art", "pixel", "Cria uma fonte em pixel para o meu jogo"),
           ("Faixa", "Cartaz", "strokes --weight 128 --width .66 --radius .95 --contrast .8 --xheight .76", "Cria uma fonte alta e estreita, de cartaz, com cantos redondos")]
arq = lambda nome: str(DOCS / "fonts" / f"{nome}.ttf")
PARES = [(arq("Faixa"), "Hanken Grotesk"), ("Young Serif", "Nunito"), (arq("Blocos"), "Figtree")]
JOGO = [("194", "vivid", "Combinação 194"), ("v2-103", "print", "Combinação v2-103")]
CHUTE = {"scene": "#33413a", "player": "#3f7d3a", "danger": "#c0392b", "pickup": "#8a7a1f"}
VISTAS = {"normal": "Visão comum", "protan": "Protanopia", "deutan": "Deuteranopia", "tritan": "Tritanopia", "gray": "Sem cor"}
PAPEIS = {"scene": "cenário", "player": "jogador", "danger": "inimigo", "pickup": "sucata"}


def cartoes(tmp):
    saida = []
    for n, lider, origem in CARTOES:
        roda("color-palette/scripts/wada.py", "build", n, "--mode", "site", "--out", tmp / n)
        d = json.loads((tmp / n / "palette.json").read_text(encoding="utf-8"))
        cores = [(nome.split(" (vol")[0], d["themes"]["light"][papel]) for papel, nome in d["sources"].items()]
        cores.sort(key=lambda c: c[0] != lider)
        assert cores[0][0] == lider, cores
        saida.append({"n": n, "origem": origem, "cores": [[a, b, wada.on_color(b)] for a, b in cores], "claro": d["themes"]["light"], "escuro": d["themes"]["dark"]})
    return saida


def tipos(tmp):
    saida = []
    for t, b in PARES:
        roda("typography/scripts/typo.py", "build", "--title", t, "--text", b, "--mode", "site", "--ratio", "1.3", "--out", tmp / ("t" + str(len(saida))))
        css = (tmp / ("t" + str(len(saida))) / "typography.css").read_text(encoding="utf-8")
        v = {}
        for linha in css.split(":root {")[1].split("\n}")[0].splitlines():
            if linha.strip().startswith("--"):
                k, x = linha.strip()[2:].split(": ", 1)
                v[k] = x.split(";")[0]
        saida.append({"nome": f"{typo.find(t)['name']} com {b}", "v": v})
    return saida


def cenas(tmp):
    saida, papeis = [], list(PAPEIS)
    rampas = [("No chute", {r: [h] * 5 for r, h in CHUTE.items()})]
    for n, tom, nome in JOGO:
        roda("color-palette/scripts/wada.py", "build", n, "--mode", "game", "--tone", tom, "--scene", "dark", "--out", tmp / ("g" + n))
        d = json.loads((tmp / ("g" + n) / "palette.json").read_text(encoding="utf-8"))
        rampas.append((nome, {r: d["roles"][r]["ramp"] for r in papeis}))
    for nome, r in rampas:
        vistas = {}
        for v in VISTAS:
            pares = sorted((round(wada.dist(r[a][2], r[b][2], v)), PAPEIS[a], PAPEIS[b]) for i, a in enumerate(papeis) for b in papeis[i + 1:])
            tons = {p: [wada.simulate(h, v) for h in r[p]] for p in papeis}
            if nome == "No chute":  # sem rampa pronta: sombra e luz da mesma cor
                for p in papeis:
                    tons[p] = [wada.simulate(wada.mix(r[p][0], *x), v) for x in (("#000000", .55), ("#000000", .28), ("#000000", 0), ("#ffffff", .14), ("#ffffff", .3))]
            vistas[v] = {"tons": tons, "pares": pares}
        saida.append({"nome": nome, "vistas": vistas})
    return saida


def fontes():
    """Cada família em WOFF2, com a licença. As de nome reservado vão inteiras."""
    (DOCS / "fonts").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for nome, _, op, _ in CRIADAS:
            subprocess.run(["uv", "run", "-q", str(RAIZ / "skills/font-maker/scripts/fontmaker.py"), *op.split(), "--name", nome, "--author", "SawCunha", "--license", "ofl", "--out", str(t / nome)], check=True, capture_output=True)
            pathlib.Path(arq(nome)).write_bytes((t / nome / f"{nome}-Regular.ttf").read_bytes())
        for a, b in [*PARES, *[(arq(a), arq(b)) for a, b in (("Sucata", "Letreiro"), ("Calafrio", "Penumbra"), ("Gargalhada", "Narigudo"))], ("Orbitron", "Oxanium"), ("Anton", "Teko")]:
            roda("typography/scripts/typo.py", "build", "--title", a, "--text", b, "--mode", "site", "--out", t, "--download")
            subprocess.run(["sh", str(t / "woff2.sh")], check=True, capture_output=True)
        for f in [*(t / "woff2").glob("*.woff2"), *(t / "fonts").glob("*.txt")]:
            (DOCS / "fonts" / f.name).write_bytes(f.read_bytes())
        ofl = (DOCS / "fonts/YoungSerif-OFL.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
        nossas = "Copyright 2026 SawCunha (https://github.com/SawCunha), fonts " + ", ".join(c[0] for c in CRIADAS) + "\n\n"
        (DOCS / "fonts/Fontes-criadas-OFL.txt").write_text(nossas + ofl[ofl.index("This Font Software is licensed"):], encoding="utf-8", newline="\n")


if "--fontes" in sys.argv:
    fontes()
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run(["uv", "run", "-q", str(RAIZ / "tools/processo.py"), t, *CRIADAS[0][2].split()[1:]], capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr
        (RAIZ / "tools/processo.json").write_text(r.stdout, encoding="utf-8")
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    dados = {"cartoes": cartoes(t), "tipos": tipos(t), "cenas": cenas(t), "vistas": VISTAS}
usadas = [typo.find(n) for par in PARES for n in par] + [typo.find(n) for n in (*(arq(c[0]) for c in CRIADAS if c[0] not in ("Faixa", "Blocos")), "Orbitron", "Oxanium", "Anton", "Teko")]
css = typo.faces(usadas, "fonts/", "woff2") + "".join(typo.fallback(f) for f in usadas[:6])
var = lambda d: "".join(f"--{k}:{x};" for k, x in d.items())
c0 = dados["cartoes"][0]
lider = f"--lead:{c0['cores'][0][1]};--on-lead:{c0['cores'][0][2]};"
raiz = f":root{{{lider}{var(c0['claro'])}{var(dados['tipos'][0]['v'])}}}@media(prefers-color-scheme:dark){{:root{{{var(c0['escuro'])}}}}}"
dados["criadas"] = [{"nome": n, "genero": g, "pedido": q} for n, g, _, q in CRIADAS]
processo = json.loads((RAIZ / "tools/processo.json").read_text(encoding="utf-8"))
anton = typo.find("Anton")


# Apps que passaram pela conferência de cores em 30/12/2026. As cores vêm dos commits de cada um:
# Riscai c26e208, CuidadoTodoDia 089a2a3, Fucim bfd9464. O número é sempre o pior par, em visão comum e três tipos de daltonismo
APPS = [("Cuidado Todo Dia", "https://cuidadotododia.sawcunhaos.com.br", "Registro de pressão, glicemia, peso e remédios",
         "Os selos que dizem a gravidade da medida estavam parecidos demais entre si. Os turnos do dia passaram a usar a combinação 294.",
         "Selos vizinhos", ["#c9f4db", "#f8e186", "#fdb677", "#ed8c80", "#901211"], ["#ddf8e8", "#efcd45", "#de8639", "#a9231e", "#540002"], ""),
        ("Riscaí", "https://riscai.sawcunhaos.com.br/", "Lista de compras de mercado",
         "No tema escuro, o carrinho quase sumia na lista, e “Subiu” se confundia com a cor de erro.",
         "“Subiu” e erro", ["#f3b562", "#ffa08f"], ["#fed080", "#ffa08f"], "Ainda abaixo de 12, por isso o aviso também vem escrito."),
        ("Fucim", "https://fucim.sawcunhaos.com.br", "O diário dos bichos da casa",
         "No tema escuro, os cartões de dois bichos podiam parecer da mesma cor. Cada um ganhou um tom escolhido à mão.",
         "Os dois cartões mais parecidos", ["#503d01", "#003454", "#4f2600", "#1e4c30", "#474057", "#452936"], ["#574100", "#003f7c", "#522400", "#053b2c", "#362251", "#70264f"], "Ainda abaixo de 12, por isso cada cartão traz o nome do bicho.")]


def usos():
    def pior(cores, vizinhos):
        pares = zip(cores, cores[1:]) if vizinhos else ((a, b) for i, a in enumerate(cores) for b in cores[i + 1:])
        return round(min(wada.worst(a, b)[0] for a, b in pares))
    tira = lambda cs: '<span class="tira" aria-hidden="true">' + "".join(f'<i style="background:{c}"></i>' for c in cs) + "</span>"
    h = ""
    for nome, url, oque, conta, par, antes, depois, nota in APPS:
        v = par == "Selos vizinhos"
        h += f"""<li><div><h3><a href="{url}">{nome}</a></h3><p>{oque}.</p></div><div><p>{conta}</p><dl class="ad"><div><dt>Antes</dt><dd>{tira(antes)}</dd><dd>{pior(antes, v)}</dd></div><div><dt>Depois</dt><dd>{tira(depois)}</dd><dd>{pior(depois, v)}</dd></div></dl><p class="peca">{par}, no pior tipo de visão. {nota}</p></div></li>"""
    return h


def etapas(p):
    """As seis etapas em SVG. A cor de destaque marca o que entrou em cada uma."""
    w, marca = p["largura"], 'fill="var(--primary-ui)"'
    svg = lambda dentro, diz: f'<svg viewBox="-30 -960 {w + 60} 1290" role="img" aria-label="{diz}" fill="currentColor">{dentro}</svg>'
    d = lambda ps: "".join(f'<path d="{x}"/>' for x in ps)
    linhas = "".join(f'<polyline points="{x}" fill="none" stroke="currentColor" stroke-width="12"/>' for x in p["linhas"]) + "".join(f'<circle cx="{x}" cy="{y}" r="20" {marca}/>' for x, y in p["pontos"])
    guia = "".join(f'<path d="M{x} -760V120" stroke="var(--primary-ui)" stroke-width="10" stroke-dasharray="34 22"/>' for x in p["posicoes"])
    sob = lambda novo, velho: f'<g {marca}>{d(novo)}</g>{d(velho)}'
    return [("Esqueleto", "Cada letra começa como linhas e pontos. É aqui que ela ganha a forma.", svg(linhas, "Linhas e pontos da palavra nao")),
            ("Espessura", "As linhas engordam. As horizontais ficam um pouco mais finas, para o olho ver tudo igual.", svg(d(p["limpa"]), "A palavra nao com traço grosso")),
            ("Contorno", "A borda ganha falhas irregulares, sempre as mesmas para a mesma letra.", svg(d(p["irregular"]), "A palavra nao com a borda irregular")),
            ("Gotas", "O sangue escorre só de onde a borda de baixo é reta.", svg(sob(p["gotas"], p["irregular"]), "A palavra nao com gotas embaixo")),
            ("Acento", "O til é montado sobre a letra. O script faz o mesmo com os outros acentos do português.", svg(sob(p["acento"], p["gotas"]), "A palavra não, com o til")),
            ("Espaço", "Cada lado recebe a folga que a forma pede, e pares soltos, como AV, são aproximados.", svg(d(p["acento"]) + guia, "A palavra não com as divisas entre as letras"))]


f0 = typo.find(arq(CRIADAS[0][0]))
passo = "".join(f'<li><div class="q">{s}</div><h3>{t}</h3><p>{x}</p></li>' for t, x, s in etapas(processo))
ficha = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in [
    ("Gênero", CRIADAS[0][1]), ("Pedido", f"<q>{CRIADAS[0][3]}</q>"), ("Caracteres", f"{processo['caracteres']}, com todos os acentos do português"), ("Pares aproximados", processo["pares"]),
    ("Algarismos", "mesma largura, o contador não treme" if f0["digits"] == "even" else "larguras diferentes"), ("Menor tamanho em tela de 1080p", f"{typo.math.ceil(18 / processo['corpo'])} px no PC e {typo.math.ceil(26 / processo['corpo'])} px na TV"),
    ("Altura de linha", f"{max(f0['span'], 1.1):.2f}".replace(".", ",") + ", para Á e Ç não se tocarem"), ("Arquivo", f"TTF, {f0['kb']} KB"), ("Serve para", "título e texto curto"), ("Licença", "aberta (OFL)")])
receita = "fontmaker.py strokes --name Calafrio " + CRIADAS[0][2].split(" ", 1)[1]
pagina = (RAIZ / "tools/site.html").read_text(encoding="utf-8")
for k, v in {"/*FONTES*/": css, "/*RAIZ*/": raiz, "/*DADOS*/": json.dumps(dados, ensure_ascii=False, separators=(",", ":")), "%REPO%": REPO, "%NOME%": REPO.split("/")[1], "%SPAN%": f"{anton['span']:.2f}", "%SPANV%": f"{anton['span']:.2f}".replace(".", ","),
             "%FONTES%": str(len(typo.FONTS)), "<!--USOS-->": usos(), "<!--PASSOS-->": passo, "<!--FICHA-->": ficha, "%RECEITA%": receita}.items():
    pagina = pagina.replace(k, v)
DOCS.mkdir(exist_ok=True)
(DOCS / "index.html").write_text(pagina, encoding="utf-8")
(DOCS / ".nojekyll").write_text("")
print("docs/index.html", len(pagina) // 1024, "KB")
