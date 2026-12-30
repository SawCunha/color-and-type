# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools>=4.50", "skia-pathops>=0.8", "numpy"]
# ///
"""Desenha as etapas de criação de uma fonte para o site, com as funções da font-maker. Quem chama é o tools/site.py.

  uv run tools/processo.py PASTA_DE_TRABALHO OPÇÕES...
"""
import argparse, json, pathlib, subprocess, sys
RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "skills/font-maker/scripts"))
sys.dont_write_bytecode = True
import fontmaker as F  # noqa: E402
import letters  # noqa: E402
from fontTools.pens.svgPathPen import SVGPathPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

pasta, op = pathlib.Path(sys.argv[1]), sys.argv[2:]
sem = lambda *tira: [x for i, x in enumerate(op) if x not in tira and (i == 0 or op[i - 1] not in tira)]


def faz(nome, opcoes):
    subprocess.run([sys.executable, str(RAIZ / "skills/font-maker/scripts/fontmaker.py"), "strokes", "--name", nome, "--out", str(pasta / nome), *opcoes], check=True, capture_output=True)
    return TTFont(pasta / nome / f"{nome}-Regular.ttf")


limpa, irregular, inteira = faz("Limpa", sem("--rough", "--drip")), faz("Irregular", sem("--drip")), faz("Inteira", op)
larg = {c: inteira["hmtx"][inteira.getBestCmap()[ord(c)]][0] for c in "Nãov"}
larg["a"] = larg["ã"]  # as etapas sem o til ocupam o mesmo lugar


def esquerda(fonte, c):
    """Onde a letra começa, acima das gotas, para as etapas ficarem alinhadas."""
    pen = F.Points(10)
    fonte.getGlyphSet()[fonte.getBestCmap()[ord(c)]].draw(pen)
    return min(x for x, y in pen.pts if 150 < y < 480)


def palavra(fonte, texto):
    x, partes = 0, []
    for c in texto:
        g, nome = fonte.getGlyphSet(), fonte.getBestCmap()[ord(c)]
        pen = SVGPathPen(g, lambda v: str(round(v)))
        dx = x + esquerda(inteira, "ã" if c == "a" else c) - esquerda(fonte, c)
        g[nome].draw(TransformPen(pen, (1, 0, 0, -1, dx, 0)))
        partes.append(pen.getCommands())
        x += larg[c]
    return partes


def esqueleto(texto):
    a = argparse.Namespace(**{"weight": 128, "width": .8, "xheight": .72, "contrast": .85, "corner": "sharp", "radius": .5, "ends": "flat"})
    for i, x in enumerate(op):
        if x in ("--weight", "--width", "--xheight", "--contrast"):
            setattr(a, x[2:], float(op[i + 1]))
    h = {"c": 700, "x": 700 * a.xheight, "d": -196}
    h["n"], h["m"] = h["x"] * .5, 700 * .52
    x, linhas, pontos = 0, [], []
    for c in texto:
        w, spec = letters.LETTERS[c]
        W, t = w * 430 * a.width, a.weight * (.9 if c.islower() else 1)
        esq = x + (larg[c] - W - t) / 2
        for parte in spec.split("|"):
            ps = []
            for tok in parte.split():
                if tok == "z":
                    ps.append(ps[0]); continue
                px, py = tok.rstrip("!").split(",")
                y = F.height(py, h) + (-t * a.contrast / 2 if py in "xc" else t * a.contrast / 2 if py in "bd" else 0)
                ps.append((round(esq + t / 2 + float(px) * W), round(-y)))
            linhas.append(" ".join(f"{p},{q}" for p, q in ps))
            pontos += ps
        x += larg[c]
    return linhas, sorted(set(pontos))


L, P = esqueleto("Nao")
total = sum(larg[c] for c in "Não")
pos, x = [0], 0
for c in "Não":
    x += larg[c]; pos.append(x)
cm, corpo = inteira.getBestCmap(), limpa["glyf"]
nomes = limpa.getBestCmap()
altura = max(corpo[nomes[ord(c)]].yMax for c in "bdhkl") - min(corpo[nomes[ord(c)]].yMin for c in "gpqy")
pares = sum(len(s.PairSet) and sum(len(p.PairValueRecord) for p in s.PairSet) for l in inteira["GPOS"].table.LookupList.Lookup for s in (getattr(t, "ExtSubTable", t) for t in l.SubTable) if getattr(s, "Format", 0) == 1) if "GPOS" in inteira else 0
print(json.dumps({"largura": total, "linhas": L, "pontos": P, "limpa": palavra(limpa, "Nao"), "irregular": palavra(irregular, "Nao"), "gotas": palavra(inteira, "Nao"), "acento": palavra(inteira, "Não"), "posicoes": pos,
                  "caracteres": len(cm), "pares": pares, "corpo": altura / 1000}))
