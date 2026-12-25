# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty

from ..base import medida
from ..eletro import CORPO, LUZ, PRETO, VIDRO, Eletrodomestico, Montagem


def criar_geometria(modelo, largura, altura, profundidade):
    meio = largura / 2
    porta = min(0.06, profundidade * 0.15)  # espessura das portas
    pe = min(0.05, altura * 0.05)
    vao = 0.006
    frente = -profundidade
    canto = porta * 0.22

    m = Montagem()
    m.caixa((-meio, frente + porta + vao, pe), (meio, 0.0, altura), CORPO, 0.006)
    m.caixa((-meio + 0.015, frente + porta + 0.03, 0.0), (meio - 0.015, -0.03, pe + 0.002), PRETO)

    def folha(x0, x1, z0, z1):
        m.caixa((x0, frente, z0), (x1, frente + porta, z1), CORPO, canto)
        # Borracha entre a porta e o corpo.
        m.caixa((x0 + 0.012, frente + porta - 0.004, z0 + 0.012),
                (x1 - 0.012, frente + porta + vao + 0.004, z1 - 0.012), PRETO)

    recuo = min(0.05, largura * 0.09)
    if modelo == 'LADO':
        # O freezer, à esquerda, é um pouco mais estreito.
        divisa = -meio + largura * 0.44
        folha(-meio, divisa - vao / 2, pe, altura)
        folha(divisa + vao / 2, meio, pe, altura)
        z, tamanho = altura * 0.55, altura * 0.5
        m.puxador(divisa - recuo, frente, z, tamanho, True, 0.02, 0.045)
        m.puxador(divisa + recuo, frente, z, tamanho, True, 0.02, 0.045)
        # Dispensador de água e gelo.
        x = (-meio + divisa - recuo) / 2
        l = largura * 0.11
        m.caixa((x - l, frente - 0.003, altura * 0.5), (x + l, frente + 0.01, altura * 0.72),
                VIDRO)
        m.caixa((x - l * 0.6, frente - 0.005, altura * 0.68),
                (x + l * 0.6, frente, altura * 0.695), LUZ, 0.001)
        m.caixa((x - l * 0.25, frente - 0.018, altura * 0.6),
                (x + l * 0.25, frente, altura * 0.64), PRETO)
        m.caixa((x - l * 0.9, frente - 0.016, altura * 0.505),
                (x + l * 0.9, frente, altura * 0.515), PRETO)
    else:
        # Freezer em cima (duplex) ou embaixo (inverse).
        em_cima = modelo == 'DUPLEX'
        divisa = pe + (altura - pe) * (0.7 if em_cima else 0.34)
        folha(-meio, meio, pe, divisa - vao / 2)
        folha(-meio, meio, divisa + vao / 2, altura)
        x = -meio + recuo
        for z0, z1, junto_do_topo in ((pe, divisa, True), (divisa, altura, False)):
            tamanho = min(0.55, (z1 - z0) * 0.6)
            z = z1 - 0.05 - tamanho / 2 if junto_do_topo else z0 + 0.05 + tamanho / 2
            m.puxador(x, frente, z, tamanho, True, 0.02, 0.045)
        z = divisa + (altura - divisa) * 0.8
        m.caixa((-0.07, frente - 0.002, z - 0.014), (0.07, frente + 0.01, z + 0.014), VIDRO)
        m.caixa((-0.02, frente - 0.003, z - 0.005), (0.02, frente, z + 0.005), LUZ, 0.0008)
    return m.terminar()


class MESH_OT_objetos_geladeira(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma geladeira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_geladeira"
    bl_label = "Geladeira"

    icone = 'FREEZE'
    grupos = (
        ("Geladeira", ("modelo", "largura", "altura", "profundidade", "inox")),
    )

    modelo: EnumProperty(name="Modelo", items=(
        ('DUPLEX', "Duplex", "Freezer em cima"),
        ('INVERSE', "Inverse", "Freezer embaixo"),
        ('LADO', "Side by side", "Duas portas lado a lado, com dispensador de água"),
    ), default='INVERSE')
    largura: medida("Largura", 0.7, 0.45, 1.2)
    altura: medida("Altura", 1.85, 0.8, 2.2)
    profundidade: medida("Profundidade", 0.68, 0.4, 0.9)

    def gerar(self):
        return criar_geometria(self.modelo, self.largura, self.altura, self.profundidade)
