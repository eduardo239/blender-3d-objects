# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import juntar, tubo
from ..rotacao import girar

CERA, PAVIO, CHAMA = range(3)
SEGMENTOS = 24


def criar_vela(altura, raio, chama):
    """Partes de uma vela em pé na origem."""
    canto = min(raio * 0.12, altura * 0.1)
    poca = min(raio * 0.25, altura * 0.15)  # fundura da cera derretida em volta do pavio
    cera = girar([
        (raio * 0.5, 0.0), (raio - canto, 0.0), (raio, canto), (raio, altura * 0.5),
        (raio, altura - canto), (raio - canto * 0.6, altura),
        (raio - canto * 1.8, altura - canto * 0.3), (raio * 0.5, altura - poca * 0.9),
        (raio * 0.2, altura - poca)], SEGMENTOS)

    # O pavio começa um pouco dentro da cera e termina dentro da chama.
    pavio_raio = min(raio * 0.07, 0.0012)
    pavio_alt = min(raio * 0.5, 0.012) + poca
    base = altura - poca
    centros = [(pavio_alt * 0.15 * t * t, 0.0, base + pavio_alt * (t * 1.1 - 0.1))
               for t in (0, 0.25, 0.5, 0.75, 1)]
    partes = [(*cera, CERA), (*tubo(centros, [pavio_raio] * 5, 6), PAVIO)]

    if chama:
        x = centros[-1][0]
        z0 = base + pavio_alt * 0.6
        tam = pavio_alt * 2.2
        gota = ((0.04, 0.0), (0.11, 0.05), (0.18, 0.18), (0.19, 0.32), (0.14, 0.52),
                (0.075, 0.74), (0.025, 0.93), (0.008, 1.0))
        verts, faces = girar([(tam * r, z0 + tam * z) for r, z in gota], 12)
        partes.append(([(vx + x, vy, vz) for vx, vy, vz in verts], faces, CHAMA))
    return partes


def criar_geometria(quantidade, altura, diametro, variacao, chama):
    raio = diametro / 2
    # As velas ficam em roda, com uma pequena folga entre elas.
    roda = raio * 1.15 / sin(pi / quantidade) if quantidade > 1 else 0.0
    partes = []
    for i in range(quantidade):
        angulo = 2 * pi * i / quantidade + pi / 2
        dx, dy = roda * cos(angulo), roda * sin(angulo)
        queda = variacao * i / (quantidade - 1) if quantidade > 1 else 0.0
        for verts, faces, material in criar_vela(altura * (1 - queda), raio, chama):
            partes.append(([(x + dx, y + dy, z) for x, y, z in verts], faces, material))
    return juntar(partes)


class MESH_OT_objetos_vela(ObjetoBase, bpy.types.Operator):
    """Adiciona velas na posição do cursor 3D"""
    bl_idname = "mesh.objetos_vela"
    bl_label = "Velas"

    icone = 'LIGHT_POINT'
    grupos = (
        ("Velas", ("quantidade", "altura", "diametro", "variacao", "chama")),
    )

    quantidade: IntProperty(name="Quantidade", default=3, min=1, max=12)
    altura: medida("Altura", 0.13, 0.01, 0.4)
    diametro: medida("Diâmetro", 0.05, 0.008, 0.15)
    variacao: FloatProperty(
        name="Variação de altura",
        description="Quanto a vela mais baixa é menor que a mais alta", default=0.45,
        min=0, max=0.8, subtype='FACTOR')
    chama: BoolProperty(name="Acesa", default=True)
    cor: prop_cor((0.85, 0.76, 0.6, 1.0))

    def gerar(self):
        return criar_geometria(
            self.quantidade, self.altura, self.diametro, self.variacao, self.chama)

    def materiais(self):
        return [
            criar_material("Cera", self.cor, rugosidade=0.45),
            criar_material("Pavio", (0.03, 0.025, 0.02, 1.0), rugosidade=0.9),
            criar_material("Chama", (1.0, 0.42, 0.08, 1.0), emissao=6.0),
        ]
