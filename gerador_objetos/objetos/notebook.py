# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular
from .computador import criar_tela

CORPO, TELA, TECLA, ESCURO = range(4)

FILEIRAS = ((1,) * 14, (1,) * 13 + (1.5,), (1.5, *(1,) * 12, 1), (1.75, *(1,) * 11, 1.75),
            (2.25, *(1,) * 10, 2.25), (1, 1, 1, 1.25, 5, 1.25, 1, 1, 1, 1))


def criar_geometria(polegadas, abertura):
    diagonal = polegadas * 0.0254
    tela_x, tela_y = diagonal * 0.848, diagonal * 0.53  # 16:10
    b = 0.006
    larg, prof = tela_x + 2 * b, tela_y + 2 * b + 0.012
    meio, raio = larg / 2, 0.011
    base, tampa = 0.011, 0.0055
    pe = 0.0015
    m = Montagem()

    def bloco(z0, z1, y0, y1, material, destino):
        c = min(0.0012, (z1 - z0) * 0.25)

        def anel(folga, z):
            return anel_retangular(0.0, (y0 + y1) / 2, meio - folga, (y1 - y0) / 2 - folga, raio, z)

        dentro = prof * 0.3
        destino.aneis([anel(dentro, z0), anel(c * 1.5, z0), anel(0.0, z0 + c), anel(0.0, z1 - c),
                       anel(c, z1), anel(dentro, z1)], material)

    # Base, com o teclado rebaixado e o touchpad.
    bloco(pe, pe + base, -prof / 2, prof / 2, CORPO, m)
    topo = pe + base
    for sx in (-1, 1):
        for y in (-prof * 0.42, prof * 0.42):
            m.disco([(0.002, 0.0), (0.005, 0.0), (0.005, pe * 1.3), (0.002, pe * 1.3)],
                    sx * meio * 0.86, y, 0.0, ESCURO, lados=12)
    kx = min(meio * 0.87, 0.14)
    ky1 = prof / 2 - prof * 0.1
    passo_y = prof * 0.081
    ky0 = ky1 - 6 * passo_y
    m.caixa((-kx - 0.002, ky0 - 0.002, topo - 0.001), (kx + 0.002, ky1 + 0.002, topo + 0.0002),
            ESCURO, 0.0004)
    for linha, larguras in enumerate(FILEIRAS):
        unidade = 2 * kx / sum(larguras)
        x, f = -kx, 0.0011
        for w in larguras:
            y1 = ky1 - linha * passo_y
            m.caixa((x + f, y1 - passo_y + f, topo), (x + w * unidade - f, y1 - f, topo + 0.0014),
                    TECLA, 0.0004)
            x += w * unidade
    tx, ty0, ty1 = larg * 0.2, -prof / 2 + prof * 0.045, ky0 - prof * 0.045
    m.caixa((-tx - 0.0004, ty0 - 0.0004, topo - 0.001), (tx + 0.0004, ty1 + 0.0004, topo + 0.0001),
            ESCURO, 0.0001)
    m.caixa((-tx, ty0, topo - 0.001), (tx, ty1, topo + 0.0003), CORPO, 0.0002)

    # Tampa: criada fechada sobre a base e depois aberta em torno da dobradiça.
    t = Montagem()
    z0, z1 = 0.0, tampa
    bloco(z0, z1, -prof, 0.0, CORPO, t)
    t.caixa((-meio + 0.003, -prof + 0.003, z0 - 0.0004), (meio - 0.003, -0.004, z0 + 0.001), ESCURO,
            0.0003)
    y1 = -prof + b + tela_y
    t.caixa((-tela_x / 2, -prof + b, z0 - 0.0007), (tela_x / 2, y1, z0 + 0.0005), TELA, 0.0001)
    t.disco([(0.0006, -0.0008), (0.0014, -0.0008), (0.0014, 0.0), (0.0006, 0.0)], 0.0,
            -prof + b * 0.55, z0, CORPO, lados=12)
    yd, zd = prof / 2 - 0.002, topo + 0.0022
    c, s = cos(abertura), sin(abertura)
    for verts, faces, material in t.partes:
        m.partes.append(([(x, yd + y * c + z * s, zd - y * s + z * c) for x, y, z in verts], faces,
                         material))
    # Dobradiça.
    for lado in (-1, 1):
        x = lado * meio * 0.62
        aneis = [[(x + dx, yd + 0.0028 * k * cos(a), zd + 0.0028 * k * sin(a))
                  for a in (2 * pi * i / 16 for i in range(16))]
                 for dx, k in ((-0.02, 0.4), (-0.02, 0.9), (-0.0195, 1.0), (0.0195, 1.0),
                               (0.02, 0.9), (0.02, 0.4))]
        m.aneis(aneis, ESCURO)
    return m.terminar()


class MESH_OT_objetos_notebook(ObjetoBase, bpy.types.Operator):
    """Adiciona um notebook, com a frente virada para -Y"""
    bl_idname = "mesh.objetos_notebook"
    bl_label = "Notebook"

    icone = 'DESKTOP'
    acabamento = ("ligado", "cor", "cor_teclas", "suavizacao")
    grupos = (
        ("Notebook", ("polegadas", "abertura")),
    )

    polegadas: FloatProperty(name="Polegadas", description="Diagonal da tela", default=14.0,
                             min=10.0, max=18.0, precision=1)
    abertura: FloatProperty(name="Abertura da tampa", default=radians(110), min=0.0,
                            max=radians(175), subtype='ANGLE')
    ligado: BoolProperty(name="Ligado", description="Acende a tela", default=True)
    cor: prop_cor((0.42, 0.43, 0.45, 1.0))
    cor_teclas: prop_cor((0.02, 0.02, 0.022, 1.0), "Cor das teclas")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.polegadas, self.abertura)

    def materiais(self):
        return [
            criar_material("Alumínio do notebook", self.cor, metalico=1.0, rugosidade=0.38),
            criar_tela(self.ligado),
            criar_material("Teclas", self.cor_teclas, rugosidade=0.5),
            criar_material("Partes escuras", (0.012, 0.012, 0.013, 1.0), rugosidade=0.4),
        ]
