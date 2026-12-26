# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, IntProperty

from ..base import ObjetoBase, criar_tecido, medida, prop_cor
from ..geometria import faces_da_grade


def criar_geometria(formato, comprimento, largura, espessura, gomo):
    """Tapete felpudo: uma grade em que a espessura forma os gomos."""
    if formato == 'VASO':
        # Faixa em U, que abraça o pé do vaso sanitário.
        faixa = min(largura * 0.36, comprimento * 0.36)
        raio = comprimento / 2 - faixa / 2  # do meio da faixa
        reto = max(0.05, largura - comprimento / 2)
        total = 2 * reto + pi * raio
        a, b = total, faixa

        def lugar(s, v):
            if s < reto:
                return -raio + v, -s + reto
            if s > reto + pi * raio:
                return raio - v, s - reto - pi * raio
            g = pi + (s - reto) / raio
            return (raio - v) * cos(g), (raio - v) * sin(g)
    else:
        a, b = comprimento, min(largura, comprimento)

        def lugar(s, v):
            x = s - a / 2
            if formato == 'OVAL':
                p, q = 2 * x / a, 2 * v / b
                return x * (1 - q * q / 2) ** 0.5, v * (1 - p * p / 2) ** 0.5
            # Quinas um pouco arredondadas.
            k = 0.03 * (2 * x / a) ** 8 * (2 * v / b) ** 8
            return x * (1 - k), v * (1 - k)

    gomos_x, gomos_y = max(3, min(45, round(a / gomo))), max(2, min(30, round(b / gomo)))
    nx, ny = gomos_x * 3, gomos_y * 3
    cima, baixo = [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = lugar(a * i / nx, b * (j / ny - 0.5))
            alto = abs(sin(pi * gomos_x * i / nx) * sin(pi * gomos_y * j / ny)) ** 0.7
            cima.append((x, y, espessura * (0.42 + 0.58 * alto)))
            baixo.append((x, y, 0.0))
    faces = faces_da_grade(nx + 1, ny + 1)
    n = len(cima)
    solido = [tuple(reversed(face)) for face in faces]
    solido += [tuple(k + n for k in face) for face in faces]
    arestas = {(face[k], face[(k + 1) % 4]) for face in faces for k in range(4)}
    solido += [(p, q, q + n, p + n) for p, q in sorted(arestas) if (q, p) not in arestas]
    return cima + baixo, solido


class MESH_OT_objetos_tapete_banheiro(ObjetoBase, bpy.types.Operator):
    """Adiciona um tapete de banheiro felpudo na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tapete_banheiro"
    bl_label = "Tapete de banheiro"

    icone = 'MESH_GRID'
    grupos = (("Tapete", ("formato", "comprimento", "largura", "espessura", "gomo")),)

    formato: EnumProperty(name="Formato", items=(
        ('RETANGULAR', "Retangular", ""), ('OVAL', "Oval", ""),
        ('VASO', "Para o vaso", "Em U, em volta do pé do vaso sanitário")))
    comprimento: medida("Comprimento", 0.75, 0.4, 1.5)
    largura: medida("Largura", 0.48, 0.3, 1.0)
    espessura: medida("Espessura", 0.022, 0.008, 0.05)
    gomo: medida("Tamanho dos gomos", 0.028, 0.02, 0.06)
    cor: prop_cor((0.42, 0.5, 0.5, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.formato, self.comprimento, self.largura, self.espessura,
                               self.gomo)

    def materiais(self):
        return [criar_tecido("Felpa", self.cor, 160.0)]
