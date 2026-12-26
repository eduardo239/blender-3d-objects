# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, FloatProperty

from ..base import ObjetoDeMadeira, criar_material, criar_tecido_fino, medida, prop_cor
from ..eletro import Montagem
from ..luminarias import (
    BASE, CUPULAS, LAMPADA, METAL, criar_cupula, criar_lampada, medidas_da_cupula)
from ..moveis import pe_palito
from ..rotacao import afastar


def criar_arco(m, altura, diametro, alcance):
    """Haste em arco, com base pesada e cúpula de metal na ponta. Devolve onde fica a luz."""
    r = min(diametro / 2, altura * 0.16)
    b = min(0.17, alcance * 0.25)
    m.disco([(b * 0.4, 0.0), (b * 0.98, 0.0), (b, 0.004), (b, 0.046), (b * 0.97, 0.05),
             (b * 0.3, 0.05)], 0.0, 0.0, 0.0, BASE, lados=40)
    m.disco([(0.008, 0.048), (0.02, 0.048), (0.02, 0.085), (0.017, 0.09), (0.008, 0.09)], 0.0, 0.0,
            0.0, METAL, lados=20)
    # Sobe reta e faz meia elipse até a ponta.
    reto = altura * 0.5
    raio_z, raio_x = altura - reto, alcance / 2
    caminho = [(0.0, 0.0, 0.05), (0.0, 0.0, reto * 0.5), (0.0, 0.0, reto * 0.85)]
    caminho += [(raio_x - raio_x * cos(a), 0.0, reto + raio_z * sin(a))
                for a in (pi * 0.86 * k / 14 for k in range(15))]
    x, _, z = caminho[-1]
    m.haste(caminho, (0.0, 1.0, 0.0), 0.02, 0.02, METAL, 1)
    # Cúpula de metal pendurada na ponta.
    parede = 0.002
    colar = r * 0.14
    topo = r * 0.95
    fora = [(colar + (r - colar) * sin(a), topo * 0.97 * cos(a))
            for a in (pi / 2 * (1 - i / 9) for i in range(10))]
    dentro = afastar(fora, parede)
    perfil = [(colar * 0.4, dentro[-1][1]), *dentro[::-1], (r - parede / 2, -parede * 0.4), *fora,
              (colar * 0.8, topo), (colar * 0.3, topo)]
    zb = z - 0.03 - topo
    m.disco(perfil, x, 0.0, zb, METAL, lados=40)
    m.disco([(0.005, topo - 0.002), (0.012, topo - 0.002), (0.012, topo + 0.034),
             (0.009, topo + 0.04), (0.004, topo + 0.04)], x, 0.0, zb, METAL, lados=16)
    q = min(0.032, r * 0.28)
    zl = topo * 0.42
    m.disco([(q * 0.3, topo * 0.97), (q * 0.55, topo * 0.95), (q * 0.55, zl + q * 0.8)][::-1],
            x, 0.0, zb, METAL, lados=16)
    m.disco([(q * cos(a), zl + q * sin(a)) for a in (-1.4, -1.0, -0.6, -0.2, 0.2, 0.6, 1.0)],
            x, 0.0, zb, LAMPADA, lados=20)
    return x, zb + zl - q * 1.4


def criar_geometria(tipo, altura, diametro, cupula_alt, cupula, alcance):
    m = Montagem()
    if tipo == 'ARCO':
        criar_arco(m, altura, diametro, alcance)
        return m.terminar()
    z0, z1 = medidas_da_cupula(altura, cupula_alt)
    r = diametro / 2
    corpo = z0 + (z1 - z0) * 0.12
    if tipo == 'TRIPE':
        topo = corpo - 0.05
        abre = max(r * 1.15, altura * 0.17)
        for i in range(3):
            a = pi / 2 + 2 * pi * i / 3
            pe_palito(m, 0.026 * cos(a), 0.026 * sin(a), 0.0, topo, 0.0165, abre * cos(a),
                      abre * sin(a))
        m.disco([(0.015, topo - 0.045), (0.043, topo - 0.045), (0.046, topo - 0.04),
                 (0.046, topo + 0.002), (0.041, topo + 0.008), (0.015, topo + 0.008)], 0.0, 0.0,
                0.0, METAL, lados=24)
        inicio = topo
    else:
        b = min(0.15, r * 0.85)
        m.disco([(b * 0.4, 0.0), (b * 0.98, 0.0), (b, 0.003), (b, 0.016), (b * 0.96, 0.02),
                 (0.02, 0.024), (0.012, 0.03)], 0.0, 0.0, 0.0, METAL, lados=40)
        inicio = 0.018
    h = 0.009
    m.disco([(h * 0.4, inicio), (h, inicio), (h, inicio + 0.012), (h, corpo - 0.012), (h, corpo),
             (h * 0.4, corpo)], 0.0, 0.0, 0.0, METAL, lados=16)
    criar_cupula(m, corpo, z0, z1, r, cupula)
    return m.terminar()


class MESH_OT_objetos_luminaria_chao(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma luminária de chão na posição do cursor 3D"""
    bl_idname = "mesh.objetos_luminaria_chao"
    bl_label = "Luminária de chão"

    icone = 'LIGHT_SPOT'
    veios = 'XYZXXXX'

    tipo: EnumProperty(name="Tipo", items=(
        ('TRIPE', "Tripé", "Três pés de madeira"), ('RETA', "Haste reta", "De metal"),
        ('ARCO', "Arco", "Haste curva que avança para o lado")))
    altura: medida("Altura", 1.55, 1, 2.2)
    diametro: medida("Diâmetro da cúpula", 0.4, 0.15, 0.6)
    cupula_alt: medida("Altura da cúpula", 0.27, 0.1, 0.45)
    cupula: EnumProperty(name="Cúpula", items=CUPULAS, default='CILINDRICA')
    alcance: medida("Alcance do arco", 1.1, 0.6, 1.8)
    potencia: FloatProperty(
        name="Potência", description="Força da luz (0 deixa apagada)", default=20,
        min=0, soft_max=100, unit='POWER')
    cor_luz: prop_cor((1.0, 0.72, 0.42, 1.0), "Cor da luz")
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_metal: prop_cor((0.03, 0.03, 0.032, 1.0), "Cor do metal")
    cor_cupula: prop_cor((0.8, 0.74, 0.64, 1.0), "Cor da cúpula")
    cor_base: prop_cor((0.75, 0.74, 0.72, 1.0), "Cor da base")

    @property
    def grupos(self):
        medidas = (("diametro", "alcance") if self.tipo == 'ARCO'
                   else ("cupula", "diametro", "cupula_alt"))
        return (("Luminária", ("tipo", "altura", *medidas)), ("Luz", ("potencia", "cor_luz")))

    @property
    def acabamento(self):
        madeira = super().acabamento if self.tipo == 'TRIPE' else ("suavizacao",)
        return (*madeira, "cor_metal", "cor_base" if self.tipo == 'ARCO' else "cor_cupula")

    def gerar(self):
        return criar_geometria(self.tipo, self.altura, self.diametro, self.cupula_alt, self.cupula,
                               self.alcance)

    def materiais(self):
        return [
            *(self.materiais_de_madeira() if self.tipo == 'TRIPE'
              else [criar_material("Madeira", self.cor)] * 3),
            criar_material("Base de pedra", self.cor_base, rugosidade=0.2),
            criar_material("Metal", self.cor_metal, metalico=0.7, rugosidade=0.32),
            criar_tecido_fino("Cúpula", self.cor_cupula, 0.55),
            criar_material("Lâmpada", self.cor_luz, rugosidade=0.3,
                           emissao=8.0 if self.potencia else 0.0),
        ]

    def completar(self, context, objeto):
        if not self.potencia:
            return
        if self.tipo == 'ARCO':
            x, z = criar_arco(Montagem(), self.altura, self.diametro, self.alcance)
            local = (x, 0, z)
        else:
            z0, z1 = medidas_da_cupula(self.altura, self.cupula_alt)
            local = (0, 0, z0 + (z1 - z0) * 0.72)
        criar_lampada(objeto, "Luz da luminária", self.potencia, self.cor_luz, local)
