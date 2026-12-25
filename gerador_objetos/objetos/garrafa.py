# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, medida, prop_cor
from ..rotacao import afastar, girar


def criar_geometria(altura, diametro, gargalo_alt, gargalo_diam, ombro_alt, fundo,
                    parede, segmentos):
    raio = min(diametro / 2, altura * 0.3)
    gargalo = max(raio * 0.25, min(gargalo_diam / 2, raio * 0.7))
    parede = min(parede, raio * 0.08, gargalo * 0.35)
    gargalo_alt = max(altura * 0.1, min(gargalo_alt, altura * 0.45))
    ombro_alt = max((raio - gargalo) * 0.8, min(ombro_alt, altura * 0.3))
    fundo = min(fundo, raio * 0.7)

    canto = raio * 0.16  # arredondamento embaixo
    ombro_z = altura - gargalo_alt - ombro_alt
    anel = min(gargalo_alt * 0.15, gargalo * 0.6)  # altura do anel da boca

    # Por fora: fundo côncavo, corpo, ombro e gargalo.
    fora = [(raio * 0.12, fundo), (raio * 0.35, fundo * 0.75), (raio * 0.58, fundo * 0.25),
            (raio * 0.74, 0.0)]
    fora += [(raio - canto + canto * sin(a), canto - canto * cos(a))
             for a in (0.0, pi / 6, pi / 3, pi / 2)]
    fora += [(raio, canto + (ombro_z - canto) * t) for t in (0.08, 0.5, 0.92)]
    for i in range(7):
        t = i / 6
        fora.append((gargalo + (raio - gargalo) * (1 + cos(pi * t)) / 2,
                     ombro_z + ombro_alt * t))
    base_anel = altura - anel
    fora += [(gargalo, altura - gargalo_alt * 0.85), (gargalo, base_anel - anel * 0.3)]

    dentro = afastar(fora, parede)
    boca = gargalo - parede
    saliente = gargalo + parede * 0.6
    borda = [(gargalo, base_anel - anel * 0.05), (saliente, base_anel + anel * 0.05),
             (saliente, altura - anel * 0.2), (gargalo, altura),
             (boca + parede * 0.2, altura), (boca, altura - anel * 0.2)]
    return girar(fora + borda + dentro[::-1], segmentos)


class MESH_OT_objetos_garrafa(ObjetoBase, bpy.types.Operator):
    """Adiciona uma garrafa de vinho na posição do cursor 3D"""
    bl_idname = "mesh.objetos_garrafa"
    bl_label = "Garrafa de vinho"

    icone = 'MESH_CAPSULE'
    rugosidade = 0.02
    transmissao = 1.0
    grupos = (
        ("Garrafa", ("altura", "diametro", "parede", "fundo", "segmentos")),
        ("Gargalo", ("gargalo_alt", "gargalo_diam", "ombro_alt")),
    )

    altura: medida("Altura", 0.3, 0.08, 0.6)
    diametro: medida("Diâmetro", 0.075, 0.03, 0.2)
    parede: medida("Espessura do vidro", 0.003, 0.0005, 0.01)
    fundo: medida("Fundo côncavo", 0.018, 0, 0.05, "Quanto o fundo entra na garrafa")
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta da garrafa",
        default=32, min=12, max=128)
    gargalo_alt: medida("Altura do gargalo", 0.08, 0.01, 0.2)
    gargalo_diam: medida("Diâmetro do gargalo", 0.028, 0.01, 0.08)
    ombro_alt: medida("Altura do ombro", 0.045, 0.005, 0.15)
    cor: prop_cor((0.1, 0.3, 0.12, 1.0))

    def gerar(self):
        return criar_geometria(
            self.altura, self.diametro, self.gargalo_alt, self.gargalo_diam,
            self.ombro_alt, self.fundo, self.parede, self.segmentos)
