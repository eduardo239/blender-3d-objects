# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import ObjetoBase, medida, prop_cor
from ..geometria import curva, faces_da_grade
from ..talheres import ACO, arredondar_pontas, intervalo, montar

COLUNAS = 9


def criar_geometria(comprimento, cabo_larg, concha_comp, concha_larg, profundidade,
                    espessura, curvatura):
    concha_comp = min(concha_comp, comprimento * 0.6)
    concha_larg = min(concha_larg, concha_comp * 0.85)
    cabo_larg = min(cabo_larg, concha_larg * 0.8, comprimento * 0.2)
    espessura = min(max(espessura, concha_larg * 0.02), concha_larg * 0.08, cabo_larg * 0.5)
    profundidade = min(profundidade, concha_larg * 0.28)
    curvatura = min(curvatura, comprimento * 0.15, concha_comp * 0.3)

    inicio = comprimento - concha_comp  # onde a concha começa
    pescoco = min(cabo_larg * 0.5, concha_larg * 0.3)

    largura = [(0, cabo_larg * 0.85), (inicio * 0.2, cabo_larg),
               (inicio * 0.85, pescoco), (inicio, pescoco * 1.15)]
    largura += [(inicio + concha_comp * t, concha_larg * w) for t, w in (
        (0.14, 0.56), (0.28, 0.84), (0.48, 1.0), (0.68, 0.93), (0.84, 0.72),
        (0.94, 0.51), (1.0, 0.36))]
    # A colher se apoia na ponta do cabo e no fundo da concha.
    altura = [(0, 0), (inicio * 0.45, (profundidade + curvatura) * 0.5),
              (inicio * 0.9, profundidade + curvatura),
              (inicio + concha_comp * 0.35, profundidade),
              (comprimento, profundidade + curvatura * 0.1)]

    ys = intervalo(0, inicio, 12) + intervalo(inicio, comprimento, 14) + [comprimento]
    pontos = []
    for y in ys:
        t = max(0.0, (y - inicio) / concha_comp)
        fundo = profundidade * (1 - (2 * t - 1) ** 2) if t else 0.0
        for j in range(COLUNAS):
            u = 2 * j / (COLUNAS - 1) - 1
            pontos.append((
                u * curva(largura, y) / 2,
                arredondar_pontas(y, u, comprimento, cabo_larg * 0.3, concha_larg * 0.07),
                curva(altura, y) - fundo * (1 - u * u)))

    return montar(pontos, [espessura] * len(pontos),
                  faces_da_grade(len(ys), COLUNAS))


class MESH_OT_objetos_colher(ObjetoBase, bpy.types.Operator):
    """Adiciona uma colher na posição do cursor 3D"""
    bl_idname = "mesh.objetos_colher"
    bl_label = "Colher"

    icone = 'MESH_UVSPHERE'
    metalico = 1.0
    grupos = (
        ("Colher", ("comprimento", "cabo_larg", "espessura", "curvatura")),
        ("Concha", ("concha_comp", "concha_larg", "profundidade")),
    )

    comprimento: medida("Comprimento", 0.19, 0.05, 0.4)
    cabo_larg: medida("Largura do cabo", 0.015, 0.003, 0.04)
    espessura: medida("Espessura", 0.0022, 0.0005, 0.006)
    curvatura: medida("Curvatura", 0.008, 0, 0.03, "Quanto o pescoço se levanta da mesa")
    concha_comp: medida("Comprimento da concha", 0.062, 0.01, 0.15)
    concha_larg: medida("Largura da concha", 0.041, 0.01, 0.1)
    profundidade: medida("Profundidade", 0.009, 0, 0.03)
    cor: prop_cor(ACO)

    def gerar(self):
        return criar_geometria(
            self.comprimento, self.cabo_larg, self.concha_comp, self.concha_larg,
            self.profundidade, self.espessura, self.curvatura)
