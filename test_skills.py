#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Confere as skills contra o padrão da Anthropic e roda o script de cores. Sem internet:  uv run test_skills.py"""
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
S = AQUI / "skills"
SKILLS = sorted(d.name for d in S.iterdir() if d.is_dir())
WADA = S / "color-palette/scripts/wada.py"
TYPO = S / "typography/scripts/typo.py"
PT = re.compile(r"\b(não|são|você|também|então|quando|porque|para|com|uma|que|mais|como|isso|esta|pela|pelo|dos|das)\b", re.I)


def roda(*args, em=None, ok=True, env=None, script=WADA):
    r = subprocess.run([sys.executable, str(script), *map(str, args)], cwd=em, capture_output=True, env={**os.environ, **(env or {})})
    saida = r.stdout.decode("utf-8") + r.stderr.decode("utf-8", "replace")
    if (r.returncode == 0) != ok:
        raise AssertionError(f"{args}\n{saida}")
    return saida


class Padrao(unittest.TestCase):
    def test_cabecalho(self):
        for n in SKILLS:
            with self.subTest(n):
                m = re.match(r"---\nname: ([^\n]+)\ndescription: ([^\n]+)\n---\n(.*)", (S / n / "SKILL.md").read_text(encoding="utf-8"), re.S)
                self.assertTrue(m, "o cabeçalho tem só name e description, uma linha cada")
                nome, desc, corpo = m.groups()
                self.assertEqual(nome, n)
                self.assertRegex(nome, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertLessEqual(len(desc), 1024)
                self.assertNotRegex(desc, r"[<>]|: ")
                self.assertRegex(desc, r"^[A-Z][a-z]+s,? ", "terceira pessoa")
                self.assertRegex(desc, r"\bUse when\b")
                self.assertRegex(desc, r"\bNot for\b")
                self.assertLess(corpo.count("\n"), 500)
                self.assertRegex(corpo, r"\*\*Single goal:\*\*")

    def test_em_ingles(self):
        for f in S.rglob("*.md"):
            t = re.sub(r"^---\n.*?\n---\n", "", f.read_text(encoding="utf-8"), flags=re.S)
            t = re.sub(r"```.*?```|`[^`\n]*`|https?://\S+|\S+\.com\S*", "", t, flags=re.S)
            with self.subTest(f.relative_to(S).as_posix()):
                self.assertEqual(sorted(set(PT.findall(t))), [])

    def test_o_que_e_citado_existe(self):
        for n in SKILLS:
            t = (S / n / "SKILL.md").read_text(encoding="utf-8")
            for x in re.findall(r"`(\.\./color-[^`]+|(?:references|scripts|data)/[^`]+)`", t):
                with self.subTest(f"{n}: {x}"):
                    self.assertTrue((S / n / x).exists())
            self.assertLessEqual(set(re.findall(r"`(color-[a-z]+)`", t)), set(SKILLS))
        fontes = (S / "color-palette/references/sources.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(fontes.count("Permission is hereby granted"), 1, "as licenças dos dados acompanham as skills")


@unittest.skipUnless(shutil.which("uv"), "precisa do uv, que baixa as bibliotecas")
class CriarFonte(unittest.TestCase):
    FM = S / "font-maker/scripts/fontmaker.py"

    def fm(self, *args, em, ok=True, script=None):
        r = subprocess.run(["uv", "run", "-q", str(script or self.FM), *map(str, args)], cwd=em, capture_output=True, env={**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})
        saida = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        self.assertEqual(r.returncode == 0, ok, saida)
        self.assertNotIn("Traceback", saida)
        return saida

    def confere(self, ttf):
        """O arquivo tem todo acento, algarismos iguais e til diferente de crase."""
        saida = roda("check", ttf, script=TYPO)
        self.assertIn("every Portuguese accent", saida)
        self.assertIn("digits have the same width", saida)

    def test_exemplos_e_erros(self):
        texto = (S / "font-maker/SKILL.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as t:
            feitas = 0
            for linha in re.findall(r"^fontmaker\.py (strokes|pixel|template)( .+)$", texto, re.M):
                self.fm(linha[0], *shlex.split(linha[1], comments=True), em=t)
                feitas += 1
            self.assertGreaterEqual(feitas, 5)
            ttfs = list(pathlib.Path(t).rglob("*.ttf"))
            self.assertEqual(len(ttfs), feitas - 1)
            for f in ttfs:
                with self.subTest(f.name):
                    self.confere(f)
            pathlib.Path(t, "l.json").write_text(re.search(r"```json\n(.*?)```", texto, re.S)[1], encoding="utf-8")
            self.fm("strokes", "--name", "Mudada", "--letters", "l.json", "--out", "m", em=t)
            # Sem a opção, a letra gasta sai igual à de antes. Com ela, outra
            fontes = []
            for i, extra in enumerate(([], ["--worn-size", "1"], ["--worn-size", "2.2"])):
                self.fm("strokes", "--name", "Gasta", "--worn", "4", *extra, "--out", f"g{i}", em=t)
                fontes.append(pathlib.Path(t, f"g{i}/Gasta-Regular.ttf").stat().st_size)
            self.assertEqual(fontes[0], fontes[1])
            self.assertNotEqual(fontes[0], fontes[2])
            pathlib.Path(t, "p.txt").write_text(re.search(r"```text\n(.*?)```", texto, re.S)[1], encoding="utf-8")
            self.fm("pixel", "--name", "Mudada", "--drawing", "p.txt", "--bold", "--wide", "--out", "p", em=t)
            pathlib.Path(t, "ruim.txt").write_text("A ### #\n", encoding="utf-8")
            self.assertIn("different lengths", self.fm("pixel", "--name", "X", "--drawing", "ruim.txt", "--out", "x", em=t, ok=False))
            self.assertIn("drawings found", self.fm("trace", "letter-sheet.png", "--name", "X", "--out", "x", em=t, ok=False))
            self.assertIn("No open license", self.fm("complete", next(f for f in ttfs if "Faixa" in f.name), "--name", "X", "--out", "x", em=t, ok=False))
            self.fm("strokes", "--name", "Livre", "--license", "ofl", "--out", "l", em=t)
            self.assertIn("already has every accent", self.fm("complete", "l/Livre-Regular.ttf", "--name", "X", "--out", "x", em=t, ok=False))
            self.assertIn("taken from", self.fm("complete", "l/Livre-Regular.ttf", "--name", "Outra", "--add", "ãç", "--out", "x", em=t))
            roda("build", "--title", "l/Livre-Regular.ttf", "--text", "Barlow", "--mode", "game", "--out", "g", em=t, script=TYPO)

    def test_foto(self):
        """Uma folha preenchida, fotografada torta e com sombra, vira fonte."""
        with tempfile.TemporaryDirectory() as t:
            pathlib.Path(t, "foto.py").write_text('''# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "skia-pathops", "numpy", "opencv-python-headless"]
# ///
import sys
sys.path.insert(0, sys.argv[1])
import cv2, numpy as np, fontmaker as F
im = cv2.imread("folha.png")
for i, ch in enumerate(F.SHEET):
    x, y = F.MARGIN + i % F.COLS * F.CELL, F.MARGIN + i // F.COLS * F.CELL
    if ch in "´¨¸":
        cv2.line(im, (x + 90, y + 70), (x + 110, y + 50), (30, 30, 30), 9)
    else:
        cv2.putText(im, ch, (x + 55, y + F.BASE), cv2.FONT_HERSHEY_SIMPLEX, 4.4, (30, 30, 30), 9, cv2.LINE_AA)
h, w = im.shape[:2]
M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (0, h), (w, h)]), np.float32([(160, 120), (w + 60, 60), (90, h + 40), (w + 150, h + 170)]))
b = cv2.warpPerspective(im, M, (w + 280, h + 280), borderValue=(90, 110, 130)).astype(float)
b *= np.linspace(.6, 1, b.shape[1])[None, :, None]
cv2.imwrite("foto.jpg", b.astype(np.uint8))
''', encoding="utf-8")
            self.fm("template", "--out", "folha.png", em=t)
            self.fm(self.FM.parent, em=t, script="foto.py")
            self.assertIn("Portuguese: complete", self.fm("trace", "foto.jpg", "--name", "Mao", "--out", "m", em=t))
            self.confere(pathlib.Path(t, "m/Mao-Regular.ttf"))


class Script(unittest.TestCase):
    def test_exemplos_das_skills(self):
        """Todo comando mostrado nas skills roda. Os que leem imagem têm teste próprio."""
        with tempfile.TemporaryDirectory() as t:
            quantos = 0
            for n in SKILLS:
                for qual, linha in re.findall(r"^(wada|typo)\.py (.+)$", (S / n / "SKILL.md").read_text(encoding="utf-8"), re.M):
                    args = shlex.split(linha, comments=True)
                    args = [x for x in args if x != "--download"]
                    if args[0] in ("vision", "area") or "MyFont.ttf" in args:
                        continue
                    with self.subTest(linha):
                        self.assertTrue(roda(*args, em=t, script=WADA if qual == "wada" else TYPO).strip())
                        quantos += 1
            self.assertGreater(quantos, 10)

    def test_arquivos(self):
        with tempfile.TemporaryDirectory() as t:
            roda("build", "194", "--mode", "game", "--out", "g", em=t)
            roda("build", "v2-15", "--mode", "site", "--out", "s", em=t)
            self.assertLessEqual({"palette.gpl", "palette.hex", "WadaPalette.cs", "unreal_palette.csv", "palette.json", "preview.html"}, set(os.listdir(f"{t}/g")))
            self.assertLessEqual({"tokens.css", "tailwind-theme.css", "palette.json", "preview.html"}, set(os.listdir(f"{t}/s")))
            json.loads(pathlib.Path(t, "g/palette.json").read_text(encoding="utf-8"))

    def test_nenhum_site_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            for n in [*range(1, 349, 29), *(f"v2-{x}" for x in range(1, 234, 29))]:
                with self.subTest(n):
                    self.assertNotIn("FAIL", roda("build", n, "--mode", "site", "--out", "s", em=t))

    def test_imagem(self):
        import struct
        import zlib
        with tempfile.TemporaryDirectory() as t:
            linhas = b"".join(b"\0" + b"\xc0\x40\x30" * 20 + b"\x70\x70\x20" * 20 for _ in range(40))
            parte = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
            pathlib.Path(t, "x.png").write_bytes(b"\x89PNG\r\n\x1a\n" + parte(b"IHDR", struct.pack(">IIBBBBB", 40, 40, 8, 2, 0, 0, 0)) + parte(b"IDAT", zlib.compress(linhas)) + parte(b"IEND", b""))
            roda("build", "194", "--mode", "game", "--out", "g", em=t)
            self.assertIn("enemy", roda("vision", "x.png", "--at", "enemy=8,20", "--at", "scrap=30,20", "--out", "sim", em=t))
            self.assertIn("%", roda("area", "x.png", "--palette", "g/palette.json", em=t))

    def test_fontes(self):
        """Os dados estão inteiros e todo par sugerido serve para o português."""
        fontes = json.loads((S / "typography/data/fonts.json").read_text(encoding="utf-8"))["fonts"]
        self.assertGreater(len(fontes), 100)
        for f in fontes:
            with self.subTest(f["name"]):
                self.assertIn(f["license"], ("OFL-1.1", "Apache-2.0", "UFL-1.0"))
                self.assertRegex(f["copyright"], r"(?i)^copyright")
                self.assertFalse(set(f["missing"]) & set("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ"))
                self.assertTrue(f["variable"] or f["files"])
                self.assertTrue(0.3 < f["x"] < 0.9 and 0.5 < f["body"] < 1.5 and 0.8 < f["span"] < 1.7)
        with tempfile.TemporaryDirectory() as t:
            for f in fontes:
                roda("build", "--title", f["name"], "--text", f["name"], "--mode", "site", "--out", "s", em=t, script=TYPO)
                css = pathlib.Path(t, "s/typography.css").read_text(encoding="utf-8")
                for a, b in re.findall(r"clamp\(([\d.]+)rem, .*?, ([\d.]+)rem\)", css):
                    self.assertLess(float(b) / float(a), 2.5, f["name"])

    def test_conferir_fonte(self):
        """Arquivo que não é fonte, WOFF2 e contraste com nota."""
        with tempfile.TemporaryDirectory() as t:
            pathlib.Path(t, "a.ttf").write_bytes(b"nada")
            pathlib.Path(t, "b.woff2").write_bytes(b"wOF2" + b"0" * 60)
            pathlib.Path(t, "c.ttf").write_bytes(b"\0\1\0\0" + b"\0\x09" + b"\0" * 20)
            for n, diz in (("a.ttf", "not a TTF"), ("b.woff2", "WOFF2"), ("c.ttf", "damaged"), ("d.ttf", "FAIL")):
                self.assertIn(diz, roda("check", n, em=t, ok=False, script=TYPO))
        self.assertIn("FAIL", roda("contrast", "#777777", "#ffffff", "--size", "14", ok=False, script=TYPO))
        self.assertIn("pass", roda("contrast", "#777777", "#ffffff", "--size", "24", script=TYPO))
        self.assertIn("several", roda("show", "Barlo", ok=False, script=TYPO))

    def test_acentos_no_windows(self):
        """Com a saída em cp1252, como no Windows, o script ainda escreve em UTF-8."""
        roda("show", "170", env={"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})
        roda("--help", env={"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})
        roda("show", "Orbitron", env={"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"}, script=TYPO)


if __name__ == "__main__":
    unittest.main()
