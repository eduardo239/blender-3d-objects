# SPDX-License-Identifier: GPL-3.0-or-later
"""Livros para a estante e para cima das mesas."""

from math import cos, sin

from .base import criar_material
from .geometria import caixa

CORES = ((0.32, 0.05, 0.04, 1.0), (0.05, 0.13, 0.22, 1.0), (0.08, 0.17, 0.11, 1.0),
         (0.7, 0.62, 0.48, 1.0), (0.62, 0.33, 0.09, 1.0), (0.035, 0.035, 0.04, 1.0),
         (0.5, 0.47, 0.43, 1.0))
# Materiais, a partir do índice que cada objeto escolher: papel, dourado e as capas.
PAPEL, DOURADO, CAPAS = range(3)
QUANTOS = CAPAS + len(CORES)


def criar_materiais():
    return [
        criar_material("Papel", (0.72, 0.66, 0.54, 1.0), rugosidade=0.8),
        criar_material("Letras douradas", (0.7, 0.48, 0.2, 1.0), metalico=1.0, rugosidade=0.35),
        *(criar_material(f"Capa {i + 1}", cor, rugosidade=0.55) for i, cor in enumerate(CORES)),
    ]


def livro_em_pe(m, x, y, z, grosso, fundo, alto, cor, primeiro, faixa=False, tomba=0.0):
    """Livro com a lombada em y, virada para -Y, e o canto de baixo em x.

    tomba deita o livro para a esquerda, em radianos."""
    capa = min(0.002, grosso * 0.15)
    pecas = [(caixa((0.0, 0.0, 0.0), (grosso, fundo, alto - 0.002), 0.0012), CAPAS + cor),
             (caixa((capa, 0.004, alto - 0.006), (grosso - capa, fundo - 0.003, alto), 0.0008),
              PAPEL)]
    if faixa:
        for t in (0.16, 0.78):
            pecas.append((caixa((grosso * 0.12, -0.0006, alto * t),
                                 (grosso * 0.88, 0.002, alto * t + 0.006), 0.0003), DOURADO))
    c, s = cos(tomba), sin(tomba)
    for (verts, faces), material in pecas:
        m.partes.append(([(x + a * c - h * s, y + b, z + h * c + a * s) for a, b, h in verts],
                         faces, primeiro + material))


def livro_deitado(m, x, y, z, largo, fundo, grosso, cor, primeiro, giro=0.0):
    """Livro deitado, centrado em (x, y), com a lombada virada para -Y antes do giro."""
    capa = min(0.003, grosso * 0.15)
    a, b = largo / 2, fundo / 2
    c, s = cos(giro), sin(giro)
    for minimo, maximo, material in (
        ((-a, -b, 0.0), (a, b, capa), CAPAS + cor),
        ((-a, -b, grosso - capa), (a, b, grosso), CAPAS + cor),
        ((-a, -b, capa * 0.5), (a, -b + capa, grosso - capa * 0.5), CAPAS + cor),
        ((-a + 0.004, -b + capa * 0.5, capa * 0.8), (a - 0.004, b - 0.004, grosso - capa * 0.8),
         PAPEL),
    ):
        verts, faces = caixa(minimo, maximo, 0.001)
        m.partes.append(([(x + p * c - q * s, y + p * s + q * c, z + h) for p, q, h in verts],
                         faces, primeiro + material))
