# SPDX-License-Identifier: GPL-3.0-or-later
from math import pi

import bpy
from bpy.props import BoolProperty, FloatProperty

from ..base import criar_material, medida, prop_cor
from ..cozinha import EIXO_Y, barra, liquido, vasilha
from ..eletro import CORPO, LUZ, METAL, PRETO, Eletrodomestico, Montagem
from ..geometria import anel_retangular, curva, virar

VIDRO_CLARO, LIQUIDO = 5, 6


def criar_geometria(altura, largura, cheio, com_tampa):
    h, w = altura, min(largura, altura * 0.7)
    meio = w / 2
    hb = h * 0.36  # altura do motor
    m = Montagem()

    def anel(k, z):
        return anel_retangular(0.0, 0.0, meio * k, meio * k, meio * k * 0.42, z)

    corpo = ((0.0, 1.0), (0.12, 1.0), (0.5, 0.9), (0.85, 0.7), (1.0, 0.66))
    pe = h * 0.012
    m.aneis([anel(0.5, pe), anel(0.96, pe), *(anel(curva(corpo, t), pe + (hb - pe) * t) for t in
                                              (0.02, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.97)),
             anel(0.62, hb), anel(0.3, hb)], CORPO)
    for x in (-meio * 0.7, meio * 0.7):
        for y in (-meio * 0.7, meio * 0.7):
            q = w * 0.05
            m.disco([(q * 0.4, 0.0), (q, 0.0), (q, pe * 1.6), (q * 0.4, pe * 1.6)], x, y, 0.0,
                    PRETO, lados=12)
    # Botão da frente, com a marcação em volta.
    zb = pe + (hb - pe) * 0.36
    y = -meio * curva(corpo, 0.36)
    q = w * 0.13
    m.disco([(q * 0.6, -w * 0.03), (q * 1.45, -w * 0.03), (q * 1.45, w * 0.022),
             (q * 1.35, w * 0.03), (q * 0.6, w * 0.03)], 0.0, y, zb, PRETO, True, 32)
    m.botao(0.0, y - w * 0.028, zb, q, w * 0.12)
    m.disco([(q * 0.06, 0.0), (q * 0.13, 0.0), (q * 0.13, w * 0.034), (q * 0.06, w * 0.036)], 0.0,
            y, zb + q * 1.28, LUZ, True, 12)

    # Encaixe e copo, que abre um pouco para cima.
    rj = w * 0.42
    hj = h * 0.5
    zj = hb + h * 0.045
    m.disco([(rj * 0.4, hb - h * 0.005), (rj * 0.86, hb - h * 0.005), (rj * 0.84, hb + h * 0.03),
             (rj * 0.8, zj + h * 0.012), (rj * 0.4, zj + h * 0.012)], 0.0, 0.0, 0.0, PRETO,
             lados=40)
    parede = rj * 0.05
    canto = rj * 0.14

    def raio(z):
        return rj * curva(((0, 0.74), (0.6, 0.9), (1, 1.0)), z / hj)

    vasilha(m, raio, hj, parede, parede * 2, canto, zj + h * 0.012, VIDRO_CLARO, VIDRO_CLARO)
    if cheio:
        nivel = parede * 2 + canto + (hj * 0.86 - parede * 2 - canto) * cheio
        liquido(m, raio, parede, parede * 2, canto, max(nivel, parede * 2 + canto * 1.4),
                zj + h * 0.012, LIQUIDO)
    # Lâminas.
    z = zj + h * 0.012 + parede * 2
    m.disco([(rj * 0.05, -parede * 0.4), (rj * 0.16, -parede * 0.4), (rj * 0.12, rj * 0.12),
             (rj * 0.04, rj * 0.24)], 0.0, 0.0, z, METAL, lados=16)
    for i, sobe in enumerate((0.3, -0.02, 0.3, -0.02)):
        lamina = Montagem()
        barra(lamina, [(0.0, 0.0, z + rj * 0.13), (rj * 0.2, 0.0, z + rj * 0.14),
                       (rj * 0.42, 0.0, z + rj * (0.13 + sobe * 0.6))], EIXO_Y,
              ((0, rj * 0.12), (0.6, rj * 0.12), (1, rj * 0.04)), rj * 0.02, METAL, 3, 8)
        verts, faces, material = lamina.partes[0]
        m.partes.append((virar(verts, pi / 2 * i + 0.4), faces, material))

    # Alça.
    z0, topo = zj + h * 0.012, zj + h * 0.012 + hj
    a, b = z0 + hj * 0.87, z0 + hj * 0.2
    sai = rj * 0.62
    ra, rb = raio(hj * 0.87) - parede * 0.5, raio(hj * 0.2) - parede * 0.5
    barra(m, [(ra, 0.0, a), (ra + sai * 0.7, 0.0, a + hj * 0.02), (ra + sai, 0.0, a - hj * 0.12),
              (ra + sai * 0.85, 0.0, (a + b) / 2), (rb + sai * 0.75, 0.0, b + hj * 0.06),
              (rb, 0.0, b)], EIXO_Y, w * 0.13, w * 0.08, PRETO, 5)
    if com_tampa:
        m.disco([(rj * 0.4, topo - hj * 0.06), (rj * 0.9, topo - hj * 0.06),
                 (rj * 0.915, topo + hj * 0.003), (rj * 1.05, topo + hj * 0.003),
                 (rj * 1.05, topo + hj * 0.05), (rj * 0.97, topo + hj * 0.075),
                 (rj * 0.4, topo + hj * 0.08)], 0.0, 0.0, 0.0, PRETO, lados=40)
        m.disco([(rj * 0.2, topo + hj * 0.07), (rj * 0.4, topo + hj * 0.07),
                 (rj * 0.37, topo + hj * 0.14), (rj * 0.33, topo + hj * 0.155),
                 (rj * 0.15, topo + hj * 0.155)], 0.0, 0.0, 0.0, PRETO, lados=32)
    return m.terminar()


class MESH_OT_objetos_liquidificador(Eletrodomestico, bpy.types.Operator):
    """Adiciona um liquidificador na posição do cursor 3D"""
    bl_idname = "mesh.objetos_liquidificador"
    bl_label = "Liquidificador"

    icone = 'FORCE_VORTEX'
    grupos = (("Liquidificador", ("altura", "largura", "tampa", "cheio", "cor_liquido", "inox")),)

    altura: medida("Altura", 0.4, 0.2, 0.6)
    largura: medida("Largura", 0.18, 0.1, 0.3, "Do motor, sem a alça")
    tampa: BoolProperty(name="Tampa", default=True)
    cheio: FloatProperty(name="Suco", description="Quanto o copo está cheio (0 deixa vazio)",
                         default=0.0, min=0, max=1, subtype='FACTOR')
    cor_liquido: prop_cor((0.75, 0.16, 0.14, 1.0), "Cor do suco")
    cor: prop_cor((0.45, 0.02, 0.02, 1.0))
    inox: BoolProperty(name="Acabamento metálico", default=False,
                       description="Desligado, fica com pintura esmaltada")

    def gerar(self):
        return criar_geometria(self.altura, self.largura, self.cheio, self.tampa)

    def materiais(self):
        return [*super().materiais(),
                criar_material("Vidro do copo", (1.0, 1.0, 1.0, 1.0), rugosidade=0.0,
                               transmissao=1.0),
                criar_material("Suco", self.cor_liquido, rugosidade=0.25)]
