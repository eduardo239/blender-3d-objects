# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty

from ..base import criar_material, medida, prop_cor
from ..eletro import CORPO, LUZ, METAL, PRETO, Eletrodomestico, Montagem
from ..geometria import anel_retangular, ligar_aneis, placa

MIOLO, CASCA = 5, 6

# Contorno de uma fatia de pão de forma, com largura e altura 1.
FATIA = ((-0.42, 0.02), (-0.2, 0.0), (0.2, 0.0), (0.42, 0.02), (0.45, 0.1), (0.45, 0.35),
         (0.44, 0.58), (0.49, 0.66), (0.5, 0.78), (0.46, 0.9), (0.34, 0.97), (0.15, 1.0),
         (-0.15, 1.0), (-0.34, 0.97), (-0.46, 0.9), (-0.5, 0.78), (-0.49, 0.66), (-0.44, 0.58),
         (-0.45, 0.35), (-0.45, 0.1))


def fatia_de_pao(m, x, y, z, largura, altura, grossura):
    """Fatia em pé, de frente para -Y, com a casca em volta."""
    aneis = []
    for dy, k in ((0.5, 0.5), (0.5, 0.93), (0.42, 1.0), (-0.42, 1.0), (-0.5, 0.93), (-0.5, 0.5)):
        aneis.append([(x + a * k * largura, y + dy * grossura, z + (0.5 + (b - 0.5) * k) * altura)
                      for a, b in FATIA])
    verts, faces = ligar_aneis(aneis)
    n = len(FATIA)
    m.partes.append((verts, faces, [MIOLO if i in (0, 4) else CASCA for i in range(5)
                                    for _ in range(n)] + [MIOLO] * 2))


def criar_geometria(largura, altura, profundidade, pao):
    w, h, p = largura / 2, altura, profundidade / 2
    menor = min(w, p)
    m = Montagem()
    pe = h * 0.05

    def anel(recuo, z):
        return anel_retangular(0.0, 0.0, w - recuo, p - recuo, menor * 0.45 - recuo * 0.4, z)

    a = menor * 0.16
    # Base preta e corpo.
    m.aneis([anel(menor * 0.5, 0.0), anel(a * 0.6, 0.0), anel(a * 0.35, h * 0.01),
             anel(a * 0.2, pe * 1.3), anel(menor * 0.5, pe * 1.3)], PRETO)
    m.aneis([anel(menor * 0.5, pe), anel(a * 0.25, pe), anel(0.0, pe + a * 0.3),
             anel(0.0, h * 0.3), anel(0.0, h * 0.6), anel(0.0, h - a * 1.6),
             anel(a * 0.12, h - a * 0.8),
             anel(a * 0.5, h - a * 0.2), anel(a * 1.1, h), anel(menor * 0.8, h)], CORPO)

    # Duas aberturas, com moldura de metal e fundo escuro.
    meia, vao = w * 0.76, p * 0.17
    for s in (-1, 1):
        y = s * p * 0.36
        fora = (-meia - vao * 0.4, y - vao * 1.4, meia + vao * 0.4, y + vao * 1.4)
        furo = (-meia, y - vao, meia, y + vao)
        m.partes.append((*placa([fora], [furo], h - h * 0.01, h + h * 0.012, vao * 0.15), METAL))
        m.caixa((-meia - vao * 0.1, y - vao * 1.1, h - h * 0.01),
                (meia + vao * 0.1, y + vao * 1.1, h + h * 0.0025), PRETO, 0.0005)
        if pao:
            lado = min(meia * 1.6, h * 0.62)
            fatia_de_pao(m, 0.0, y, h - lado * 0.62, lado, lado, vao * 1.3)

    # Alavanca no lado direito.
    m.caixa((w - a * 0.2, -p * 0.06, h * 0.25), (w + 0.0012, p * 0.06, h * 0.8), PRETO, 0.0008)
    m.caixa((w - a * 0.1, -p * 0.035, h * 0.64), (w + menor * 0.14, p * 0.035, h * 0.67), METAL,
            0.001)
    m.almofada((w + menor * 0.09, -p * 0.3, h * 0.6), (w + menor * 0.27, p * 0.3, h * 0.71),
               menor * 0.06, PRETO)
    # Botão de tempo e teclas na frente.
    r = min(h * 0.1, w * 0.12)
    x, z = w * 0.55, h * 0.3
    m.disco([(r * 0.6, -0.002), (r * 1.3, -0.002), (r * 1.3, 0.0012), (r * 0.6, 0.002)], x, -p, z,
            PRETO, True, 28)
    m.botao(x, -p - 0.0012, z, r, r * 0.8)
    for i in range(3):
        m.disco([(r * 0.12, -0.002), (r * 0.3, -0.002), (r * 0.3, r * 0.14), (r * 0.12, r * 0.18)],
                x - r * (2.1 + 0.9 * i), -p, z, LUZ if i == 0 else PRETO, True, 14)
    return m.terminar()


class MESH_OT_objetos_torradeira(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma torradeira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_torradeira"
    bl_label = "Torradeira"

    icone = 'MOD_SOLIDIFY'
    grupos = (("Torradeira", ("largura", "altura", "profundidade", "pao", "inox")),)

    largura: medida("Largura", 0.28, 0.18, 0.42)
    altura: medida("Altura", 0.19, 0.12, 0.28)
    profundidade: medida("Profundidade", 0.17, 0.1, 0.26)
    pao: BoolProperty(name="Fatias de pão", default=True)
    cor: prop_cor((0.5, 0.51, 0.52, 1.0))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.pao)

    def materiais(self):
        return [*super().materiais(),
                criar_material("Miolo", (0.62, 0.36, 0.14, 1.0), rugosidade=0.9),
                criar_material("Casca", (0.24, 0.09, 0.025, 1.0), rugosidade=0.8)]
