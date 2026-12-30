#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Testa o instalador em pastas temporárias. Sem internet:  uv run test_installer.py"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
NOMES = {d.name for d in (AQUI / "skills").iterdir() if d.is_dir()}


class Teste(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = pathlib.Path(t.name).resolve()
        self.p = self.t / "projeto"
        self.p.mkdir()

    def roda(self, *args, em=None, ok=True, script=AQUI / "install.py"):
        r = subprocess.run([sys.executable, str(script), *args], cwd=em or self.p, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", start_new_session=os.name == "posix")
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def skills(self, onde):
        d = self.p / onde / "skills"
        return {x.name for x in d.iterdir()} if d.is_dir() else set()

    def le(self, nome):
        return (self.p / nome).read_text(encoding="utf-8")

    def foto(self):
        return {f.relative_to(self.p).as_posix(): f.read_bytes() for f in self.p.rglob("*") if f.is_file()}

    def test_cada_agente_na_sua_pasta(self):
        self.roda("--para", "claude", "--sim")
        self.assertEqual((self.skills(".claude"), self.skills(".agents")), (NOMES, set()))
        self.assertFalse((self.p / "AGENTS.md").exists())
        self.roda("--para", "agy", "--sim")
        self.assertEqual((self.skills(".claude"), self.skills(".agents")), (set(), NOMES))
        self.assertFalse((self.p / "CLAUDE.md").exists())
        self.assertFalse((self.p / ".claude").exists())
        self.roda("--para", "todos", "--sim")
        self.assertEqual((self.skills(".claude"), self.skills(".agents")), (NOMES, NOMES))
        self.assertIn("Tudo certo", self.roda("--conferir"))

    def test_instalado_funciona(self):
        self.roda("--para", "claude", "--sim")
        self.assertIn("170", self.roda("show", "170", script=self.p / ".claude/skills/color-site/../color-palette/scripts/wada.py"))

    def test_rodar_de_novo_nao_muda(self):
        self.roda("--para", "claude,opencode", "--sim")
        antes = self.foto()
        self.roda("--sim")
        self.assertEqual(antes, self.foto())

    def test_remover_devolve_o_projeto(self):
        (self.p / "CLAUDE.md").write_bytes("# Regras\r\nOlá\r\n".encode())
        (self.p / ".gitignore").write_text("node_modules/\n", encoding="utf-8", newline="\n")
        antes = self.foto()
        self.roda("--para", "todos", "--sim")
        self.assertNotIn(b"\n", (self.p / "CLAUDE.md").read_bytes().replace(b"\r\n", b""))
        self.assertIn("`CLAUDE.md`", self.le("AGENTS.md"))
        self.roda("--remover", "--sim")
        self.assertEqual(antes, self.foto())
        self.assertIn("Nada para remover", self.roda("--remover", "--sim", ok=False))

    def test_convive_com_as_skills_de_jogo(self):
        bloco = "<!-- skills-jogo:inicio -->\n## Game skills\n<!-- skills-jogo:fim -->\n"
        (self.p / "CLAUDE.md").write_text(bloco, encoding="utf-8", newline="\n")
        outra = self.p / ".claude/skills/game-maestro/SKILL.md"
        outra.parent.mkdir(parents=True)
        outra.write_text("x", encoding="utf-8")
        antes = self.foto()
        self.roda("--para", "claude", "--sim")
        self.assertIn(bloco.strip(), self.le("CLAUDE.md"))
        self.roda("--remover", "--sim")
        self.assertEqual(antes, self.foto())

    def test_o_que_a_pessoa_editou_fica(self):
        self.roda("--para", "claude", "--sim")
        (self.p / ".claude/skills/color-game/SKILL.md").write_text("minha", encoding="utf-8")
        escolhas = self.le(".skill-cores/config.toml").replace('game = ""', 'game = "194"')
        (self.p / ".skill-cores/config.toml").write_text(escolhas, encoding="utf-8")
        self.assertIn("color-game", self.roda("--conferir"))
        self.roda("--sim")
        guardadas = list((self.p / ".skill-cores/previous").glob("*/.claude/skills/color-game/SKILL.md"))
        self.assertEqual([g.read_text(encoding="utf-8") for g in guardadas], ["minha"])
        self.assertEqual(self.le(".skill-cores/config.toml"), escolhas)
        self.assertIn("que tem as suas escolhas", self.roda("--remover", "--sim"))
        self.assertEqual(self.le(".skill-cores/config.toml"), escolhas)

    def test_escolhas_vazias_da_1_0_0(self):
        self.roda("--para", "claude", "--sim")
        (self.p / ".skill-cores/config.toml").write_text('[palette]\ntone = ""\ngame = ""\n', encoding="utf-8")
        self.roda("--remover", "--sim")
        self.assertEqual(self.foto(), {})

    def test_skill_da_pessoa_com_o_mesmo_nome_fica(self):
        minha = self.p / ".claude/skills/color-game/SKILL.md"
        minha.parent.mkdir(parents=True)
        minha.write_text("minha", encoding="utf-8")
        self.assertIn("é sua", self.roda("--para", "claude", "--sim"))
        self.roda("--remover", "--sim")
        self.assertEqual(minha.read_text(encoding="utf-8"), "minha")

    def test_simular_nao_muda(self):
        self.roda("--para", "todos", "--simular")
        self.assertEqual(self.foto(), {})

    def test_pasta(self):
        (self.p / ".git").mkdir()
        (self.p / "src/app").mkdir(parents=True)
        self.roda("--para", "claude", "--sim", em=self.p / "src/app")
        self.assertEqual(self.skills(".claude"), NOMES)
        self.assertIn("não existe", self.roda(str(self.t / "nada"), "--sim", ok=False))
        self.assertIn("não a do instalador", self.roda(str(AQUI), "--sim", ok=False))

    def test_conferir_acha_o_que_falta(self):
        self.assertIn("não estão instaladas", self.roda("--conferir", ok=False))
        self.roda("--para", "claude", "--sim")
        shutil.rmtree(self.p / ".claude/skills/color-check")
        self.assertIn("faltam", self.roda("--conferir", ok=False))
        self.roda("--sim")
        (self.p / ".skill-cores/config.toml").write_text("tone = ", encoding="utf-8")
        self.assertIn("corrija à mão", self.roda("--conferir", ok=False))

    @unittest.skipUnless(os.name == "posix" and shutil.which("uv"), "só em Linux e macOS, com uv")
    def test_pelo_pacote_publicado(self):
        """Como a pessoa usa: o script chega pela entrada padrão e baixa o pacote."""
        pacote = AQUI / "dist/skill-cores.tar.gz"
        if not pacote.exists():
            self.skipTest("rode package.py antes")
        env = {**os.environ, "SKILL_CORES_VERSAO": "", "SKILL_CORES_PACOTE": pacote.as_uri()}
        r = subprocess.run(["sh", "-s", "--", "--para", "todos", "--sim"], cwd=self.p, input=(AQUI / "install.sh").read_bytes(), capture_output=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout.decode() + r.stderr.decode())
        self.assertEqual((self.skills(".claude"), self.skills(".agents")), (NOMES, NOMES))


if __name__ == "__main__":
    unittest.main()
