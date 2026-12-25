# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import medida
from ..eletro import CORPO, LUZ, PRETO, VIDRO, Eletrodomestico, Montagem


def criar_geometria(largura, altura, profundidade, rodape):
    meio = largura / 2
    rodape = min(rodape, altura * 0.25)
    porta = min(0.04, profundidade * 0.1)
    frente = -profundidade
    painel = altura - min(0.11, altura * 0.15)  # onde começa o painel

    m = Montagem()
    m.caixa((-meio, frente + porta + 0.003, rodape), (meio, 0.0, altura), CORPO)
    m.caixa((-meio + 0.005, frente + porta + 0.035, 0.0), (meio - 0.005, -0.02, rodape + 0.002),
            PRETO)
    m.caixa((-meio, frente, rodape), (meio, frente + porta + 0.005, painel - 0.004), CORPO, 0.004)
    m.puxador(0.0, frente, painel - 0.055, largura * 0.8, False, 0.018, 0.045)

    # Painel de comando com visor e teclas.
    m.caixa((-meio, frente, painel), (meio, frente + porta + 0.005, altura), VIDRO, 0.004)
    z = (painel + altura) / 2
    alto = altura - painel
    m.caixa((-largura * 0.07, frente - 0.0015, z - alto * 0.12),
            (largura * 0.07, frente + 0.002, z + alto * 0.12), LUZ, 0.0005)
    raio = min(0.009, alto * 0.14, largura * 0.016)
    for lado in (-1, 1):
        for i in range(4):
            m.disco([(raio * 0.5, -0.002), (raio, -0.002), (raio, 0.002), (raio * 0.5, 0.002)],
                    lado * largura * (0.16 + 0.08 * i), frente, z, CORPO, de_frente=True, lados=12)
    return m.terminar()


class MESH_OT_objetos_lava_loucas(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma lava-louças na posição do cursor 3D"""
    bl_idname = "mesh.objetos_lava_loucas"
    bl_label = "Lava-louças"

    icone = 'MATFLUID'
    grupos = (
        ("Lava-louças", ("largura", "altura", "profundidade", "rodape", "inox")),
    )

    largura: medida("Largura", 0.6, 0.4, 0.9)
    altura: medida("Altura", 0.86, 0.45, 1.1, "Cabe embaixo de um tampo de 0,90 m")
    profundidade: medida("Profundidade", 0.58, 0.4, 0.8)
    rodape: medida("Altura do rodapé", 0.1, 0.02, 0.2)

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.rodape)
