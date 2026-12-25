# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, medida, prop_cor
from ..rotacao import girar


def criar_geometria(altura, boca_diam, base_diam, parede, fundo, segmentos):
    boca = boca_diam / 2
    base = max(boca * 0.5, min(base_diam / 2, boca * 1.3))
    menor = min(boca, base)
    parede = min(parede, menor * 0.2, altura * 0.1)
    fundo = max(parede, min(fundo, altura * 0.4))
    canto = min(menor * 0.12, altura * 0.08)  # arredondamento embaixo
    canto_int = min(menor * 0.25, (altura - fundo) * 0.2)

    def raio(z):
        return base + (boca - base) * z / altura

    fora = [(base * 0.4, 0.0)]
    for a in (0.0, pi / 6, pi / 3, pi / 2):
        z = canto - canto * cos(a)
        fora.append((raio(z) - canto + canto * sin(a), z))
    topo = altura - parede / 2
    fora += [(raio(z), z) for z in (canto + (topo - canto) * t for t in (0.08, 0.5, 0.92, 1))]

    borda = [(raio(altura) - parede / 2, altura)]

    piso = fundo + canto_int
    dentro = [(raio(z) - parede, z)
              for z in (piso + (topo - piso) * t for t in (1, 0.92, 0.5, 0.08))]
    for a in (0.0, pi / 6, pi / 3, pi / 2):
        z = piso - canto_int * sin(a)
        dentro.append((raio(z) - parede - canto_int + canto_int * cos(a), z))
    dentro.append((base * 0.3, fundo))
    return girar(fora + borda + dentro, segmentos)


class MESH_OT_objetos_copo(ObjetoBase, bpy.types.Operator):
    """Adiciona um copo de vidro na posição do cursor 3D"""
    bl_idname = "mesh.objetos_copo"
    bl_label = "Copo de vidro"

    icone = 'MESH_CYLINDER'
    rugosidade = 0.0
    transmissao = 1.0
    grupos = (
        ("Copo", ("altura", "boca_diam", "base_diam", "parede", "fundo", "segmentos")),
    )

    altura: medida("Altura", 0.12, 0.03, 0.25)
    boca_diam: medida("Diâmetro da boca", 0.074, 0.02, 0.15)
    base_diam: medida("Diâmetro da base", 0.058, 0.02, 0.15)
    parede: medida("Espessura do vidro", 0.0025, 0.0005, 0.01)
    fundo: medida("Espessura do fundo", 0.009, 0.001, 0.04)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta do copo",
        default=32, min=12, max=128)
    cor: prop_cor((1.0, 1.0, 1.0, 1.0))

    def gerar(self):
        return criar_geometria(
            self.altura, self.boca_diam, self.base_diam, self.parede, self.fundo,
            self.segmentos)
