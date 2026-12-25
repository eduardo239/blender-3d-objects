# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, medida, prop_cor
from ..rotacao import afastar, girar


def criar_geometria(diametro, altura, aba_larg, espessura, segmentos):
    raio = diametro / 2
    aba_larg = min(aba_larg, raio * 0.5)
    raio_aba = raio - aba_larg  # onde a aba começa
    raio_fundo = raio_aba * 0.76  # onde termina a parte plana
    espessura = min(espessura, raio_fundo * 0.08, aba_larg * 0.6)
    pe = espessura * 0.7  # altura do anel de apoio
    altura = max(pe + espessura * 1.5, min(altura, raio * 0.4))

    # Linha média do prato, do fundo até a borda.
    z_fundo = pe + espessura / 2
    subida = altura - espessura / 2 - z_fundo
    media = [(raio_fundo * 0.3, z_fundo), (raio_fundo * 0.97, z_fundo)]
    for t, z in ((0.3, 0.1), (0.55, 0.32), (0.78, 0.55), (1.0, 0.7)):
        media.append((raio_fundo + (raio_aba - raio_fundo) * t, z_fundo + subida * z))
    media.append((raio_aba + aba_larg * 0.4, z_fundo + subida * 0.84))
    media.append((raio - espessura / 2, z_fundo + subida))

    cima = afastar(media, espessura / 2)
    baixo = afastar(media, -espessura / 2)

    # Anel de apoio, embaixo da parte plana.
    r = raio_fundo * 0.82
    anel = [(r - espessura * 1.2, pe), (r - espessura * 0.5, 0.0),
            (r + espessura * 0.5, 0.0), (r + espessura * 1.2, pe)]
    borda = [(raio, altura - espessura / 2)]

    return girar(baixo[:1] + anel + baixo[1:] + borda + cima[::-1], segmentos)


class MESH_OT_objetos_prato(ObjetoBase, bpy.types.Operator):
    """Adiciona um prato na posição do cursor 3D"""
    bl_idname = "mesh.objetos_prato"
    bl_label = "Prato"

    icone = 'MESH_CIRCLE'
    grupos = (
        ("Prato", ("diametro", "altura", "aba_larg", "espessura", "segmentos")),
    )

    diametro: medida("Diâmetro", 0.26, 0.05, 0.5)
    altura: medida("Altura", 0.024, 0.005, 0.1)
    aba_larg: medida("Largura da aba", 0.035, 0.005, 0.1)
    espessura: medida("Espessura", 0.0045, 0.001, 0.015)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta do prato",
        default=48, min=12, max=128)
    cor: prop_cor((0.85, 0.85, 0.82, 1.0))

    def gerar(self):
        return criar_geometria(
            self.diametro, self.altura, self.aba_larg, self.espessura, self.segmentos)
