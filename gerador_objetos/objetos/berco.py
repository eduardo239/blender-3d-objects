# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..rotacao import girar_anel
from ..texturas import MADEIRAS, prop_textura

(MADEIRA_X, MADEIRA_Y, MADEIRA_Z, COLCHAO, MANTA, ENFEITE_A, ENFEITE_B, FIO) = range(8)


def barra(m, x, y, z0, z1, raio):
    c = raio * 0.5
    m.disco([(raio * 0.4, z0), (raio, z0), (raio, z0 + c), (raio, z1 - c), (raio, z1),
             (raio * 0.4, z1)], x, y, 0.0, MADEIRA_Z, lados=10)


def criar_mobile(m, x, y, altura):
    """Haste presa na cabeceira com um aro e enfeites pendurados."""
    topo = altura + 0.52
    cx = x + 0.36
    m.haste([(x, y, altura - 0.12), (x, y, altura + 0.15), (x, y, topo - 0.12),
             (x + 0.05, y, topo - 0.03), (x + 0.14, y, topo), (cx - 0.06, y, topo),
             (cx, y, topo - 0.02)], (0.0, 1.0, 0.0), 0.014, 0.014, MADEIRA_Z, 4)
    m.caixa((x - 0.025, y - 0.022, altura - 0.14), (x + 0.02, y + 0.022, altura - 0.06), MADEIRA_Z,
            0.004)
    aro, za = 0.13, topo - 0.12
    contorno = [(aro + 0.005 * cos(a), 0.005 * sin(a))
                for a in (2 * pi * k / 8 for k in range(8))]
    verts, faces = girar_anel(contorno, 32)
    m.partes.append(([(cx + a, y + b, za + h) for a, b, h in verts], faces, MADEIRA_X))
    for i in range(3):
        a = 2 * pi * i / 3 + 0.3
        c, s = cos(a), sin(a)
        m.haste([(cx + k * c, y + k * s, topo - 0.022 + (za - topo + 0.022) * k / aro)
                 for k in (0.0, aro / 2, aro)], (-s, c, 0.0), 0.002, 0.002, FIO, 1)
    for i in range(6):
        a = 2 * pi * i / 6
        px, py = cx + aro * cos(a), y + aro * sin(a)
        desce = 0.1 if i % 2 else 0.15
        r = 0.022 if i % 2 else 0.027
        m.haste([(px, py, za), (px, py, za - desce / 2), (px, py, za - desce)], (1.0, 0.0, 0.0),
                0.002, 0.002, FIO, 1)
        zc = za - desce - r * 0.9
        if i % 2:
            m.disco([(r * 0.15, zc - r)] + [(r * cos(t), zc + r * sin(t))
                                            for t in (-1.2, -0.8, -0.4, 0.0, 0.4, 0.8, 1.2)]
                    + [(r * 0.15, zc + r)], px, py, 0.0, ENFEITE_A, lados=16)
        else:  # nuvem
            for dx, dz, k in ((-0.9, -0.15, 0.62), (0.0, 0.0, 0.95), (0.9, -0.15, 0.62)):
                q = r * k
                m.disco([(q * 0.15, -q)] + [(q * cos(t), q * sin(t))
                                            for t in (-1.2, -0.7, -0.2, 0.3, 0.8, 1.2)]
                        + [(q * 0.15, q)], px + dx * r, py, zc + dz * r, ENFEITE_B, lados=14)


def criar_geometria(comprimento, largura, altura, colchao_alt, mobile, manta):
    meio, p = comprimento / 2, largura
    t = 0.045
    m = Montagem()
    cama = min(colchao_alt, altura - 0.25)
    espessura = min(0.11, cama * 0.35)
    estrado = cama - espessura
    baixo = max(0.08, estrado - 0.09)  # trave de baixo das grades
    topo = altura - 0.012

    for x in (-meio, meio - t):
        for y in (-p, -t):
            m.caixa((x, y, 0.0), (x + t, y + t, altura), MADEIRA_Z, 0.008)
    dx, dy = meio - t * 0.8, p - t * 1.6
    for y in (-p + t / 2, -t / 2):
        for z, h in ((baixo, 0.06), (topo - 0.045, 0.045)):
            m.caixa((-dx, y - 0.013, z), (dx, y + 0.013, z + h), MADEIRA_X, 0.006)
    for x in (-meio + t / 2, meio - t / 2):
        for z, h in ((baixo, 0.06), (topo - 0.045, 0.045)):
            m.caixa((x - 0.013, -p + t * 0.8, z), (x + 0.013, -t * 0.8, z + h), MADEIRA_Y, 0.006)

    # Grades: barras com menos de 6 cm de vão.
    z0, z1 = baixo + 0.056, topo - 0.041
    n = max(4, round(2 * dx / 0.075))
    for i in range(1, n):
        x = -dx + 2 * dx * i / n
        for y in (-p + t / 2, -t / 2):
            barra(m, x, y, z0, z1, 0.0085)
    n = max(3, round(dy / 0.075))
    for i in range(1, n):
        y = -p + t * 0.8 + dy * i / n
        for x in (-meio + t / 2, meio - t / 2):
            barra(m, x, y, z0, z1, 0.0085)

    m.caixa((-meio + t * 0.7, -p + t * 0.7, estrado - 0.016), (meio - t * 0.7, -t * 0.7, estrado),
            MADEIRA_X, 0.003)
    a, b = meio - t - 0.004, -p + t + 0.004
    m.almofada((-a, b, estrado - 0.002), (a, -t - 0.004, cama), 0.03, COLCHAO)
    if manta:
        x0 = a - comprimento * 0.42
        m.almofada((x0, b + 0.006, cama - 0.03), (a - 0.03, -t - 0.01, cama + 0.022), 0.02, MANTA,
                   0.006)
        w = min(0.13, (p - 2 * t) * 0.3)
        m.almofada((-a + 0.05, -p / 2 - w * 1.2, cama - 0.008),
                   (-a + 0.05 + w * 1.5, -p / 2 + w * 1.2, cama + 0.045), 0.024, ENFEITE_B, 0.01)
    if mobile:
        criar_mobile(m, -meio + t / 2, -p / 2, altura)
    return m.terminar()


class MESH_OT_objetos_berco(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um berço, com um lado encostado na parede, no cursor 3D"""
    bl_idname = "mesh.objetos_berco"
    bl_label = "Berço"

    icone = 'ALIGN_BOTTOM'
    veios = 'XYZXXXXX'
    grupos = (
        ("Medidas", ("comprimento", "largura", "altura", "colchao_alt")),
        ("Partes", ("mobile", "manta")),
    )

    madeira: prop_textura("Madeira", MADEIRAS, 'white_maple_veneer')
    comprimento: medida("Comprimento", 1.36, 0.9, 1.6)
    largura: medida("Largura", 0.72, 0.5, 0.9)
    altura: medida("Altura", 0.95, 0.7, 1.2)
    colchao_alt: medida("Altura do colchão ao chão", 0.5, 0.25, 0.7)
    mobile: BoolProperty(name="Móbile", default=True)
    manta: BoolProperty(name="Manta e travesseiro", default=True)
    cor: prop_cor((0.55, 0.4, 0.25, 1.0), "Cor da madeira")
    cor_manta: prop_cor((0.3, 0.48, 0.47, 1.0), "Cor da manta")
    cor_enfeite: prop_cor((0.75, 0.42, 0.2, 1.0), "Cor dos enfeites")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_manta",) if self.manta else ()),
                *(("cor_enfeite",) if self.mobile else ()))

    def gerar(self):
        return criar_geometria(self.comprimento, self.largura, self.altura, self.colchao_alt,
                               self.mobile, self.manta)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_tecido("Colchão", (0.78, 0.77, 0.74, 1.0), 1500.0),
            criar_tecido("Manta", self.cor_manta, 300.0),
            criar_tecido("Enfeites", self.cor_enfeite),
            criar_tecido("Tecido claro", (0.82, 0.81, 0.78, 1.0)),
            criar_material("Fio", (0.7, 0.68, 0.64, 1.0), rugosidade=0.7),
        ]
