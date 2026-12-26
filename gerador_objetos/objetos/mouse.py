# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import curva

CORPO, ESCURO, RODA, LUZ = range(4)


def criar_geometria(comprimento, largura, altura, fio, comprimento_fio, luz):
    """Mouse com os botões virados para +Y, longe de quem usa."""
    c, w = comprimento / 2, largura / 2
    h = min(altura, comprimento * 0.6, largura * 0.9)
    base = h * 0.16  # altura da lateral reta
    m = Montagem()
    n = 48

    def meia_largura(t):
        """t vai de -1 (palma) a 1 (botões): cintura no meio, para os dedos."""
        return w * curva(((-1, 0.96), (-0.45, 1.0), (0.2, 0.88), (0.7, 0.92), (1, 0.93)), t)

    def ponto(a, s=1.0):
        # Superelipse: mais cheia que uma elipse.
        cx, sy = cos(a), sin(a)
        x = abs(cx) ** 0.72 * (1 if cx >= 0 else -1)
        y = abs(sy) ** 0.72 * (1 if sy >= 0 else -1)
        return meia_largura(y) * x * s, c * y * s

    def corcova(y):
        return (h - base) * curva(((-1, 0.72), (-0.35, 1.0), (0.3, 0.86), (1, 0.42)), y / c)

    def cima(x, y):
        """Altura da superfície em um ponto de dentro do contorno."""
        s = min(1.0, max(abs(x) / max(meia_largura(y / c), 1e-6), abs(y) / c))
        return base + corcova(y) * (1 - s ** 2.6) ** 0.5

    angulos = [2 * pi * k / n for k in range(n)]

    def anel(s, z):
        return [(*ponto(a, s), z) for a in angulos]

    aneis = [anel(0.4, 0.0), anel(0.9, 0.0), anel(0.95, base * 0.12), anel(1.0, base * 0.6)]
    for s in (1.0, 0.985, 0.95, 0.88, 0.76, 0.6, 0.42, 0.22, 0.08):
        aneis.append([(x, y, base + corcova(y) * (1 - s ** 2.6) ** 0.5)
                      for x, y in (ponto(a, s) for a in angulos)])
    m.aneis(aneis, CORPO)

    # Risco entre os botões e a divisa com a palma, quase rentes à superfície.
    fino = w * 0.035
    ys = [c * k for k in (0.05, 0.2, 0.35, 0.5, 0.65, 0.78, 0.88, 0.94)]
    m.haste([(0.0, y, cima(0.0, y) - fino * 0.15) for y in ys], (1.0, 0.0, 0.0), fino, fino,
            ESCURO, 2)
    yd = c * 0.05
    xs = [meia_largura(0.05) * k for k in (-0.93, -0.8, -0.55, -0.25, 0.25, 0.55, 0.8, 0.93)]
    m.haste([(x, yd, cima(x, yd) - fino * 0.15) for x in xs], (0.0, 1.0, 0.0), fino, fino,
            ESCURO, 2)

    # Roda, com um rasgo escuro em volta.
    r = min(h * 0.3, c * 0.2)
    yr = c * 0.5
    zr = cima(0.0, yr) - r * 0.62
    grossa = w * 0.11
    perfil = [(r * 0.3, -grossa), (r * 0.9, -grossa), (r, -grossa * 0.6), (r, grossa * 0.6),
              (r * 0.9, grossa), (r * 0.3, grossa)]
    m.disco(perfil, 0.0, 0.0, 0.0, RODA, lados=28)
    verts, faces, material = m.partes.pop()
    m.partes.append(([(b, yr + d, zr + a) for d, a, b in verts], faces, material))
    y0, y1 = yr - r * 1.05, yr + r * 1.05
    m.haste([(0.0, y, cima(0.0, y) - grossa * 0.45)
             for y in (y0, (2 * y0 + y1) / 3, (y0 + 2 * y1) / 3, y1)], (1.0, 0.0, 0.0),
            grossa * 2.9, grossa * 1.1, ESCURO, 2)
    # Botão pequeno atrás da roda e faixa de luz na lateral de trás.
    yb = c * 0.17
    zb = cima(0.0, yb)
    m.almofada((-w * 0.08, yb - c * 0.06, zb - h * 0.03), (w * 0.08, yb + c * 0.06, zb + h * 0.03),
               h * 0.02, ESCURO)
    if luz:
        trecho = [ponto(pi + pi * k / 24, 0.992) for k in range(4, 21)]
        linha = [(x, y, base * 0.9) for x, y in trecho]
        m.haste(linha, (0.0, 0.0, 1.0), h * 0.05, h * 0.05, LUZ, 1)

    if fio:
        raio = 0.0016
        y, k = c * 0.96, comprimento_fio
        m.haste([(0.0, y, base * 0.7), (0.0, y + k * 0.12, base * 0.4), (0.0, y + k * 0.3, raio),
                 (0.0, y + k * 0.65, raio), (0.0, y + k, raio)],
                (1.0, 0.0, 0.0), raio * 2, raio * 2, ESCURO, 6)
    return m.terminar()


class MESH_OT_objetos_mouse(ObjetoBase, bpy.types.Operator):
    """Adiciona um mouse, com os botões virados para +Y"""
    bl_idname = "mesh.objetos_mouse"
    bl_label = "Mouse"

    icone = 'MOUSE_LMB'
    acabamento = ("cor", "cor_roda", "cor_luz", "suavizacao")

    comprimento: medida("Comprimento", 0.118, 0.06, 0.2)
    largura: medida("Largura", 0.064, 0.035, 0.12)
    altura: medida("Altura", 0.038, 0.015, 0.08)
    luz: BoolProperty(name="Faixa de luz", default=False)
    fio: BoolProperty(name="Com fio", default=False)
    comprimento_fio: medida("Comprimento do fio", 0.25, 0.1, 1)
    cor: prop_cor((0.035, 0.036, 0.04, 1.0))
    cor_roda: prop_cor((0.75, 0.2, 0.05, 1.0), "Cor da roda")
    cor_luz: prop_cor((0.05, 0.45, 1.0, 1.0), "Cor da luz")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        return (("Mouse", ("comprimento", "largura", "altura", "luz", "fio",
                           *(("comprimento_fio",) if self.fio else ()))),)

    def gerar(self):
        return criar_geometria(self.comprimento, self.largura, self.altura, self.fio,
                               self.comprimento_fio, self.luz)

    def materiais(self):
        return [
            criar_material("Corpo do mouse", self.cor, rugosidade=0.4),
            criar_material("Frestas", (0.006, 0.006, 0.007, 1.0), rugosidade=0.6),
            criar_material("Roda do mouse", self.cor_roda, rugosidade=0.6),
            criar_material("Luz do mouse", self.cor_luz, emissao=3.0),
        ]
