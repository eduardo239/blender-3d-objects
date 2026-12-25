# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import caixa, juntar, placa
from ..texturas import TETOS, prop_textura

TETO, MOLDURA = range(2)


def criar_geometria(comprimento, profundidade, altura, borda, espessura, moldura):
    meio = comprimento / 2
    partes = [(*caixa((-meio - borda, -profundidade - borda, altura),
                      (meio + borda, borda, altura + espessura), 0.004), TETO)]
    # Moldura de gesso em degraus, no encontro com as paredes.
    m = min(moldura, comprimento * 0.2, profundidade * 0.2, altura * 0.3)
    if m > 0:
        for largura, desce in ((1.0, 0.3), (0.65, 0.65), (0.3, 1.0)):
            w = m * largura
            partes.append((*placa([(-meio, -profundidade, meio, 0.0)],
                                  [(-meio + w, -profundidade + w, meio - w, -w)],
                                  altura - m * desce, altura + 0.001, m * 0.04), MOLDURA))
    return juntar(partes)


class MESH_OT_objetos_teto(ObjetoBase, bpy.types.Operator):
    """Adiciona um teto, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_teto"
    bl_label = "Teto"

    icone = 'MESH_PLANE'
    veios = 'XX'
    grupos = (
        ("Teto", ("altura", "comprimento", "profundidade", "borda", "espessura", "moldura")),
    )

    altura: medida("Altura do teto", 2.6, 0.5, 5, "Distância do chão até o teto")
    comprimento: medida("Comprimento", 4.0, 0.2, 8, "Igual ao das paredes")
    profundidade: medida("Profundidade", 3.5, 0.2, 8, "Igual à das paredes")
    borda: medida("Borda", 0.15, 0, 0.5, "Quanto o teto passa por cima das paredes")
    espessura: medida("Espessura", 0.1, 0.01, 0.4)
    moldura: medida("Moldura", 0.07, 0, 0.25, "Tamanho da moldura de gesso (0 deixa sem)")
    revestimento: prop_textura("Revestimento", TETOS, 'COR')
    cor: prop_cor((0.85, 0.85, 0.84, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=0, min=0, max=3)

    @property
    def acabamento(self):
        return ("revestimento", *(("cor",) if self.revestimento == 'COR' else ()), "suavizacao")

    def gerar(self):
        return criar_geometria(self.comprimento, self.profundidade, self.altura, self.borda,
                               self.espessura, self.moldura)

    def materiais(self):
        return [
            self.texturizar(criar_material("Teto", self.cor, rugosidade=0.9), self.revestimento),
            criar_material("Moldura de gesso", (0.85, 0.85, 0.84, 1.0), rugosidade=0.8),
        ]
