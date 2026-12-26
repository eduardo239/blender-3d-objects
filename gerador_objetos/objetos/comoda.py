# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty, IntProperty

from ..base import medida
from ..eletro import Montagem
from ..moveis import MADEIRA_X, MovelDeGavetas, criar_gaveteiro, criar_pes


def criar_geometria(largura, altura, profundidade, linhas, colunas, apoio, puxador, abertura):
    meio, p = largura / 2, profundidade
    z0 = min(0.16, altura * 0.2) if apoio == 'PALITO' else min(0.07, altura * 0.1)
    tampo = 0.022
    m = Montagem()
    criar_gaveteiro(m, -meio + 0.008, meio - 0.008, p - 0.008, z0, altura - tampo + 0.001, linhas,
                    colunas, puxador, abertura)
    m.caixa((-meio, -p, altura - tampo), (meio, 0.0, altura), MADEIRA_X, 0.003)
    criar_pes(m, apoio, -meio + 0.008, meio - 0.008, p, z0)
    return m.terminar()


class MESH_OT_objetos_comoda(MovelDeGavetas, bpy.types.Operator):
    """Adiciona uma cômoda na posição do cursor 3D"""
    bl_idname = "mesh.objetos_comoda"
    bl_label = "Cômoda"

    icone = 'COLLAPSEMENU'
    grupos = (
        ("Medidas", ("largura", "altura", "profundidade")),
        ("Partes", ("linhas", "colunas", "apoio", "puxador", "abertura")),
    )

    largura: medida("Largura", 1.2, 0.4, 1.8)
    altura: medida("Altura", 0.85, 0.5, 1.3)
    profundidade: medida("Profundidade", 0.45, 0.3, 0.6)
    linhas: IntProperty(name="Gavetas na vertical", default=4, min=1, max=6)
    colunas: IntProperty(name="Gavetas na horizontal", default=2, min=1, max=3)
    apoio: EnumProperty(name="Apoio", items=(
        ('PALITO', "Pés palito", ""), ('RODAPE', "Rodapé", "")))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.linhas,
                               self.colunas, self.apoio, self.puxador, self.abertura)
