# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty

from ..base import criar_material, medida, prop_cor
from ..eletro import CORPO, LUZ, METAL, PRETO, VIDRO, Eletrodomestico, Montagem
from ..rotacao import girar_anel

TAMBOR = 5


def criar_geometria(largura, altura, profundidade):
    meio, menor = largura / 2, min(largura, altura)
    pe = min(0.012, altura * 0.03)
    alto = altura - pe
    f = -profundidade  # face da frente
    painel = altura - alto * 0.15  # onde começa o painel de controle
    rodape = pe + alto * 0.11
    m = Montagem()

    def anel(contorno, x, z, y, material, lados=64):
        """Anel virado para a frente; o contorno é (raio, distância para fora)."""
        verts, faces = girar_anel(contorno, lados)
        m.partes.append(([(x + a, y - h, z + b) for a, b, h in verts], faces, material))

    # Gabinete, com a frente em três partes.
    r = min(largura * 0.31, (painel - rodape) * 0.44)
    zc = (painel + rodape) / 2
    m.caixa((-meio, f + 0.02, pe), (meio, 0.0, altura - 0.022), CORPO, 0.006)
    m.caixa((-meio - 0.001, f - 0.004, altura - 0.024), (meio + 0.001, 0.0, altura), CORPO, 0.005)
    m.caixa((-meio, f, painel + 0.0015), (meio, f + 0.024, altura - 0.0255), CORPO, 0.004)
    m.caixa((-meio, f, rodape + 0.0015), (meio, f + 0.024, painel - 0.0015), CORPO, 0.004)
    m.caixa((-meio, f + 0.003, pe), (meio, f + 0.024, rodape - 0.0015), CORPO, 0.004)
    for sx in (-1, 1):
        for y in (f * 0.12, f * 0.88):
            q = menor * 0.035
            m.disco([(q * 0.5, 0.0), (q, 0.0), (q, pe * 1.3), (q * 0.5, pe * 1.3)],
                    sx * meio * 0.8, y, 0.0, PRETO, lados=16)

    # Porta redonda: aro, borracha, vidro abaulado e o tambor que aparece por trás dele.
    s = r / 0.18
    anel([(r * 0.8, -0.001), (r * 1.14, -0.001), (r * 1.16, 0.006 * s), (r * 1.13, 0.02 * s),
          (r * 1.02, 0.036 * s), (r * 0.92, 0.036 * s), (r * 0.84, 0.024 * s),
          (r * 0.8, 0.012 * s)], 0.0, zc, f, METAL)
    anel([(r * 0.7, 0.0), (r * 0.82, 0.0), (r * 0.85, 0.014 * s), (r * 0.83, 0.024 * s),
          (r * 0.78, 0.022 * s), (r * 0.7, 0.012 * s)], 0.0, zc, f, PRETO)
    m.disco([(r * 0.3, 0.001), (r * 0.74, 0.001), (r * 0.76, 0.002), (r * 0.3, 0.002)],
            0.0, f, zc, TAMBOR, True, 48)
    # Furinhos do tambor, em três voltas.
    for volta, n in ((0.2, 6), (0.4, 12), (0.6, 18)):
        for i in range(n):
            a = 2 * pi * i / n
            q = r * 0.028
            m.disco([(q * 0.4, 0.0), (q, 0.0), (q, 0.0008), (q * 0.4, 0.0008)],
                    r * volta * cos(a), f - 0.002, zc + r * volta * sin(a), PRETO, True, 8)
    m.disco([(r * 0.3, 0.004), (r * 0.8, 0.004), (r * 0.8, 0.02 * s), (r * 0.72, 0.034 * s),
             (r * 0.5, 0.046 * s), (r * 0.25, 0.052 * s)], 0.0, f, zc, VIDRO, True, 48)
    # Puxador da porta.
    m.caixa((r * 1.0, f - 0.045 * s, zc - r * 0.2), (r * 1.12, f - 0.014 * s, zc + r * 0.2), METAL,
            0.006 * s)

    # Painel: gaveta do sabão, botão giratório, visor e teclas.
    zp = (painel + altura - 0.024) / 2
    h = (altura - 0.024 - painel) * 0.36
    m.caixa((-meio * 0.93, f - 0.004, zp - h), (-meio * 0.4, f + 0.004, zp + h), CORPO, 0.003)
    m.caixa((-meio * 0.8, f - 0.0055, zp - h * 0.75), (-meio * 0.53, f, zp - h * 0.35), PRETO,
            0.002)
    m.disco([(h * 0.6, -0.001), (h * 1.1, -0.001), (h * 1.1, 0.0015), (h * 0.6, 0.0015)],
            0.0, f, zp, PRETO, True, 40)
    m.botao(0.0, f - 0.001, zp, h * 0.82, 0.022)
    m.caixa((-h * 0.05, f - 0.0238, zp + h * 0.35), (h * 0.05, f - 0.022, zp + h * 0.7), PRETO,
            0.0004)
    x0, x1 = meio * 0.3, meio * 0.92
    m.caixa((x0, f - 0.002, zp - h * 0.8), (x1, f + 0.004, zp + h * 0.8), PRETO, 0.002)
    m.caixa((x0 + (x1 - x0) * 0.08, f - 0.0026, zp - h * 0.4),
            (x0 + (x1 - x0) * 0.45, f - 0.001, zp + h * 0.4), LUZ, 0.0004)
    q = h * 0.12
    for i in range(3):
        m.disco([(q * 0.4, 0.0), (q, 0.0), (q, 0.001), (q * 0.4, 0.001)],
                x0 + (x1 - x0) * (0.6 + 0.14 * i), f - 0.002, zp, LUZ, True, 12)
    # Tampinha do filtro.
    q = min((rodape - pe) * 0.3, meio * 0.2)
    zq = (pe + rodape) / 2
    m.caixa((meio * 0.55, f, zq - q), (meio * 0.88, f + 0.006, zq + q), CORPO, 0.003)
    return m.terminar()


class MESH_OT_objetos_maquina_lavar(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma máquina de lavar frontal na posição do cursor 3D"""
    bl_idname = "mesh.objetos_maquina_lavar"
    bl_label = "Máquina de lavar frontal"

    icone = 'MATFLUID'
    grupos = (
        ("Máquina de lavar", ("largura", "altura", "profundidade", "inox")),
    )

    largura: medida("Largura", 0.6, 0.4, 0.8)
    altura: medida("Altura", 0.85, 0.6, 1.2)
    profundidade: medida("Profundidade", 0.58, 0.35, 0.8)
    inox: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=False)
    cor: prop_cor((0.8, 0.8, 0.8, 1.0))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade)

    def materiais(self):
        materiais = super().materiais()
        # O vidro da porta é claro, para o tambor aparecer.
        materiais[VIDRO] = criar_material("Vidro da porta", (0.55, 0.6, 0.65, 1.0),
                                          rugosidade=0.02, transmissao=1.0, ior=1.3)
        return [*materiais,
                criar_material("Tambor", (0.5, 0.5, 0.5, 1.0), metalico=1.0, rugosidade=0.3)]
