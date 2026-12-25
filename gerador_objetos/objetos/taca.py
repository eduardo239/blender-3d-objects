# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, medida, prop_cor
from ..rotacao import afastar, girar


def criar_geometria(altura, bojo_alt, bojo_diam, boca_diam, haste_diam, base_diam,
                    parede, segmentos):
    bojo_alt = max(altura * 0.2, min(bojo_alt, altura * 0.75))
    bojo = min(bojo_diam / 2, bojo_alt * 1.2)
    boca = max(bojo * 0.4, min(boca_diam / 2, bojo * 1.3))
    haste = min(haste_diam / 2, bojo * 0.25)
    base = max(base_diam / 2, haste * 3)
    parede = min(parede, bojo * 0.08, bojo_alt * 0.05)

    haste_alt = altura - bojo_alt
    pe = min(parede * 1.5, haste_alt * 0.1)  # espessura da borda da base

    # Base, da parte de baixo até a haste.
    perfil = [(base * 0.4, 0.0), (base * 0.92, 0.0), (base, pe * 0.5), (base * 0.92, pe)]
    subida = min(base * 0.3, haste_alt * 0.3)
    perfil += [(haste + (base - haste) * r, pe + subida * z)
               for r, z in ((0.5, 0.13), (0.2, 0.35), (0.05, 0.65))]
    perfil += [(haste, pe + subida), (haste * 0.9, (pe + subida + haste_alt) / 2),
               (haste, haste_alt - subida * 0.1)]

    # Bojo por fora: abre até a parte mais larga e depois vai para a boca.
    fora = [(haste + (bojo - haste) * r, haste_alt + bojo_alt * z)
            for r, z in ((0.32, 0.04), (0.62, 0.11), (0.86, 0.23), (0.98, 0.37))]
    fora += [(bojo + (boca - bojo) * r, haste_alt + bojo_alt * z)
             for r, z in ((0.05, 0.5), (0.3, 0.67), (0.65, 0.84))]
    fora.append((boca, altura - parede / 2))

    dentro = afastar(fora, parede)
    r, z = dentro[0]
    fundo = [(r * 0.5, z - (dentro[1][1] - z) * 0.2)]
    borda = [((fora[-1][0] + dentro[-1][0]) / 2, altura)]
    return girar(perfil + fora + borda + dentro[::-1] + fundo, segmentos)


class MESH_OT_objetos_taca(ObjetoBase, bpy.types.Operator):
    """Adiciona uma taça de vinho na posição do cursor 3D"""
    bl_idname = "mesh.objetos_taca"
    bl_label = "Taça de vinho"

    icone = 'MESH_CONE'
    rugosidade = 0.0
    transmissao = 1.0
    grupos = (
        ("Taça", ("altura", "parede", "segmentos")),
        ("Bojo", ("bojo_alt", "bojo_diam", "boca_diam")),
        ("Haste e base", ("haste_diam", "base_diam")),
    )

    altura: medida("Altura", 0.21, 0.05, 0.4)
    parede: medida("Espessura do vidro", 0.0016, 0.0005, 0.005)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta da taça",
        default=32, min=12, max=128)
    bojo_alt: medida("Altura do bojo", 0.105, 0.02, 0.25)
    bojo_diam: medida("Diâmetro do bojo", 0.088, 0.02, 0.2)
    boca_diam: medida("Diâmetro da boca", 0.066, 0.01, 0.2)
    haste_diam: medida("Diâmetro da haste", 0.008, 0.002, 0.03)
    base_diam: medida("Diâmetro da base", 0.074, 0.02, 0.2)
    cor: prop_cor((1.0, 1.0, 1.0, 1.0))

    def gerar(self):
        return criar_geometria(
            self.altura, self.bojo_alt, self.bojo_diam, self.boca_diam, self.haste_diam,
            self.base_diam, self.parede, self.segmentos)
