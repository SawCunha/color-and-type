#!/usr/bin/env python3
"""Refaz skills/typography/data/fonts.json: baixa cada fonte da lista do github.com/google/fonts, mede o arquivo e junta a nossa classificação.

  python3 tools/fonts.py PASTA_DE_DOWNLOAD

Usos, climas e notas são nossos, dados olhando as fontes. Nada vem dos arquivos de etiquetas do Google Fonts, que não têm licença declarada.
Formato da linha: pasta | usos | climas | nota.  t texto, h título, u números e interface, m monoespaçada, p pixel."""
import json, pathlib, re, subprocess, sys, urllib.parse
RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "skills/typography/scripts"))
import fontfile
LISTA = """
inter|tu|neutral technical|
roboto|tu|neutral technical|
opensans|t|neutral calm|
sourcesans3|tu|neutral calm|
worksans|tu|neutral warm|
atkinsonhyperlegiblenext|tu|neutral calm|made to keep similar letters apart
ibmplexsans|tu|technical serious|
figtree|tu|neutral warm|
ubuntu|tu|warm technical|
publicsans|tu|neutral serious|
librefranklin|tu|neutral serious|
hankengrotesk|tu|neutral calm|
instrumentsans|tu|neutral elegant|
schibstedgrotesk|tu|serious neutral|
barlow|tu|technical neutral|
alegreyasans|t|warm calm|
lato|t|warm neutral|
ptsans|t|neutral serious|
rubik|tu|warm playful|
lexend|tu|calm warm|wide letters: lines get longer
manrope|tu|neutral technical|
outfit|h|neutral elegant|
bricolagegrotesque|h|warm playful|
merriweather|t|serious warm|
sourceserif4|t|serious calm|
lora|th|warm elegant|
literata|t|calm warm|made for long reading on screen
ebgaramond|t|elegant vintage|small letters: needs a larger size
librebaskerville|t|serious vintage|
spectral|t|elegant calm|
vollkorn|th|warm vintage|
alegreya|th|warm medieval vintage|
bitter|t|warm serious|
newsreader|t|serious elegant|
crimsonpro|t|elegant vintage|
ptserif|t|serious neutral|
stixtwotext|t|serious technical|
playfairdisplay|h|elegant vintage|thin strokes vanish when small
fraunces|h|warm vintage playful|
cormorantgaramond|h|elegant medieval|very thin: large sizes only
dmserifdisplay|h|elegant warm|
abrilfatface|h|elegant vintage bold|
youngserif|h|warm vintage|
marcellus|h|elegant calm|
bebasneue|h|bold serious|
anton|h|bold energetic|
oswald|hu|bold serious|
archivoblack|h|bold energetic|
barlowcondensed|hu|technical energetic|
robotocondensed|tu|neutral technical|
sairacondensed|hu|technical energetic futuristic|
teko|hu|energetic futuristic|
rajdhani|hu|futuristic technical|
bigshouldersdisplay|h|bold industrial|
staatliches|h|bold industrial|
blackopsone|h|industrial bold|stencil
bungee|h|bold energetic playful|accents are flat bars: ã, à and á look alike
specialelite|h|worn vintage|typewriter: tiring in long text
rubikwetpaint|h|horror worn|title only
righteous|h|retro playful|
shrikhand|h|retro bold playful|
limelight|h|retro elegant|
poiretone|h|retro elegant|very thin: large sizes only
nunito|tu|warm calm playful|
quicksand|hu|warm calm playful|
fredoka|hu|playful warm|
baloo2|hu|playful warm|
lilitaone|h|playful bold|
grandstander|hu|playful handmade|
robotoslab|tu|technical serious|
zillaslab|th|technical warm|
arvo|th|serious bold|
jetbrainsmono|mu|technical|
firacode|mu|technical|
ibmplexmono|mu|technical serious|
spacemono|mh|technical retro futuristic|
sharetechmono|mu|technical futuristic|
courierprime|m|vintage worn|
pixelifysans|ph|pixel playful|
pressstart2p|ph|pixel retro|very wide: titles and short labels
vt323|pu|pixel retro technical|
silkscreen|pu|pixel retro|
jersey10|ph|pixel energetic|
tiny5|pu|pixel retro|very small: scale by whole numbers
micro5|pu|pixel retro|very small: scale by whole numbers
dotgothic16|pt|pixel calm|
caveat|h|handmade warm|
patrickhand|hu|handmade playful|
kalam|h|handmade warm|
dancingscript|h|handmade elegant|short titles only
amaticsc|h|handmade playful|no lowercase, very thin: large sizes only
pacifico|h|retro handmade playful|short titles only
orbitron|hu|futuristic|the tilde looks like a grave accent at any size: ã reads as à, avoid in Portuguese
exo2|tu|futuristic technical|
audiowide|h|futuristic energetic retro|
oxanium|hu|futuristic technical|
chakrapetch|hu|futuristic technical|
sora|tu|futuristic neutral|
cinzel|h|medieval elegant serious|no lowercase: small capitals instead
medievalsharp|h|medieval handmade|
unifrakturmaguntia|h|medieval|old letter shapes: hard to read, title only
grenzegotisch|h|medieval bold|
pirataone|h|medieval bold|title only
imfellenglish|th|medieval vintage worn|
almendra|th|medieval|
metamorphous|h|medieval elegant|
uncialantiqua|h|medieval|
jacquard24|ph|medieval pixel|title only
creepster|h|horror playful|title only
nosifer|h|horror|title only, very wide
eater|h|horror worn|title only
butcherman|h|horror worn|title only
bangers|h|energetic playful bold|comic book
luckiestguy|h|playful bold energetic|
comicneue|tu|playful handmade|
bubblegumsans|h|playful warm|
chewy|h|playful bold|
"""
COMUNS = {"inter", "roboto", "opensans", "lato", "playfairdisplay", "fraunces"}  # as que mais aparecem em tela feita por IA
FALLBACK = {"Arial": "LiberationSans-Regular", "Times New Roman": "LiberationSerif-Regular", "Courier New": "LiberationMono-Regular"}
alvo = pathlib.Path(sys.argv[1]); alvo.mkdir(parents=True, exist_ok=True)


def baixa(caminho):
    p = alvo / caminho.replace("/", "__")
    if not p.exists():
        r = subprocess.run(["curl", "-fsS", "--retry", "3", "-o", str(p), "https://raw.githubusercontent.com/google/fonts/main/" + urllib.parse.quote(caminho)], capture_output=True, text=True)
        if r.returncode:
            p.unlink(missing_ok=True)
            return None
    return p


saida = []
for linha in LISTA.strip().splitlines():
    pasta, usos, climas, nota = linha.split("|")
    for base in ("ofl", "apache", "ufl"):
        meta = baixa(f"{base}/{pasta}/METADATA.pb")
        if meta:
            break
    else:
        print("NÃO ACHEI", pasta); continue
    t = meta.read_text(encoding="utf-8")
    fontes = [dict(re.findall(r'^\s+(\w+): "?([^"\n]*)"?$', b, re.M)) for b in re.findall(r"^fonts \{\n(.*?)^\}", t, re.M | re.S)]
    retas = [f for f in fontes if f["style"] == "normal"]
    f = min(retas, key=lambda f: abs(int(f["weight"]) - 400))
    caminho = f"{base}/{pasta}/{f['filename']}"
    r = fontfile.inspect(baixa(caminho))
    lic = baixa(f"{base}/{pasta}/{ {'ofl': 'OFL.txt', 'apache': 'LICENSE.txt', 'ufl': 'UFL.txt'}[base]}")
    dono = " ".join(f.get("copyright", "").split())
    texto = lic.read_text(encoding="utf-8-sig", errors="replace") if lic else ""
    if base == "ofl":
        dono = " ".join(re.split(r"This Font Software is|-----", texto)[0].split()) or dono
    eixo = r["axes"].get("wght")
    d = {"name": re.search(r'^name: "(.+)"', t, re.M)[1], "path": caminho, "license": {"ofl": "OFL-1.1", "apache": "Apache-2.0", "ufl": "UFL-1.0"}[base], "copyright": dono,
         "reserved": bool(re.search(r"with Reserved Font Name", texto.split("-----")[0])), "kind": {"SERIF": "serif", "MONOSPACE": "mono"}.get(re.search(r'^category: "(.+)"', t, re.M)[1], "sans"), "uses": usos, "moods": climas.split(), "weights": eixo or sorted({int(x["weight"]) for x in retas}), "variable": bool(eixo),
         "italic": any(x["style"] == "italic" for x in fontes), "missing": r["missing"], "digits": "even" if r["even_digits"] else "tnum" if r["tnum"] else "uneven", **{k: r[k] for k in ("kb", "metrics", "avg", "x", "cap", "body", "span", "zero", "caps_only", "alike")}}
    if "p" in usos: d["grid"] = r["grid"]
    if not eixo:  # um arquivo por peso
        d["files"] = {x["weight"]: x["filename"] for x in retas if x["weight"] in ("400", "500", "600", "700")}
    if nota: d["note"] = nota
    if pasta in COMUNS: d["common"] = True
    saida.append(d)
quedas = {}
for nome, arq in FALLBACK.items():  # mesmas larguras das fontes do sistema
    r = fontfile.inspect(next(pathlib.Path("/usr/share/fonts").rglob(arq + ".ttf")))
    quedas[nome] = {"avg": r["avg"], "x": r["x"]}
p = RAIZ / "skills/typography/data/fonts.json"
p.write_text('{"fallbacks": ' + json.dumps(quedas) + ',\n"fonts": [\n' + ",\n".join(json.dumps(x, ensure_ascii=False) for x in saida) + "\n]}\n", encoding="utf-8")
print(len(saida), "fontes", p.stat().st_size // 1024, "KB")
