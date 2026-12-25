# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty, IntProperty

from ..base import ObjetoBase, criar_arte, criar_material, medida, prop_cor
from ..eletro import Montagem

MOLDURA, PASPATUR, ARTE = range(3)

PALETAS = {
    'TERRA': ((0.78, 0.68, 0.54, 1), (0.52, 0.17, 0.07, 1), (0.8, 0.45, 0.16, 1),
              (0.16, 0.09, 0.06, 1), (0.82, 0.74, 0.62, 1)),
    'MAR': ((0.8, 0.8, 0.74, 1), (0.05, 0.2, 0.3, 1), (0.25, 0.48, 0.52, 1),
            (0.02, 0.06, 0.13, 1), (0.72, 0.58, 0.36, 1)),
    'FOLHAS': ((0.78, 0.76, 0.66, 1), (0.1, 0.19, 0.09, 1), (0.34, 0.42, 0.2, 1),
               (0.75, 0.52, 0.24, 1), (0.04, 0.08, 0.05, 1)),
    'PRETO_BRANCO': ((0.82, 0.81, 0.79, 1), (0.02, 0.02, 0.02, 1), (0.45, 0.45, 0.44, 1),
                     (0.8, 0.79, 0.77, 1), (0.08, 0.08, 0.08, 1)),
}


def criar_geometria(quantidade, linhas, largura, altura, espaco, centro, moldura, paspatur):
    linhas = min(linhas, quantidade)
    colunas = -(-quantidade // linhas)
    menor = min(largura, altura)
    f = min(moldura, menor * 0.15)
    pasp = min(paspatur, menor * 0.25)
    fundo = 0.025
    m = Montagem()
    for i in range(quantidade):
        linha, coluna = divmod(i, colunas)
        nesta = min(colunas, quantidade - linha * colunas)
        x = (coluna - (nesta - 1) / 2) * (largura + espaco)
        z = centro + ((linhas - 1) / 2 - linha) * (altura + espaco)
        x0, x1, z0, z1 = x - largura / 2, x + largura / 2, z - altura / 2, z + altura / 2
        m.em_pe([(x0, z0, x1, z1)], [(x0 + f, z0 + f, x1 - f, z1 - f)], -fundo, 0.0, MOLDURA, 0.002)
        a = f * 0.8
        m.caixa((x0 + a, -fundo * 0.45, z0 + a), (x1 - a, -0.001, z1 - a), PASPATUR, 0.001)
        a = f + pasp
        m.caixa((x0 + a, -fundo * 0.5, z0 + a), (x1 - a, -fundo * 0.4, z1 - a), ARTE + i, 0.0004)
    return m.terminar()


class MESH_OT_objetos_quadros(ObjetoBase, bpy.types.Operator):
    """Adiciona quadros de parede, com o cursor 3D marcando o chão junto à parede"""
    bl_idname = "mesh.objetos_quadros"
    bl_label = "Quadros decorativos"

    icone = 'IMAGE_DATA'
    acabamento = ("paleta", "semente", "cor", "suavizacao")
    grupos = (
        ("Quadros", ("quantidade", "linhas", "largura", "altura", "espaco", "centro")),
        ("Moldura", ("moldura", "paspatur")),
    )

    quantidade: IntProperty(name="Quantidade", default=3, min=1, max=12)
    linhas: IntProperty(name="Linhas", default=1, min=1, max=4)
    largura: medida("Largura", 0.4, 0.08, 1.5)
    altura: medida("Altura", 0.56, 0.08, 1.5)
    espaco: medida("Espaço entre eles", 0.08, 0.01, 0.5)
    centro: medida("Altura do centro ao chão", 1.55, 0, 3)
    moldura: medida("Largura da moldura", 0.018, 0.004, 0.1)
    paspatur: medida("Margem clara", 0.045, 0, 0.2, "Papel claro em volta da pintura")
    paleta: EnumProperty(name="Cores da pintura", items=(
        ('TERRA', "Terra", ""), ('MAR', "Mar", ""), ('FOLHAS', "Folhas", ""),
        ('PRETO_BRANCO', "Preto e branco", "")))
    semente: IntProperty(name="Variação", description="Cada número dá outras pinturas",
                         default=1, min=0, max=1000)
    cor: prop_cor((0.03, 0.028, 0.026, 1.0), "Cor da moldura")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=0, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.quantidade, self.linhas, self.largura, self.altura,
                               self.espaco, self.centro, self.moldura, self.paspatur)

    def materiais(self):
        escala = 1.5 / max(min(self.largura, self.altura), 0.05)
        return [
            criar_material("Moldura", self.cor, rugosidade=0.4),
            criar_material("Paspatur", (0.85, 0.84, 0.81, 1.0), rugosidade=0.9),
            *(criar_arte("Pintura", PALETAS[self.paleta], self.semente + i * 0.37, escala)
              for i in range(self.quantidade)),
        ]
