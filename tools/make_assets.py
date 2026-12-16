#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) a partir da saída
REAL de `./bin/ara938 demo` — agentes, conflitos e vereditos parseados
na hora. Cena: sala de conselho vista de cima (mesa oval, cadeiras
nomeadas) e a ata ao lado. Simulação rotulada, como no resto do agente."""
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460
FD = "/usr/share/fonts/truetype/dejavu/"


def fonte(nome, tam):
    return ImageFont.truetype(FD + nome, tam)


SERIF_B = lambda t: fonte("DejaVuSerif-Bold.ttf", t)  # noqa: E731
SERIF = lambda t: fonte("DejaVuSerif.ttf", t)  # noqa: E731
MONO = lambda t: fonte("DejaVuSansMono.ttf", t)  # noqa: E731
MONO_B = lambda t: fonte("DejaVuSansMono-Bold.ttf", t)  # noqa: E731


def ler_demo():
    saida = subprocess.run([str(RAIZ / "bin" / "ara938"), "demo"],
                           capture_output=True, text=True, check=True, cwd=RAIZ).stdout
    trecho = saida.split("acoes:")[0]
    agentes = re.findall(r"^  (\w+): (.+)$", trecho, re.M)
    conflitos = re.search(r"^conflitos: (\d+)$", saida, re.M)
    trilha = re.findall(r"^  (P-\d+) (\S+): .*veredito (\w+)$", saida, re.M)
    placar = {chave: re.search(rf"^propostas_{chave}: (\d+)$", saida, re.M)
              for chave in ("aprovadas", "pendentes", "rejeitadas")}
    if not agentes or not conflitos or not trilha or not all(placar.values()):
        sys.exit("demo inesperada: não consegui parsear agentes/conflitos/ata")
    return {
        "agentes": agentes,
        "conflitos": int(conflitos.group(1)),
        "trilha": trilha,
        "placar": {k: int(v.group(1)) for k, v in placar.items()},
    }


COR_VEREDITO = {"aprovada": (46, 111, 94), "pendente": (168, 132, 44),
                "rejeitada": (176, 58, 46)}


def cena(dados, reveladas=None, destaque=None):
    """reveladas: nº de linhas da ata visíveis; destaque: cadeira acesa."""
    if reveladas is None:
        reveladas = len(dados["trilha"])
    img = Image.new("RGB", (L, A), (43, 28, 16))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, L, 122):  # painéis de madeira
        d.line([(x, 0), (x, A)], fill=(30, 19, 8), width=4)
    d.rounded_rectangle([180, 12, 640, 66], 6, fill=(138, 106, 47),
                        outline=(201, 164, 78), width=3)
    d.text((410, 32), "SALA DE CONSELHO · ARA 938", font=SERIF_B(19),
           fill=(255, 246, 216), anchor="mm")
    d.text((410, 54), "Governança de Agentes — simulação, conselho fictício",
           font=SERIF(12), fill=(244, 227, 174), anchor="mm")

    # tapete verde + mesa oval de mogno, vista de cima
    d.rounded_rectangle([24, 82, 452, 424], 10, fill=(39, 68, 53),
                        outline=(201, 164, 78), width=3)
    cx, cy = 238, 258
    d.ellipse([cx - 132, cy - 88, cx + 132, cy + 88], fill=(78, 42, 18),
              outline=(46, 23, 7), width=5)
    d.ellipse([cx - 116, cy - 74, cx + 116, cy + 74], fill=(110, 63, 32),
              outline=(201, 164, 78), width=2)
    d.text((cx, cy - 12), "CONSELHO", font=SERIF_B(15), fill=(244, 227, 174),
           anchor="mm")
    d.text((cx, cy + 12), f"{dados['conflitos']} conflitos na parede",
           font=MONO(11), fill=(230, 210, 154), anchor="mm")

    for i, (nome, papeis) in enumerate(dados["agentes"]):
        ang = -math.pi / 2 + i * 2 * math.pi / len(dados["agentes"])
        x, y = cx + math.cos(ang) * 172, cy + math.sin(ang) * 128
        acesa = destaque is not None and i == destaque % len(dados["agentes"])
        fundo = (110, 50, 38) if acesa else (61, 90, 67)
        d.rounded_rectangle([x - 47, y - 24, x + 47, y + 24], 10, fill=fundo,
                            outline=(34, 57, 42), width=3)
        d.rounded_rectangle([x - 34, y - 18, x + 34, y + 2], 3, fill=(201, 164, 78))
        d.text((x, y - 8), nome, font=SERIF_B(12), fill=(58, 42, 8), anchor="mm")
        papel = papeis.replace(", ", " · ")
        d.text((x, y + 13), papel, font=SERIF(9.5), fill=(233, 220, 184),
               anchor="mm")

    # ata pautada à direita
    x0, y0, x1, y1 = 472, 82, 796, 424
    d.rectangle([x0 + 5, y0 + 6, x1 + 5, y1 + 6], fill=(0, 0, 0, 90))
    d.rectangle([x0, y0, x1, y1], fill=(251, 243, 218))
    for y in range(y0 + 34, y1 - 8, 28):
        d.line([(x0 + 8, y), (x1 - 8, y)], fill=(217, 203, 164), width=1)
    d.line([(x0 + 30, y0 + 6), (x0 + 30, y1 - 6)], fill=(217, 138, 122), width=2)
    d.text(((x0 + x1) / 2, y0 + 18), "ATA — TRILHA DE RESPONSABILIDADE",
           font=SERIF_B(12.5), fill=(122, 92, 46), anchor="mm")
    for i, (pid, acao, veredito) in enumerate(dados["trilha"][:reveladas]):
        y = y0 + 52 + i * 46
        d.text((x0 + 40, y), f"{pid} · {acao}", font=MONO_B(12),
               fill=(61, 42, 22))
        cor = COR_VEREDITO[veredito]
        d.rounded_rectangle([x1 - 118, y + 16, x1 - 16, y + 38], 4,
                            outline=cor, width=2)
        d.text((x1 - 67, y + 27), veredito.upper(), font=SERIF_B(11),
               fill=cor, anchor="mm")
    p = dados["placar"]
    d.text((24, A - 20),
           f"ata: {p['aprovadas']} aprovadas · {p['pendentes']} pendentes · "
           f"{p['rejeitadas']} rejeitadas · só nesta máquina · 127.0.0.1:9380",
           font=MONO(12), fill=(205, 189, 141))
    return img


def main():
    dados = ler_demo()
    cena(dados).save(RAIZ / "assets" / "print.png")
    quadros = []
    total = len(dados["trilha"])
    for i in range(12):
        # a ata é lida linha a linha e a palavra passa de cadeira em cadeira
        reveladas = min(total, 1 + i * total // 10)
        quadros.append(cena(dados, reveladas=reveladas, destaque=i))
    quadros[0].save(RAIZ / "assets" / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: print.png e demo.gif (12 quadros)")


if __name__ == "__main__":
    main()
