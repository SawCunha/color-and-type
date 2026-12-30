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
import subprocess
import sys
import tempfile
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
S = AQUI / "skills"
SKILLS = sorted(d.name for d in S.iterdir() if d.is_dir())
WADA = S / "color-palette/scripts/wada.py"
PT = re.compile(r"\b(não|são|você|também|então|quando|porque|para|com|uma|que|mais|como|isso|esta|pela|pelo|dos|das)\b", re.I)


def roda(*args, em=None, ok=True, env=None):
    r = subprocess.run([sys.executable, str(WADA), *map(str, args)], cwd=em, capture_output=True, env={**os.environ, **(env or {})})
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


class Script(unittest.TestCase):
    def test_exemplos_das_skills(self):
        """Todo comando mostrado nas skills roda. Os que leem imagem têm teste próprio."""
        with tempfile.TemporaryDirectory() as t:
            quantos = 0
            for n in SKILLS:
                for linha in re.findall(r"^wada\.py (.+)$", (S / n / "SKILL.md").read_text(encoding="utf-8"), re.M):
                    args = shlex.split(linha, comments=True)
                    if args[0] in ("vision", "area"):
                        continue
                    with self.subTest(linha):
                        self.assertTrue(roda(*args, em=t).strip())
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

    def test_acentos_no_windows(self):
        """Com a saída em cp1252, como no Windows, o script ainda escreve em UTF-8."""
        roda("show", "170", env={"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})
        roda("--help", env={"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})


if __name__ == "__main__":
    unittest.main()
