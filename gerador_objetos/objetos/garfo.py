# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, medida, prop_cor
from ..geometria import curva, faces_da_grade
from ..talheres import ACO, arredondar_pontas, intervalo, montar


def criar_geometria(comprimento, cabo_larg, cabeca_larg, dentes, dentes_comp,
                    espessura, curvatura):
    cabeca_larg = min(cabeca_larg, comprimento * 0.3)
    dentes_comp = min(dentes_comp, comprimento * 0.4)
    cabo_larg = min(cabo_larg, comprimento * 0.2)
    # Dentes e vãos têm a mesma largura.
    dente_larg = cabeca_larg / (2 * dentes - 1)
    espessura = min(espessura, dente_larg, cabo_larg * 0.5)
    curvatura = min(curvatura, comprimento * 0.15, dentes_comp * 0.5)

    raiz = comprimento - dentes_comp  # onde os dentes começam
    ombro = raiz - min(cabeca_larg * 0.8, raiz * 0.3)  # onde a cabeça começa a abrir
    pescoco = min(cabo_larg * 0.5, cabeca_larg * 0.6)

    largura = [(0, cabo_larg * 0.85), (ombro * 0.2, cabo_larg), (ombro * 0.9, pescoco),
               (ombro, pescoco * 1.1), (ombro + (raiz - ombro) * 0.65, cabeca_larg * 0.94),
               (raiz, cabeca_larg), (comprimento, cabeca_larg * 0.96)]
    # O garfo se apoia na ponta do cabo e na barriga, perto da raiz dos dentes.
    altura = [(0, 0), (ombro * 0.5, curvatura * 0.5), (ombro * 0.95, curvatura),
              (raiz, curvatura * 0.05), (raiz + dentes_comp * 0.25, 0),
              (comprimento, curvatura * 0.8)]

    ys = (intervalo(0, ombro, 12) + intervalo(ombro, raiz, 7)
          + intervalo(raiz, comprimento, 9) + [comprimento])
    colunas = 3 * dentes  # cada dente tem 3 vértices de largura
    pontos = []
    for y in ys:
        t = max(0.0, (y - raiz) / dentes_comp)
        afinar = 1 - 0.4 * t ** 1.5
        meia_larg = curva(largura, y) / 2
        for j in range(colunas):
            dente, lado = divmod(j, 3)
            centro = ((4 * dente + 1) / (2 * dentes - 1) - 1) * meia_larg
            x = centro + (lado - 1) * dente_larg / 2 * afinar * meia_larg * 2 / cabeca_larg
            y_final = arredondar_pontas(y, x / meia_larg, comprimento, cabo_larg * 0.3, 1e-9)
            if t:  # ponta de cada dente
                y_final = arredondar_pontas(y, lado - 1, comprimento, 1e-9,
                                            min(dente_larg * 0.4, dentes_comp * 0.1))
            pontos.append((x, y_final, curva(altura, y)))

    linha_raiz = 12 + 7
    faces = faces_da_grade(len(ys), colunas,
                           pular=lambda i, j: i >= linha_raiz and j % 3 == 2)
    return montar(pontos, [espessura] * len(pontos), faces)


class MESH_OT_objetos_garfo(ObjetoBase, bpy.types.Operator):
    """Adiciona um garfo na posição do cursor 3D"""
    bl_idname = "mesh.objetos_garfo"
    bl_label = "Garfo"

    icone = 'MESH_GRID'
    metalico = 1.0
    grupos = (
        ("Garfo", ("comprimento", "cabo_larg", "cabeca_larg", "espessura", "curvatura")),
        ("Dentes", ("dentes", "dentes_comp")),
    )

    comprimento: medida("Comprimento", 0.195, 0.05, 0.4)
    cabo_larg: medida("Largura do cabo", 0.015, 0.003, 0.04)
    cabeca_larg: medida("Largura da cabeça", 0.026, 0.008, 0.08)
    espessura: medida("Espessura", 0.0024, 0.0005, 0.006)
    curvatura: medida("Curvatura", 0.014, 0, 0.03, "Quanto o pescoço se levanta da mesa")
    dentes: IntProperty(name="Quantidade", default=4, min=2, max=8)
    dentes_comp: medida("Comprimento dos dentes", 0.048, 0.01, 0.12)
    cor: prop_cor(ACO)

    def gerar(self):
        return criar_geometria(
            self.comprimento, self.cabo_larg, self.cabeca_larg, self.dentes,
            self.dentes_comp, self.espessura, self.curvatura)
