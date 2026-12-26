# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..moveis import (
    MADEIRA_X, MADEIRA_Z, METAL, MovelDeGavetas, criar_gaveteiro, pe_palito)

ESPELHO, LUZ, ESTOFADO = 5, 6, 7


def criar_lampada(m, x, y, z):
    """Lâmpada redonda de camarim, virada para a frente."""
    r = 0.022
    m.disco([(r * 0.4, -0.004), (r * 0.8, -0.004), (r * 0.8, 0.008), (r * 0.4, 0.008)], x, y, z,
            METAL, True, 16)
    m.disco([(r * 0.5, 0.006), *((r * cos(a), 0.024 + r * sin(a))
                                for a in (-0.9, -0.45, 0.0, 0.45, 0.9)), (r * 0.2, 0.0455)],
            x, y, z, LUZ, True, 16)


def criar_espelho(m, tipo, largura, base, alto):
    """Espelho apoiado no fundo do tampo."""
    y = -0.03
    if tipo == 'REDONDO':
        r = min(alto, largura * 0.9) / 2
        z = base + r + 0.03
        m.disco([(r * 0.5, -0.012), (r, -0.012), (r, 0.006), (r - 0.012, 0.008),
                 (r * 0.5, 0.008)], 0.0, y, z, MADEIRA_X, True, 48)
        m.disco([(r * 0.5, 0.006), (r - 0.014, 0.006), (r - 0.015, 0.0095), (r * 0.5, 0.0095)],
                0.0, y, z, ESPELHO, True, 48)
        m.caixa((-r * 0.45, -0.05, base - 0.002), (r * 0.45, -0.01, base + 0.045), MADEIRA_X, 0.004)
        return
    meio = largura * (0.46 if tipo == 'CAMARIM' else 0.36)
    moldura = min(0.075, meio * 0.25) if tipo == 'CAMARIM' else 0.022
    z0, z1 = base - 0.001, base + alto
    m.caixa((-meio, y - 0.012, z0), (meio, y + 0.012, z1), MADEIRA_X, 0.003)
    m.caixa((-meio + moldura, y - 0.0145, z0 + moldura), (meio - moldura, y - 0.01, z1 - moldura),
            ESPELHO, 0.0005)
    if tipo == 'CAMARIM':
        x, f = meio - moldura / 2, y - 0.012
        n = max(2, round((alto - moldura) / 0.14))
        for i in range(n):
            z = z0 + moldura / 2 + (alto - moldura) * (i + 0.5) / n
            for s in (-1, 1):
                criar_lampada(m, s * x, f, z)
        n = max(2, round(2 * x / 0.16))
        for i in range(1, n):
            criar_lampada(m, -x + 2 * x * i / n, f, z1 - moldura / 2)


def criar_banqueta(m, y, altura):
    r, topo = 0.18, altura
    m.disco([(r * 0.4, topo - 0.09), (r * 0.93, topo - 0.09), (r * 0.99, topo - 0.08),
             (r * 1.02, topo - 0.05), (r * 0.98, topo - 0.02), (r * 0.88, topo - 0.004),
             (r * 0.6, topo), (r * 0.2, topo)], 0.0, y, 0.0, ESTOFADO, lados=32)
    m.disco([(r * 0.4, topo - 0.108), (r * 0.9, topo - 0.108), (r * 0.9, topo - 0.088),
             (r * 0.4, topo - 0.088)], 0.0, y, 0.0, MADEIRA_X, lados=32)
    for i in range(4):
        a = pi / 4 + pi / 2 * i
        c, s = cos(a), sin(a)
        pe_palito(m, r * 0.62 * c, y + r * 0.62 * s, 0.0, topo - 0.106, 0.017, 0.045 * c, 0.045 * s)


def criar_geometria(largura, altura, profundidade, gavetas, puxador, abertura, espelho,
                    espelho_alt, banqueta):
    meio, p = largura / 2, profundidade
    alto = min(0.13, altura * 0.2)
    tampo = 0.02
    z0 = altura - tampo - alto
    m = Montagem()
    criar_gaveteiro(m, -meio + 0.006, meio - 0.006, p - 0.006, z0, altura - tampo + 0.001, 1,
                    gavetas, puxador, abertura)
    m.caixa((-meio, -p, altura - tampo), (meio, 0.0, altura), MADEIRA_X, 0.004)
    for sx in (-1, 1):
        for y, sy in ((-p + 0.05, -1), (-0.05, 1)):
            pe_palito(m, sx * (meio - 0.06), y, 0.0, z0 + 0.002, 0.021, sx * 0.03, sy * 0.012,
                      MADEIRA_Z)
    if espelho != 'SEM':
        criar_espelho(m, espelho, largura, altura, espelho_alt)
    if banqueta:
        criar_banqueta(m, -p - 0.12, min(0.46, z0 - 0.06))
    return m.terminar()


class MESH_OT_objetos_penteadeira(MovelDeGavetas, bpy.types.Operator):
    """Adiciona uma penteadeira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_penteadeira"
    bl_label = "Penteadeira"

    icone = 'MOD_MIRROR'
    veios = 'XYZXXXXX'

    largura: medida("Largura", 1.0, 0.6, 1.6)
    altura: medida("Altura", 0.77, 0.6, 0.9, "Do chão até em cima do tampo")
    profundidade: medida("Profundidade", 0.42, 0.3, 0.6)
    gavetas: IntProperty(name="Gavetas", default=2, min=1, max=4)
    espelho: EnumProperty(name="Espelho", items=(
        ('CAMARIM', "Camarim", "Com lâmpadas em volta"), ('REDONDO', "Redondo", ""),
        ('RETANGULAR', "Retangular", ""), ('SEM', "Sem espelho", "")))
    espelho_alt: medida("Altura do espelho", 0.7, 0.3, 1)
    aceso: BoolProperty(name="Lâmpadas acesas", default=True)
    banqueta: BoolProperty(name="Banqueta", default=True)
    cor_estofado: prop_cor((0.5, 0.27, 0.24, 1.0), "Cor da banqueta")

    @property
    def grupos(self):
        espelho = (*(("espelho_alt",) if self.espelho != 'SEM' else ()),
                   *(("aceso",) if self.espelho == 'CAMARIM' else ()))
        return (("Medidas", ("largura", "altura", "profundidade")),
                ("Partes", ("gavetas", "puxador", "abertura", "banqueta")),
                ("Espelho", ("espelho", *espelho)))

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_estofado",) if self.banqueta else ()))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.gavetas,
                               self.puxador, self.abertura, self.espelho, self.espelho_alt,
                               self.banqueta)

    def materiais(self):
        return [
            *super().materiais(),
            criar_material("Espelho", (0.9, 0.9, 0.9, 1.0), metalico=1.0, rugosidade=0.01),
            criar_material("Lâmpada", (1.0, 0.84, 0.62, 1.0), rugosidade=0.3,
                           emissao=6.0 if self.aceso else 0.0),
            criar_tecido("Estofado", self.cor_estofado),
        ]
