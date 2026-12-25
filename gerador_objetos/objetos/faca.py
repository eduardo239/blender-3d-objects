# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import ObjetoBase, medida, prop_cor
from ..geometria import curva, faces_da_grade
from ..talheres import ACO, arredondar_pontas, intervalo, montar

COLUNAS = 7


def criar_geometria(comprimento, cabo_larg, cabo_esp, lamina_comp, lamina_larg,
                    lamina_esp):
    lamina_comp = max(comprimento * 0.2, min(lamina_comp, comprimento * 0.75))
    lamina_larg = min(lamina_larg, lamina_comp * 0.5)
    cabo_larg = min(cabo_larg, comprimento * 0.15)
    cabo_esp = min(cabo_esp, cabo_larg * 0.8)
    lamina_esp = min(lamina_esp, cabo_esp, lamina_larg * 0.3)

    inicio = comprimento - lamina_comp  # onde a lâmina começa
    pescoco = min(cabo_larg, lamina_larg) * 0.7

    def na_lamina(t):
        return inicio + lamina_comp * t

    # Contorno: o fio fica em x negativo e o dorso em x positivo.
    dorso = [(0, cabo_larg * 0.45), (inicio * 0.25, cabo_larg * 0.5),
             (inicio * 0.92, pescoco * 0.5), (inicio, pescoco * 0.5),
             (na_lamina(0.5), lamina_larg * 0.4), (na_lamina(0.8), lamina_larg * 0.32),
             (comprimento, lamina_larg * 0.02)]
    fio = [(0, -cabo_larg * 0.45), (inicio * 0.25, -cabo_larg * 0.5),
           (inicio * 0.92, -pescoco * 0.5), (inicio, -pescoco * 0.5),
           (na_lamina(0.12), -lamina_larg * 0.5), (na_lamina(0.6), -lamina_larg * 0.6),
           (na_lamina(0.85), -lamina_larg * 0.5), (comprimento, -lamina_larg * 0.28)]

    ys = intervalo(0, inicio, 11) + intervalo(inicio, comprimento, 14) + [comprimento]
    pontos, espessuras = [], []
    for y in ys:
        # 0 no cabo, 1 na lâmina, com passagem suave entre os dois.
        lamina = curva([(inicio * 0.85, 0), (na_lamina(0.12), 1)], y)
        a, b = curva(fio, y), curva(dorso, y)
        for j in range(COLUNAS):
            t = j / (COLUNAS - 1)
            u = 2 * t - 1
            pontos.append((
                a + (b - a) * t,
                arredondar_pontas(y, u, comprimento, cabo_larg * 0.3, lamina_larg * 0.08),
                0.0))
            esp_cabo = cabo_esp * (1 - 0.5 * u * u)
            esp_lamina = lamina_esp * (0.12 + 0.88 * min(1.0, t * 1.5))
            espessuras.append(esp_cabo + (esp_lamina - esp_cabo) * lamina)

    return montar(pontos, espessuras, faces_da_grade(len(ys), COLUNAS))


class MESH_OT_objetos_faca(ObjetoBase, bpy.types.Operator):
    """Adiciona uma faca de mesa na posição do cursor 3D"""
    bl_idname = "mesh.objetos_faca"
    bl_label = "Faca"

    icone = 'MESH_PLANE'
    metalico = 1.0
    grupos = (
        ("Faca", ("comprimento",)),
        ("Cabo", ("cabo_larg", "cabo_esp")),
        ("Lâmina", ("lamina_comp", "lamina_larg", "lamina_esp")),
    )

    comprimento: medida("Comprimento", 0.22, 0.05, 0.4)
    cabo_larg: medida("Largura do cabo", 0.015, 0.003, 0.04)
    cabo_esp: medida("Espessura do cabo", 0.006, 0.001, 0.02)
    lamina_comp: medida("Comprimento da lâmina", 0.11, 0.01, 0.3)
    lamina_larg: medida("Largura da lâmina", 0.02, 0.005, 0.06)
    lamina_esp: medida("Espessura da lâmina", 0.0022, 0.0005, 0.006)
    cor: prop_cor(ACO)

    def gerar(self):
        return criar_geometria(
            self.comprimento, self.cabo_larg, self.cabo_esp, self.lamina_comp,
            self.lamina_larg, self.lamina_esp)
