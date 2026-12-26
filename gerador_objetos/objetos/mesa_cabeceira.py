# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import medida
from ..eletro import Montagem
from ..moveis import MovelDeGavetas, criar_gaveteiro, criar_pes


def criar_geometria(largura, altura, profundidade, gavetas, nicho, apoio, puxador, abertura):
    meio = largura / 2
    z0 = {'PALITO': altura * 0.28, 'RODAPE': min(0.05, altura * 0.1),
          'SUSPENSO': altura * 0.45}[apoio]
    corpo = altura - z0
    vao = corpo * (0.45 if gavetas == 1 else 0.33) if nicho else 0.0
    m = Montagem()
    criar_gaveteiro(m, -meio, meio, profundidade, z0, altura, gavetas, 1, puxador, abertura, vao)
    criar_pes(m, apoio, -meio, meio, profundidade, z0)
    return m.terminar()


class MESH_OT_objetos_mesa_cabeceira(MovelDeGavetas, bpy.types.Operator):
    """Adiciona uma mesa de cabeceira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa_cabeceira"
    bl_label = "Mesa de cabeceira"

    icone = 'SNAP_VOLUME'
    grupos = (
        ("Medidas", ("largura", "altura", "profundidade")),
        ("Partes", ("gavetas", "nicho", "apoio", "puxador", "abertura")),
    )

    largura: medida("Largura", 0.48, 0.25, 0.8)
    altura: medida("Altura", 0.55, 0.3, 0.8)
    profundidade: medida("Profundidade", 0.38, 0.25, 0.6)
    gavetas: IntProperty(name="Gavetas", default=1, min=1, max=4)
    nicho: BoolProperty(name="Nicho aberto", description="Vão aberto embaixo das gavetas",
                        default=True)
    apoio: EnumProperty(name="Apoio", items=(
        ('PALITO', "Pés palito", ""), ('RODAPE', "Rodapé", ""),
        ('SUSPENSO', "Suspensa", "Presa na parede")))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.gavetas,
                               self.nicho, self.apoio, self.puxador, self.abertura)
