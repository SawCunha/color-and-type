#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Gera os arquivos de uma versão na pasta dist/. O GitHub Actions roda isto ao publicar.

  uv run package.py

  dist/skill-cores.zip e .tar.gz    o conjunto inteiro, com o instalador
  dist/color-palette.skill          as quatro skills de cores em uma, para o app do Claude
  dist/typography.skill             escolher e medir fontes, para o app do Claude
  dist/font-maker.skill             criar fontes, para o app do Claude
  dist/NOTES.md                     o trecho desta versão no CHANGELOG.md
  dist/SHA256SUMS                   para conferir o que foi baixado

Erra se VERSION não tem trecho no CHANGELOG.md.
"""
import hashlib, io, pathlib, re, shutil, tarfile, tempfile, zipfile

RAIZ = pathlib.Path(__file__).resolve().parent
S = RAIZ / "skills"
DIST = RAIZ / "dist"
VERSAO = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()
CONTEUDO = ["README.md", "CHANGELOG.md", "VERSION", "install.sh", "install.ps1", "install.py", ".claude-plugin", "skills"]

if not re.fullmatch(r"\d+\.\d+\.\d+", VERSAO):
    raise SystemExit(f"Erro: VERSION precisa ser como 1.2.0, não '{VERSAO}'.")
m = re.search(rf"^## {re.escape(VERSAO)}\b.*?\n(.*?)(?=^## |\Z)", (RAIZ / "CHANGELOG.md").read_text(encoding="utf-8"), re.M | re.S)
if not m or not m[1].strip():
    raise SystemExit(f"Erro: escreva o que mudou na {VERSAO} no CHANGELOG.md, em '## {VERSAO}'.")
if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
(DIST / "NOTES.md").write_text(m[1].strip() + "\n", encoding="utf-8")


def arquivos(pasta):
    return [f for f in sorted(pasta.rglob("*")) if f.is_file() and "__pycache__" not in f.parts]


def por(z, nome, dados, modo=0o644):
    info = zipfile.ZipInfo(nome, (2026, 1, 1, 0, 0, 0))
    info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, modo << 16
    z.writestr(info, dados)


with zipfile.ZipFile(DIST / "skill-cores.zip", "w") as z, tarfile.open(DIST / "skill-cores.tar.gz", "w:gz") as g:
    for p in (RAIZ / nome for nome in CONTEUDO):
        for f in arquivos(p) if p.is_dir() else [p]:
            nome, dados = f"skill-cores-{VERSAO}/{f.relative_to(RAIZ).as_posix()}", f.read_bytes()
            modo = 0o755 if f.suffix == ".sh" else 0o644
            por(z, nome, dados, modo)
            item = tarfile.TarInfo(nome)
            item.size, item.mode = len(dados), modo
            g.addfile(item, io.BytesIO(dados))

TODAS = [d.name for d in sorted(S.iterdir()) if (d / "SKILL.md").exists()]
NOMES = [n for n in TODAS if n.startswith("color-")]
objetivo = {n: re.search(r"\*\*Single goal:\*\* (.+)", (S / n / "SKILL.md").read_text(encoding="utf-8"))[1] for n in NOMES}
UNICA = f"""---
name: color-palette
description: Chooses, applies and tests colors with Sanzo Wada's 581 combinations, for games (scene, player, danger, pickup, light and shadow) and for websites or apps (light and dark theme). Use when someone needs a palette, color scheme or theme for a game, site, app or PWA, asks which colors go together, mentions Sanzo Wada, wants files for Unity, Unreal, Krita, CSS or Tailwind, or wants existing colors or a screenshot tested for contrast or color blindness. Also use when they say "paleta", "que cores usar", "cores do jogo", "cores do site", "tema escuro" or "daltonismo". Not for chart colors or photo color grading.
---

# Color, with every guide

**Single goal:** choose the right guide for the request and follow it.

1. Find the subject below and read `guides/NAME/GUIDE.md`. One guide at a time.
2. For a new project, start with `color-palette`, then go to `color-game` or `color-site`.

When a guide mentions `color-game` or another name below, it means the guide in here, not another installed skill. `../color-palette/` is the folder beside the guide, so the script is always `guides/color-palette/scripts/wada.py`.

Files from this conversation do not carry over to the next: deliver the finished palette folder to the user, and say the combination number.

## Guides

{"".join(f"- `{n}`: {o}" + chr(10) for n, o in objetivo.items())}"""
with zipfile.ZipFile(DIST / "color-palette.skill", "w") as z:
    por(z, "color-palette/SKILL.md", UNICA.encode())
    for n in NOMES:
        for f in arquivos(S / n):
            parte = f.relative_to(S / n).as_posix()
            por(z, f"color-palette/guides/{n}/{'GUIDE.md' if parte == 'SKILL.md' else parte}", f.read_bytes())
for n in set(TODAS) - set(NOMES):
    with zipfile.ZipFile(DIST / f"{n}.skill", "w") as z:
        for f in arquivos(S / n):
            por(z, f"{n}/{f.relative_to(S / n).as_posix()}", f.read_bytes())

prontos = sorted(p for p in DIST.iterdir() if p.name != "NOTES.md")
(DIST / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in prontos), encoding="utf-8", newline="\n")
print(f"Versão {VERSAO}: {len(TODAS)} skills")
for p in prontos:
    print(f"  {p.name}  {p.stat().st_size // 1024} KB")
