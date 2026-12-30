#!/usr/bin/env python3
"""Refaz o site em docs/ com as próprias skills: as cores, os números e as fontes dos exemplos saem dos scripts.

  python3 tools/site.py           só a página
  python3 tools/site.py --fontes  também baixa e converte as fontes (precisa de internet e do uv)
"""
import importlib.util, json, pathlib, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[1]
DOCS, REPO = RAIZ / "docs", "SawCunha/skill-cores"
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
CRIADAS = [("Faixa", "strokes --weight 128 --width .66 --radius .95 --contrast .8 --xheight .76", "Cria uma fonte alta e estreita, de cartaz, com cantos redondos"),
           ("Sucata", "strokes --weight 170 --width .8 --corner cut --radius .35 --stencil --worn 5", "Cria uma fonte pesada e gasta, de estêncil, para um jogo pós-apocalíptico"),
           ("Letreiro", "strokes --weight 150 --radius .9 --inline --slant 10", "Cria uma fonte inclinada, com uma linha por dentro, como letreiro de fliperama"),
           ("Blocos", "pixel", "Cria uma fonte em pixel para o meu jogo")]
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
        for nome, op, _ in CRIADAS:
            subprocess.run(["uv", "run", "-q", str(RAIZ / "skills/font-maker/scripts/fontmaker.py"), *op.split(), "--name", nome, "--author", "SawCunha", "--license", "ofl", "--out", str(t / nome)], check=True, capture_output=True)
            pathlib.Path(arq(nome)).write_bytes((t / nome / f"{nome}-Regular.ttf").read_bytes())
        for a, b in [*PARES, (arq("Sucata"), arq("Letreiro")), ("Orbitron", "Oxanium"), ("Anton", "Teko")]:
            roda("typography/scripts/typo.py", "build", "--title", a, "--text", b, "--mode", "site", "--out", t, "--download")
            subprocess.run(["sh", str(t / "woff2.sh")], check=True, capture_output=True)
        for f in [*(t / "woff2").glob("*.woff2"), *(t / "fonts").glob("*.txt")]:
            (DOCS / "fonts" / f.name).write_bytes(f.read_bytes())
        ofl = (DOCS / "fonts/YoungSerif-OFL.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
        nossas = "Copyright 2026 SawCunha (https://github.com/SawCunha), fonts " + ", ".join(n for n, _, _ in CRIADAS) + "\n\n"
        (DOCS / "fonts/Fontes-criadas-OFL.txt").write_text(nossas + ofl[ofl.index("This Font Software is licensed"):], encoding="utf-8", newline="\n")


if "--fontes" in sys.argv:
    fontes()
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    dados = {"cartoes": cartoes(t), "tipos": tipos(t), "cenas": cenas(t), "vistas": VISTAS}
usadas = [typo.find(n) for par in PARES for n in par] + [typo.find(n) for n in (arq("Sucata"), arq("Letreiro"), "Orbitron", "Oxanium", "Anton", "Teko")]
css = typo.faces(usadas, "fonts/", "woff2") + "".join(typo.fallback(f) for f in usadas[:6])
var = lambda d: "".join(f"--{k}:{x};" for k, x in d.items())
c0 = dados["cartoes"][0]
lider = f"--lead:{c0['cores'][0][1]};--on-lead:{c0['cores'][0][2]};"
raiz = f":root{{{lider}{var(c0['claro'])}{var(dados['tipos'][0]['v'])}}}@media(prefers-color-scheme:dark){{:root{{{var(c0['escuro'])}}}}}"
dados["criadas"] = [{"nome": n, "op": f"fontmaker.py {o}", "pedido": q} for n, o, q in CRIADAS]
anton = typo.find("Anton")
pagina = (RAIZ / "tools/site.html").read_text(encoding="utf-8")
for k, v in {"/*FONTES*/": css, "/*RAIZ*/": raiz, "/*DADOS*/": json.dumps(dados, ensure_ascii=False, separators=(",", ":")), "%REPO%": REPO, "%NOME%": REPO.split("/")[1], "%SPAN%": f"{anton['span']:.2f}", "%SPANV%": f"{anton['span']:.2f}".replace(".", ","),
             "%FONTES%": str(len(typo.FONTS))}.items():
    pagina = pagina.replace(k, v)
DOCS.mkdir(exist_ok=True)
(DOCS / "index.html").write_text(pagina, encoding="utf-8")
(DOCS / ".nojekyll").write_text("")
print("docs/index.html", len(pagina) // 1024, "KB")
