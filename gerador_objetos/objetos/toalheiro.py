# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..pecas import corda, pano, rosca_de_frente, sobre_barra

METAL, TOALHA, FAIXA, TOALHA_2 = range(4)


def suporte(m, x, y, z):
    """Apoio redondo na parede, com a haste que segura a barra."""
    m.disco([(0.01, 0.0), (0.024, 0.0), (0.025, 0.002), (0.025, 0.006), (0.022, 0.009),
             (0.009, 0.01)], x, 0.0, z, METAL, True, 28)
    corda(m, [(x, -0.006, z), (x, y / 2, z), (x, y, z)], 0.008, METAL, 12)


def criar_geometria(tipo, largura, centro, toalhas, comprimento):
    m = Montagem()
    y = -0.075
    baixo = min(comprimento, centro - 0.05)
    if tipo == 'ARGOLA':
        r = min(0.09, largura * 0.3)
        suporte(m, 0.0, y * 0.6, centro + r)
        rosca_de_frente(m, r, 0.0055, 0.0, y * 0.6, centro, METAL, 40)
        if toalhas:
            # A toalha passa por dentro da argola e fica mais junta.
            w = r * 0.85
            z = centro - r * 0.92
            pano(m, -w, w, sobre_barra(y * 0.6, z, 0.016, baixo * 0.75, baixo * 0.62), 0.009,
                 TOALHA, 0.006, FAIXA, (1, 2, 23), 0.2)
        return m.terminar()

    meio = largura / 2
    for s in (-1, 1):
        suporte(m, s * (meio - 0.03), y, centro)
    corda(m, [(-meio, y, centro), (-meio * 0.4, y, centro), (meio * 0.4, y, centro),
              (meio, y, centro)], 0.0095, METAL, 14)
    livre = largura - 0.09
    inicio = -livre / 2
    partes = ((1.0, 1.0),) if toalhas == 1 else ((0.62, 1.0), (0.35, 0.62))
    for i, (parte, desce) in enumerate(partes[:toalhas]):
        x0 = inicio + livre * (0.65 if i else 0.0)
        pano(m, x0, x0 + livre * parte, sobre_barra(y, centro, 0.0145, baixo * desce,
                                                    baixo * desce * 0.85), 0.006,
             TOALHA_2 if i else TOALHA, 0.006, FAIXA, (1, 23), 0.3 + i)
    return m.terminar()


class MESH_OT_objetos_toalheiro(ObjetoBase, bpy.types.Operator):
    """Adiciona um toalheiro com toalha, com o cursor 3D marcando o chão junto à parede"""
    bl_idname = "mesh.objetos_toalheiro"
    bl_label = "Toalheiro com toalha"

    icone = 'MOD_CLOTH'

    tipo: EnumProperty(name="Tipo", items=(('BARRA', "Barra", ""), ('ARGOLA', "Argola", "")))
    largura: medida("Largura", 0.6, 0.25, 1.0)
    centro: medida("Altura até o chão", 1.3, 0.5, 1.8)
    toalhas: IntProperty(name="Toalhas", default=1, min=0, max=2)
    comprimento: medida("Comprimento da toalha", 0.6, 0.2, 0.9, "Do lado da frente")
    metal_preto: BoolProperty(name="Metal preto", default=False)
    cor: prop_cor((0.32, 0.42, 0.42, 1.0), "Cor da toalha")
    cor_faixa: prop_cor((0.75, 0.72, 0.65, 1.0), "Cor da faixa")
    cor_menor: prop_cor((0.7, 0.67, 0.6, 1.0), "Cor da toalha menor")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        largura = ("largura",) if self.tipo == 'BARRA' else ()
        return (("Toalheiro", ("tipo", *largura, "centro")), ("Toalha", ("toalhas", "comprimento")))

    @property
    def acabamento(self):
        menor = ("cor_menor",) if self.toalhas == 2 and self.tipo == 'BARRA' else ()
        return ("metal_preto", "cor", "cor_faixa", *menor, "suavizacao")

    def gerar(self):
        largura = self.largura if self.tipo == 'BARRA' else 0.3
        return criar_geometria(self.tipo, largura, self.centro, self.toalhas, self.comprimento)

    def materiais(self):
        return [criar_metal(self.metal_preto), criar_tecido("Toalha", self.cor, 260.0),
                criar_tecido("Faixa da toalha", self.cor_faixa, 260.0),
                criar_tecido("Toalha menor", self.cor_menor, 260.0)]


def criar_metal(preto):
    if preto:
        return criar_material("Metal preto", (0.02, 0.02, 0.022, 1.0), metalico=0.6,
                              rugosidade=0.35)
    return criar_material("Metal", (0.65, 0.65, 0.65, 1.0), metalico=1.0, rugosidade=0.15)
