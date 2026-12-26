# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..geometria import curva
from ..pecas import corda
from .ferro import criar_ferro, materiais_do_ferro

PANO, METAL, PLASTICO, FERRO = range(4)


def criar_geometria(comprimento, largura, altura, ferro):
    m = Montagem()
    mx, w, h = comprimento / 2, largura / 2, altura
    largo = ((0, 0.8), (0.03, 0.93), (0.1, 1.0), (0.6, 1.0), (0.8, 0.8), (0.93, 0.5), (0.98, 0.3),
             (1, 0.14))

    def tampo(z0, z1, encolhe, material):
        """Prancha com a ponta fina para +X."""
        aneis = []
        meio, alto = (z0 + z1) / 2, (z1 - z0) / 2
        for t in (0.0, 0.012, 0.04, 0.1, 0.25, 0.45, 0.6, 0.7, 0.8, 0.87, 0.93, 0.965, 0.988, 1.0):
            b = w * curva(largo, t) * encolhe
            fim = 0.35 if t in (0.0, 1.0) else 1.0
            anel = []
            for i in range(16):
                a = 2 * pi * i / 16
                c, s = cos(a), sin(a)
                y = b * (1 if c > 0 else -1) * abs(c) ** 0.4
                z = alto * fim * (1 if s > 0 else -1) * abs(s) ** 0.6
                anel.append((mx * encolhe * (2 * t - 1), y, meio + z))
            aneis.append(anel)
        m.aneis(aneis, material)

    tampo(h - 0.016, h, 1.0, PANO)
    tampo(h - 0.028, h - 0.013, 0.95, METAL)
    # Pés em X: um par largo e outro estreito, com barra no chão.
    f = 0.011
    z = h - 0.03
    for s, y in ((1, w * 0.62), (-1, w * 0.3)):
        pe, topo = -s * mx * 0.72, s * mx * (0.42 if s > 0 else 0.62)
        for lado in (-1, 1):
            corda(m, [(pe, lado * y, 0.02), ((pe + topo) / 2, lado * y, (0.02 + z) / 2),
                      (topo, lado * y * 0.75, z)], f, METAL, 10)
        b = w * 0.95
        corda(m, [(pe, -b, 0.013), (pe, 0.0, 0.013), (pe, b, 0.013)], f, METAL, 10)
        for lado in (-1, 1):
            corda(m, [(pe, lado * (b - 0.03), 0.013), (pe, lado * b, 0.013),
                      (pe, lado * (b + 0.012),
                                                                             0.013)], 0.0135,
                  PLASTICO, 12)
        corda(m, [(topo, -y * 0.75 - 0.01, z), (topo, 0.0, z), (topo, y * 0.75 + 0.01, z)], f * 0.8,
              METAL, 10)
    # Descanso do ferro atrás.
    x0, x1, b = -mx - 0.2, -mx + 0.06, w * 0.62
    zd = h - 0.022
    for lado in (-1, 1):
        corda(m, [(x1, lado * b, zd), ((x0 + x1) / 2, lado * b, zd), (x0 + 0.03, lado * b, zd),
                  (x0 + 0.006, lado * (b - 0.008), zd), (x0, lado * (b - 0.03), zd), (x0, 0.0, zd)],
              0.0045, METAL, 8)
    for i in range(5):
        x = x0 + (x1 - x0 - 0.05) * (i + 0.7) / 5
        corda(m, [(x, -b, zd), (x, 0.0, zd), (x, b, zd)], 0.003, METAL, 8)
    if ferro:
        p = Montagem()
        criar_ferro(p, 0.27, FERRO, FERRO + 1, FERRO + 2, FERRO + 3, False)
        m.partes += [([(x + mx * 0.12, y - w * 0.1, a + h + 0.0005) for x, y, a in v], faces, mat)
                     for v, faces, mat in p.partes]
    return m.terminar()


class MESH_OT_objetos_tabua_passar(ObjetoBase, bpy.types.Operator):
    """Adiciona uma tábua de passar roupa na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tabua_passar"
    bl_label = "Tábua de passar"

    icone = 'MESH_PLANE'
    grupos = (("Tábua de passar", ("comprimento", "largura", "altura", "ferro")),)

    comprimento: medida("Comprimento", 1.2, 0.8, 1.6)
    largura: medida("Largura", 0.38, 0.25, 0.5)
    altura: medida("Altura", 0.88, 0.6, 1.05)
    ferro: BoolProperty(name="Ferro de passar", default=True)
    cor: prop_cor((0.24, 0.38, 0.45, 1.0), "Cor do pano")
    cor_ferro: prop_cor((0.7, 0.7, 0.72, 1.0), "Cor do ferro")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        return ("cor", *(("cor_ferro",) if self.ferro else ()), "suavizacao")

    def gerar(self):
        return criar_geometria(self.comprimento, self.largura, self.altura, self.ferro)

    def materiais(self):
        return [criar_tecido("Pano da tábua", self.cor, 500.0),
                criar_material("Metal", (0.72, 0.72, 0.72, 1.0), metalico=0.7, rugosidade=0.3),
                criar_material("Ponteiras", (0.05, 0.05, 0.055, 1.0), rugosidade=0.6),
                *materiais_do_ferro(self.cor_ferro)]
