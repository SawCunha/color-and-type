#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Instala as skills de cores e tipografia em um projeto, para Claude Code, OpenCode e Antigravity (agy).

  sh install.sh                              no projeto da pasta atual
  sh install.sh PASTA                        em outra pasta
  sh install.sh PASTA --para claude,agy      escolhe os agentes
  sh install.sh PASTA --simular              só mostra o que faria
  sh install.sh PASTA --conferir             diz se está tudo certo, sem mudar nada
  sh install.sh PASTA --remover              desfaz a instalação

Rodar de novo atualiza e mantém as escolhas da última vez.

O que ele faz, tudo dentro do projeto:
  .claude/skills/ e CLAUDE.md      as skills e um bloco de instrução, para o Claude Code
  .agents/skills/ e AGENTS.md      o mesmo, para OpenCode e Antigravity
  .skill-cores/install.json        versão e escolhas, para atualizar e remover direito
  .skill-cores/config.toml         as cores e as fontes escolhidas para este projeto
  .gitignore                       deixa fora do git as cópias das skills que você editou

Não mexe em mais nada do projeto.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import shutil
import stat
import sys
import tomllib

AQUI = pathlib.Path(__file__).resolve().parent
ORIGEM = AQUI / "skills"
VERSAO = (AQUI / "VERSION").read_text(encoding="utf-8").strip()
INICIO, FIM = "<!-- skill-cores:inicio -->", "<!-- skill-cores:fim -->"
BLOCO = f"""{INICIO}
## Color and typography skills
For any work that chooses, changes or tests colors, load the skill for it before acting: `color-palette` finds a combination, `color-game` applies it to a game, `color-site` to a site or app, `color-check` tests colors or a screenshot.
For fonts, text sizes, subtitles or the license of a font, load `typography`. To create a font or add missing accents, `font-maker`.
The palette and fonts already chosen for this project are in `.skill-cores/config.toml`. Do not replace them unless the user asks.
{FIM}
"""
# OpenCode e Antigravity leem .agents/skills no projeto; o Claude Code só lê .claude/skills
AGENTES = {
    "claude": ("Claude Code", ".claude/skills", "CLAUDE.md"),
    "opencode": ("OpenCode", ".agents/skills", "AGENTS.md"),
    "agy": ("Antigravity (agy)", ".agents/skills", "AGENTS.md"),
}
CONFIG = """# Cores e fontes deste projeto. As skills leem este arquivo antes de sugerir qualquer coisa.
# Vazio = ainda não escolhido. A IA preenche quando você aprova.

[palette]
tone = ""    # "print" (suave, perto do livro) ou "vivid" (saturado, só volume 1)
game = ""    # combinação do jogo, como "194" ou "v2-15"
site = ""    # combinação do site ou app
brand = ""   # cor da marca que não pode mudar, como "#6b2d5c"

[type]
title = ""     # fonte dos títulos, como "Young Serif"
text = ""      # fonte dos textos
numbers = ""   # fonte dos números do jogo, se for outra
"""
COMENTARIO = "# Skills de cores: refaça com o instalador"
IGNORAR = ".skill-cores/previous/"


def raiz_do_projeto(pasta):
    """A pessoa pode estar em src/ ou Assets/. Sobe até a instalação, o projeto de jogo ou o repositório git."""
    casa = pathlib.Path.home()
    for p in (pasta, *pasta.parents):
        if p == casa:
            break
        if (p / ".skill-cores").is_dir() or (p / ".git").exists() or (p / "ProjectSettings" / "ProjectVersion.txt").is_file() or (p.is_dir() and any(p.glob("*.uproject"))):
            return p
    return pasta


def perguntar(texto):
    """Pergunta mesmo com 'curl | sh', em que a entrada padrão é o próprio script. None se não há terminal."""
    try:
        if sys.stdin and sys.stdin.isatty():
            return input(texto).strip()
        if os.name == "posix":
            with open("/dev/tty", "r+b", buffering=0) as t:
                t.write(texto.encode())
                return t.readline().decode(errors="ignore").strip()
    except (OSError, EOFError):
        pass
    return None


def agentes(texto):
    nomes = list(AGENTES) if texto.strip() == "todos" else [x.strip().lower() for x in texto.split(",") if x.strip()]
    if not nomes or set(nomes) - set(AGENTES):
        raise argparse.ArgumentTypeError(f"use {', '.join(AGENTES)} ou todos, separados por vírgula")
    return [n for n in AGENTES if n in nomes]


def escolher_agentes(raiz, calado):
    """Sugere os que estão no computador ou já usados no projeto e deixa a pessoa trocar."""
    pistas = {"claude": (".claude", "CLAUDE.md"), "opencode": (".opencode", "opencode.json", "opencode.jsonc"), "agy": (".agents", "GEMINI.md")}
    achados = [n for n in AGENTES if shutil.which(n) or any((raiz / x).exists() for x in pistas[n])] or ["claude"]
    if calado:
        return achados
    print("\nPara quais agentes instalar?")
    for n, (nome, (titulo, pasta, _)) in enumerate(AGENTES.items(), 1):
        print(f"  {n}. {titulo:<18} {pasta}{'   (achei aqui)' if nome in achados else ''}")
    padrao = ",".join(str(list(AGENTES).index(x) + 1) for x in achados)
    while r := perguntar(f"Números separados por vírgula (Enter = {padrao}): "):
        ns = r.replace(",", " ").split()
        if ns and all(x.isdigit() and 1 <= int(x) <= len(AGENTES) for x in ns):
            return [x for n, x in enumerate(AGENTES, 1) if str(n) in ns]
    return achados


def ler(p):
    """Texto com o fim de linha que a pessoa usa, para não reescrever o arquivo inteiro no git."""
    if not p.exists():
        return "", "\n"
    t = p.read_bytes().decode("utf-8")
    return t.replace("\r\n", "\n"), "\r\n" if "\r\n" in t else "\n"


def impressao(pasta):
    """Resumo do conteúdo. Ignora CRLF, porque o git do Windows troca o fim de linha ao clonar."""
    h = hashlib.sha256()
    for f in sorted((f for f in pasta.rglob("*") if f.is_file() and "__pycache__" not in f.parts), key=lambda f: f.relative_to(pasta).as_posix()):
        h.update(f.relative_to(pasta).as_posix().encode() + b"\0")
        h.update(hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).digest())
    return h.hexdigest()[:16]


def apagar(pasta):
    def solta(funcao, caminho, _):  # no Windows, alguns arquivos são só de leitura
        os.chmod(caminho, stat.S_IWRITE)
        funcao(caminho)
    shutil.rmtree(pasta, onerror=solta)


class Instalador:
    def __init__(self, raiz, simular):
        self.raiz, self.simular = raiz, simular
        self.base = raiz / ".skill-cores"
        self.anterior = self.base / "previous" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.ficha, self.config = self.base / "install.json", self.base / "config.toml"
        self.antes = {}
        if self.ficha.exists():
            try:
                d = json.loads(self.ficha.read_text(encoding="utf-8"))
                self.antes = d if isinstance(d, dict) and isinstance(d.get("skills"), dict) and isinstance(d.get("para"), list) and not set(d["para"]) - set(AGENTES) else {}
            except ValueError:
                pass
            if not self.antes:
                print(f"  Aviso: {self.rel(self.ficha)} está ilegível. Vou tratar como primeira instalação.")
        self.instaladas = {p: dict(s) for p, s in self.antes.get("skills", {}).items()}

    def diz(self, acao, alvo):
        print(f"  {'faria: ' if self.simular else ''}{acao:<10} {alvo}")

    def rel(self, p):
        return p.relative_to(self.raiz).as_posix()

    def retirar(self, onde, nome):
        """Tira uma skill do projeto. Se a pessoa a editou, guarda em 'previous'."""
        pasta = self.raiz / onde / nome
        if impressao(pasta) == self.instaladas.get(onde, {}).get(nome):
            if not self.simular:
                apagar(pasta)
            return
        self.diz("guardada", f"{self.rel(pasta)}, que tinha mudanças (em {self.rel(self.anterior)})")
        if not self.simular:
            destino = self.anterior / self.rel(pasta)
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(pasta), str(destino))

    def copiar(self, onde, fontes):
        """Deixa em 'onde' as skills de 'fontes', sem tocar nas que são da pessoa."""
        alvo, minhas, ficam = self.raiz / onde, self.instaladas.get(onde, {}), {}
        conta = {"nova": 0, "atualizada": 0, "igual": 0}
        for n, fonte in fontes.items():
            destino, novo = alvo / n, impressao(fonte)
            if not destino.exists():
                conta["nova"] += 1
            elif impressao(destino) == novo:
                conta["igual"] += 1
                ficam[n] = novo
                continue
            elif n in minhas:
                self.retirar(onde, n)
                conta["atualizada"] += 1
            else:
                print(f"  Aviso: {onde}/{n} já existia e é sua. Não mexi.")
                continue
            ficam[n] = novo
            if not self.simular:
                shutil.copytree(fonte, destino, ignore=shutil.ignore_patterns("__pycache__"))
        if fontes:
            self.diz("skills", f"{onde}: " + (", ".join(f"{q} {e}(s)" for e, q in conta.items() if q) or "nenhuma"))
        sobram = [n for n in minhas if n not in fontes and (alvo / n).is_dir()]
        for n in sobram:
            self.retirar(onde, n)
        if sobram:
            self.diz("retirada", f"{len(sobram)} de {onde}")
        self.instaladas[onde] = ficam
        if not ficam:
            del self.instaladas[onde]
            self.limpar(alvo, alvo.parent)

    def limpar(self, *pastas):
        """Tira as pastas que ficaram vazias, da mais funda para a mais rasa."""
        for p in pastas:
            if not self.simular and p.is_dir() and not any(p.iterdir()):
                p.rmdir()

    def texto(self, caminho, novo, fim="\n"):
        velho, _ = ler(caminho)
        if novo == velho:
            if caminho.exists():
                self.diz("igual", self.rel(caminho))
            return
        if not novo.strip():
            self.diz("apagado", f"{self.rel(caminho)} (só tinha o que o instalador pôs)")
            if not self.simular:
                caminho.unlink()
            return
        self.diz("alterado" if velho else "criado", self.rel(caminho))
        if not self.simular:
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_bytes(novo.replace("\n", fim).encode("utf-8"))

    def instrucao(self, arquivo, por):
        """Põe, troca ou tira o nosso bloco. O resto do arquivo não muda."""
        p = self.raiz / arquivo
        t, fim = ler(p)
        i = t.find(INICIO)
        f = t.find(FIM, i)
        antes, depois = (t[:i], t[f + len(FIM):]) if i >= 0 and f >= 0 else (t, None)
        bloco = BLOCO
        if por and arquivo == "AGENTS.md":
            # Com AGENTS.md na pasta, o OpenCode deixa de ler o CLAUDE.md: aponte para ele se há regras da pessoa lá
            regras = ler(self.raiz / "CLAUDE.md")[0]
            if INICIO in regras and FIM in regras:
                regras = regras[: regras.index(INICIO)] + regras[regras.index(FIM) + len(FIM):]
            if regras.strip() and "CLAUDE.md" not in antes + (depois or ""):
                bloco = BLOCO.replace(FIM, "The other rules of this project are in `CLAUDE.md`. Read that file too.\n" + FIM)
        if depois is not None and por:
            t = antes + bloco.rstrip("\n") + depois
        elif depois is not None:
            t = "\n\n".join(x for x in (antes.rstrip("\n"), depois.strip("\n")) if x) + "\n"
        elif por:
            t = (t.rstrip("\n") + "\n\n" if t.strip() else "") + bloco
        self.texto(p, t, fim)

    def gitignore(self, por):
        p = self.raiz / ".gitignore"
        t, fim = ler(p)
        if por and IGNORAR not in t.splitlines():
            t = (t.rstrip("\n") + "\n\n" if t.strip() else "") + f"{COMENTARIO}\n{IGNORAR}\n"
        elif not por and IGNORAR in t.splitlines():
            t = "\n".join(x for x in t.splitlines() if x not in (IGNORAR, COMENTARIO)).rstrip("\n") + "\n"
        self.texto(p, t, fim)

    def anotar(self, para):
        d = {"versao": VERSAO, "para": para, "skills": self.instaladas}
        self.texto(self.ficha, json.dumps(d, ensure_ascii=False, indent=1) + "\n", ler(self.ficha)[1])


def sem_escolhas(p):
    """O arquivo ainda está como o instalador criou, nesta versão ou em outra: tudo vazio."""
    try:
        return not any(v for t in tomllib.loads(ler(p)[0]).values() for v in (t.values() if isinstance(t, dict) else [t]))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return False


def remover(i, sim):
    presentes = [(o, n) for o, s in i.instaladas.items() for n in s if (i.raiz / o / n).is_dir()]
    if not presentes and not i.base.exists():
        sys.exit(f"Nada para remover: as skills de cores não estão instaladas em {i.raiz}.")
    print(f"Vou tirar de {i.raiz}: {len(presentes)} pasta(s) de skill ({', '.join(i.instaladas) or 'nenhuma'}), o bloco do CLAUDE.md e do AGENTS.md e a linha do .gitignore.")
    print("Ficam: as paletas que você gerou, as escolhas em .skill-cores/config.toml e o que você editou (em .skill-cores/previous).")
    if not i.simular and not sim:
        r = perguntar("Remover? (s/N): ")
        if r is None:
            sys.exit("Erro: sem terminal para confirmar. Acrescente --sim.")
        if r.lower() not in ("s", "sim"):
            sys.exit("Cancelado. Nada foi mudado.")
    for o, n in presentes:
        i.retirar(o, n)
    i.diz("retirada", f"{len(presentes)} pasta(s) de skill")
    for arquivo in ("CLAUDE.md", "AGENTS.md"):
        i.instrucao(arquivo, False)
    i.gitignore(False)
    if i.simular:
        print("\nNada foi mudado. Rode sem --simular para remover.")
        return
    if i.config.exists() and sem_escolhas(i.config):
        i.config.unlink()
    elif i.config.exists():
        i.diz("mantido", f"{i.rel(i.config)}, que tem as suas escolhas")
    i.ficha.unlink(missing_ok=True)
    i.limpar(i.base, *(p for o in i.instaladas for p in (i.raiz / o, (i.raiz / o).parent)))
    print("\nRemovido. O uv e o Python continuam na sua pasta pessoal.")


def conferir(i):
    """Só lê. Sai com 1 se algo precisa de conserto."""
    ruins = []

    def ver(ok, certo, errado):
        print(f"  [{'ok' if ok else 'falta'}] {certo if ok else errado}")
        if not ok:
            ruins.append(errado)

    a = i.antes
    if not a:
        sys.exit(f"As skills de cores não estão instaladas em {i.raiz}.")
    print(f"Versão {a.get('versao')}, para {', '.join(AGENTES[x][0] for x in a['para'])}")
    ver(a.get("versao") == VERSAO, "versão em dia com este instalador", f"este instalador tem a versão {VERSAO}")
    for onde in dict.fromkeys(AGENTES[x][1] for x in a["para"]):
        skills = i.instaladas.get(onde, {})
        somem = [d.name for d in sorted(ORIGEM.iterdir()) if not (i.raiz / onde / d.name / "SKILL.md").is_file()]
        ver(not somem, f"skills em {onde}", f"skills que faltam em {onde}: {', '.join(somem)}")
        mudadas = [n for n, h in skills.items() if n not in somem and impressao(i.raiz / onde / n) != h]
        if mudadas:
            print(f"  [nota] editadas por você em {onde}: {', '.join(mudadas)}. Ao atualizar, a sua versão vai para {IGNORAR}")
    for arquivo in dict.fromkeys(AGENTES[x][2] for x in a["para"]):
        ver(INICIO in ler(i.raiz / arquivo)[0], f"bloco no {arquivo}", f"o bloco do {arquivo} sumiu")
    ver(i.config.is_file(), "arquivo de escolhas", f"{i.rel(i.config)} sumiu")
    if i.config.is_file():
        try:
            tomllib.loads(ler(i.config)[0])
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
            sys.exit(f"\nErro em {i.rel(i.config)}, corrija à mão: {e}")
    if ruins:
        sys.exit("\nRode o instalador de novo, sem --conferir, para consertar.")
    print("\nTudo certo.")


def main():
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8", line_buffering=True)
    p = argparse.ArgumentParser(prog="install", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pasta", nargs="?", help="pasta do projeto (padrão: o projeto da pasta atual)")
    p.add_argument("--para", type=agentes, metavar="AGENTES", help="claude, opencode, agy ou todos, separados por vírgula")
    m = p.add_mutually_exclusive_group()
    m.add_argument("--conferir", action="store_true", help="diz se a instalação está certa, sem mudar nada")
    m.add_argument("--remover", action="store_true", help="desfaz a instalação; as paletas ficam")
    p.add_argument("--simular", action="store_true", help="mostra o que faria, sem mudar nada")
    p.add_argument("--sim", action="store_true", help="não pergunta nada: usa as escolhas padrão")
    p.add_argument("--version", action="version", version=VERSAO)
    a = p.parse_args()

    if not ORIGEM.is_dir():
        sys.exit("Erro: a pasta 'skills' precisa estar ao lado do instalador. Extraia o zip inteiro.")
    pedida = pathlib.Path(a.pasta or ".").expanduser().resolve()
    raiz = pedida if a.pasta else raiz_do_projeto(pedida)  # pasta dita pela pessoa vale como está
    if raiz == AQUI:
        sys.exit("Erro: indique a pasta do seu projeto, não a do instalador.")
    if raiz == pathlib.Path.home():
        sys.exit("Erro: vá para a pasta do projeto ou indique-a. Esta é a sua pasta pessoal.")
    if not raiz.is_dir():
        sys.exit(f"Erro: a pasta {raiz} não existe.")
    i = Instalador(raiz, a.simular)
    if a.conferir:
        return conferir(i)
    if a.remover:
        return remover(i, a.sim)

    print(f"Projeto em {raiz}" + ("  (simulação)" if a.simular else ""))
    para = a.para or i.antes.get("para") or escolher_agentes(raiz, a.sim or a.simular)
    de = i.antes.get("versao")
    print(f"\nVersão {de + ' -> ' if de and de != VERSAO else ''}{VERSAO}, para {', '.join(AGENTES[x][0] for x in para)}")
    fontes = {d.name: d for d in sorted(ORIGEM.iterdir()) if (d / "SKILL.md").exists()}
    destinos = {AGENTES[x][1]: AGENTES[x][2] for x in para}
    for onde in dict.fromkeys([*destinos, *i.instaladas]):
        i.copiar(onde, fontes if onde in destinos else {})
    for arquivo in ("CLAUDE.md", "AGENTS.md"):
        i.instrucao(arquivo, arquivo in destinos.values())
    i.gitignore(True)
    if not i.config.exists():
        i.texto(i.config, CONFIG)
    i.anotar(para)
    if a.simular:
        print("\nNada foi mudado. Rode sem --simular para instalar.")
        return
    print(f'\nPronto. Abra {" ou ".join(AGENTES[x][0] for x in para)} em {raiz} e diga:\n  "Que cores e fontes combinam com este projeto? Mostra 3 opções de cada."')
    print(f"São {len(fontes)} skills: {', '.join(fontes)}. Chame qualquer uma pelo nome ou só peça o que quer.")
    print("Se já estava aberto, feche e abra de novo para ele ver as skills.")


if __name__ == "__main__":
    main()
