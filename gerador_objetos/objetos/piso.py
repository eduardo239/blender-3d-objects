# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import caixa
from ..texturas import PISOS, prop_textura


class MESH_OT_objetos_piso(ObjetoBase, bpy.types.Operator):
    """Adiciona um piso com a superfície na altura do cursor 3D"""
    bl_idname = "mesh.objetos_piso"
    bl_label = "Piso"

    icone = 'MESH_GRID'
    grupos = (
        ("Piso", ("tipo", "direcao")),
        ("Medidas", ("comprimento", "profundidade", "borda", "espessura")),
    )

    tipo: prop_textura("Tipo", PISOS)
    direcao: EnumProperty(name="Direção das tábuas", items=(
        ('X', "Ao comprido", "Da esquerda para a direita"),
        ('Y', "Atravessadas", "Do fundo para a frente")))
    comprimento: medida("Comprimento", 4.0, 0.2, 8, "Igual ao das paredes")
    profundidade: medida("Profundidade", 3.5, 0.2, 8, "Igual à das paredes")
    borda: medida("Borda", 0.15, 0, 0.5, "Quanto o piso passa por baixo das paredes")
    espessura: medida("Espessura", 0.03, 0.002, 0.2)
    cor: prop_cor((0.45, 0.42, 0.38, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=0, min=0, max=3)

    @property
    def veios(self):
        return self.direcao

    @property
    def acabamento(self):
        return (*(("cor",) if self.tipo == 'COR' else ()), "suavizacao")

    def gerar(self):
        meio, b = self.comprimento / 2 + self.borda, self.borda
        return caixa((-meio, -self.profundidade - b, -self.espessura), (meio, b, 0.0), 0.002)

    def materiais(self):
        return [self.texturizar(criar_material("Piso", self.cor, rugosidade=0.4), self.tipo, 0.8)]
