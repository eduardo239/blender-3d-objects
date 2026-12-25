# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty, FloatProperty

from ..base import ObjetoBase, criar_material, medida, prender, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular

ARO, DIFUSOR = range(2)


def criar_geometria(formato, teto, tamanho, altura):
    r = tamanho / 2
    h = min(altura, r * 0.8, teto * 0.3)
    aro = min(0.02, r * 0.12)
    m = Montagem()

    def solido(perfil, material):
        """Perfil (tamanho, z) de baixo para cima, redondo ou quadrado."""
        if formato == 'REDONDO':
            m.disco(perfil, 0.0, 0.0, teto, material, lados=64)
        else:
            m.aneis([anel_retangular(0.0, 0.0, a, a, a * 0.12, teto + z) for a, z in perfil],
                    material)

    c = min(aro * 0.25, h * 0.08)
    solido([(r * 0.4, -h * 0.75), (r - c, -h * 0.75), (r, -h * 0.75 + c), (r, -h * 0.4), (r, -c),
            (r - c, 0.0), (r * 0.4, 0.0)], ARO)
    d = r - aro
    solido([(d * 0.3, -h), (d * 0.7, -h * 0.985), (d * 0.9, -h * 0.94), (d * 0.98, -h * 0.86),
            (d, -h * 0.76), (d, -h * 0.6), (d * 0.4, -h * 0.6)], DIFUSOR)
    return m.terminar()


class MESH_OT_objetos_plafon(ObjetoBase, bpy.types.Operator):
    """Adiciona um plafon encostado no teto, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_plafon"
    bl_label = "Plafon"

    icone = 'LIGHT_AREA'
    grupos = (
        ("Plafon", ("formato", "teto", "tamanho", "altura")),
        ("Luz", ("potencia", "cor_luz")),
    )

    formato: EnumProperty(name="Formato", items=(
        ('REDONDO', "Redondo", ""), ('QUADRADO', "Quadrado", "")))
    teto: medida("Altura do teto", 2.6, 0.5, 5, "Distância do chão até o teto")
    tamanho: medida("Tamanho", 0.4, 0.08, 1.2)
    altura: medida("Altura da luminária", 0.07, 0.01, 0.25)
    potencia: FloatProperty(
        name="Potência", description="Força da luz (0 deixa apagada)", default=60,
        min=0, soft_max=300, unit='POWER')
    cor_luz: prop_cor((1.0, 0.86, 0.68, 1.0), "Cor da luz")
    cor: prop_cor((0.75, 0.74, 0.72, 1.0), "Cor do aro")

    def gerar(self):
        return criar_geometria(self.formato, self.teto, self.tamanho, self.altura)

    def materiais(self):
        return [
            criar_material("Aro", self.cor, rugosidade=0.35),
            criar_material("Difusor", self.cor_luz, rugosidade=0.5,
                           emissao=4.0 if self.potencia else 0.0),
        ]

    def completar(self, context, objeto):
        """Cria uma luz de verdade logo abaixo do difusor, presa à luminária."""
        if not self.potencia:
            return
        dados = bpy.data.lights.new("Luz do plafon", 'AREA')
        dados.energy = self.potencia
        dados.color = self.cor_luz[:3]
        dados.shape = 'DISK' if self.formato == 'REDONDO' else 'SQUARE'
        dados.size = self.tamanho * 0.85
        luz = bpy.data.objects.new("Luz do plafon", dados)
        prender(objeto, luz, (0, 0, self.teto - min(self.altura, self.tamanho * 0.4) - 0.01))
