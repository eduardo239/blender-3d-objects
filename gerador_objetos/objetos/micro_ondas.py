# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import medida
from ..eletro import CORPO, LUZ, PRETO, VIDRO, Eletrodomestico, Montagem


def criar_geometria(largura, altura, profundidade):
    meio = largura / 2
    pe = min(0.01, altura * 0.05)
    porta = min(0.03, profundidade * 0.1)
    frente = -profundidade
    divisa = meio - largura * 0.23  # onde termina a porta e começa o painel

    m = Montagem()
    m.caixa((-meio, frente + porta + 0.002, pe), (meio, 0.0, altura), CORPO, 0.005)
    for sx in (-1, 1):
        for y in (frente + porta + 0.04, -0.04):
            m.disco([(0.005, 0.0), (0.012, 0.0), (0.012, pe + 0.002), (0.005, pe + 0.002)],
                    sx * (meio - 0.04), y, 0.0, PRETO, lados=12)

    # Porta com janela escura.
    m.caixa((-meio, frente, pe), (divisa - 0.001, frente + porta + 0.004, altura), CORPO, 0.004)
    alto = altura - pe
    m.caixa((-meio + largura * 0.06, frente - 0.002, pe + alto * 0.14),
            (divisa - largura * 0.12, frente + 0.01, altura - alto * 0.14), VIDRO)
    m.puxador(divisa - largura * 0.05, frente, pe + alto / 2, alto * 0.72, True,
              min(0.014, largura * 0.03), 0.03)

    # Painel com visor, teclas e botão de abrir.
    m.caixa((divisa + 0.001, frente, pe), (meio, frente + porta + 0.004, altura), PRETO, 0.004)
    x0, x1 = divisa + largura * 0.03, meio - largura * 0.03
    m.caixa((x0, frente - 0.002, altura - alto * 0.24), (x1, frente + 0.01, altura - alto * 0.1),
            VIDRO)
    m.caixa((x0 + (x1 - x0) * 0.2, frente - 0.003, altura - alto * 0.2),
            (x1 - (x1 - x0) * 0.2, frente, altura - alto * 0.14), LUZ, 0.0008)
    passo_x, passo_z = (x1 - x0) / 3, alto * 0.11
    for linha in range(4):
        for coluna in range(3):
            x = x0 + passo_x * (coluna + 0.5)
            z = altura - alto * 0.33 - passo_z * linha
            m.caixa((x - passo_x * 0.38, frente - 0.003, z - passo_z * 0.34),
                    (x + passo_x * 0.38, frente + 0.002, z + passo_z * 0.34), CORPO, 0.001)
    m.caixa((x0, frente - 0.004, pe + alto * 0.08), (x1, frente + 0.002, pe + alto * 0.2), CORPO)
    return m.terminar()


class MESH_OT_objetos_micro_ondas(Eletrodomestico, bpy.types.Operator):
    """Adiciona um micro-ondas na posição do cursor 3D"""
    bl_idname = "mesh.objetos_micro_ondas"
    bl_label = "Micro-ondas"

    icone = 'MOD_WAVE'
    grupos = (
        ("Micro-ondas", ("largura", "altura", "profundidade", "inox")),
    )

    largura: medida("Largura", 0.48, 0.25, 0.8)
    altura: medida("Altura", 0.28, 0.15, 0.5)
    profundidade: medida("Profundidade", 0.37, 0.2, 0.6)

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade)
