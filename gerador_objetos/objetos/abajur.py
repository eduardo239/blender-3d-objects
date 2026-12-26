# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, FloatProperty

from ..base import ObjetoDeMadeira, criar_material, criar_tecido_fino, medida, prender, prop_cor
from ..eletro import Montagem
from ..geometria import curva
from ..moveis import pe_palito
from ..rotacao import girar_anel

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, BASE, METAL, CUPULA, LAMPADA = range(7)


def medidas_da_cupula(altura, diametro, cupula_alt):
    """Alturas da boca de baixo e do topo da cúpula."""
    alta = min(cupula_alt, altura * 0.6)
    return altura - alta - 0.012, altura - 0.012


def criar_geometria(tipo, altura, diametro, cupula_alt, cupula):
    m = Montagem()
    z0, z1 = medidas_da_cupula(altura, diametro, cupula_alt)
    r = diametro / 2
    haste = 0.006
    corpo = z0 + (z1 - z0) * 0.12  # onde a base termina e começa o bocal

    if tipo == 'CERAMICA':
        # Bojo arredondado de cerâmica sobre um pé de madeira.
        b = min(r * 0.62, corpo * 0.42)
        perfil = ((0.0, 0.5), (0.12, 0.8), (0.34, 1.0), (0.6, 0.72), (0.8, 0.26), (0.92, 0.19),
                  (1.0, 0.21))
        pe = 0.018
        m.disco([(b * 0.3, 0.0), (b * 0.6, 0.0), (b * 0.62, 0.003), (b * 0.62, pe - 0.003),
                 (b * 0.6, pe), (b * 0.3, pe)], 0.0, 0.0, 0.0, MADEIRA_X, lados=32)
        n = 12
        alto = corpo * 0.96 - pe
        m.disco([(b * 0.3, pe - 0.001),
                 *((b * curva(perfil, i / n), pe - 0.001 + alto * i / n) for i in range(n + 1)),
                 (b * 0.08, pe - 0.001 + alto)], 0.0, 0.0, 0.0, BASE, lados=32)
    elif tipo == 'TRIPE':
        topo = corpo * 0.94
        for i in range(3):
            a = pi / 2 + 2 * pi * i / 3
            pe_palito(m, 0.017 * cos(a), 0.017 * sin(a), 0.0, topo, 0.011, r * 0.68 * cos(a),
                      r * 0.68 * sin(a))
        m.disco([(0.012, topo - 0.03), (0.032, topo - 0.03), (0.034, topo - 0.026),
                 (0.034, topo + 0.002), (0.03, topo + 0.006), (0.012, topo + 0.006)], 0.0, 0.0, 0.0,
                METAL, lados=24)
    else:
        b = r * 0.62
        m.disco([(b * 0.4, 0.0), (b * 0.98, 0.0), (b, 0.002), (b, 0.012), (b * 0.97, 0.015),
                 (b * 0.3, 0.018)], 0.0, 0.0, 0.0, METAL, lados=32)
    inicio = 0.012 if tipo == 'METAL' else corpo * 0.9
    c = (corpo - inicio) * 0.15
    m.disco([(haste * 0.4, inicio), (haste, inicio), (haste, inicio + c), (haste, corpo - c),
             (haste, corpo), (haste * 0.4, corpo)], 0.0, 0.0, 0.0, METAL, lados=12)

    # Bocal, lâmpada e a haste que segura a cúpula por cima.
    alto = z1 - corpo
    m.disco([(0.007, corpo - 0.004), (0.016, corpo - 0.004), (0.017, corpo), (0.017, corpo + 0.035),
             (0.007, corpo + 0.035)], 0.0, 0.0, 0.0, METAL, lados=20)
    bulbo = min(0.028, alto * 0.16, r * 0.3)
    zb = corpo + 0.03 + bulbo * 1.3
    m.disco([(bulbo * 0.2, corpo + 0.03), (bulbo * 0.5, corpo + 0.03),
             *((bulbo * cos(a), zb + bulbo * sin(a)) for a in (-0.8, -0.4, 0.0, 0.4, 0.8, 1.2)),
             (bulbo * 0.12, zb + bulbo * 0.995)], 0.0, 0.0, 0.0, LAMPADA, lados=20)

    boca = {'CONICA': 0.68, 'CILINDRICA': 1.0, 'IMPERIO': 0.45}[cupula]
    g = 0.0015

    def raio(z):
        t = (z - z0) / (z1 - z0)
        fecha = t if cupula != 'IMPERIO' else 1 - (1 - t) ** 1.7
        return r * (1 - (1 - boca) * fecha)

    zs = [z0 + (z1 - z0) * t for t in (0.0, 0.02, 0.25, 0.5, 0.75, 0.98, 1.0)]
    contorno = [(raio(z) + g, z) for z in zs] + [(raio(z) - g, z) for z in reversed(zs)]
    m.partes.append((*girar_anel(contorno, 48), CUPULA))
    # Arames: um arco em volta da lâmpada e três raios até a cúpula.
    za = z1 - (z1 - z0) * 0.06
    lado = max(bulbo * 1.5, 0.022)
    m.haste([(0.014, 0.0, corpo + 0.01), (lado, 0.0, corpo + 0.03), (lado, 0.0, zb),
             (lado * 0.6, 0.0, zb + (za - zb) * 0.75), (0.0, 0.0, za),
             (-lado * 0.6, 0.0, zb + (za - zb) * 0.75),
             (-lado, 0.0, zb), (-lado, 0.0, corpo + 0.03), (-0.014, 0.0, corpo + 0.01)],
            (0.0, 1.0, 0.0), 0.003, 0.003, METAL, 3)
    for i in range(3):
        a = pi / 6 + 2 * pi * i / 3
        c, s = cos(a), sin(a)
        fim = raio(za) - g * 0.5
        m.haste([(0.0, 0.0, za), (fim / 2 * c, fim / 2 * s, za), (fim * c, fim * s, za)],
                (0.0, 0.0, 1.0), 0.003, 0.003, METAL, 1)
    m.disco([(0.002, za - 0.003), (0.007, za - 0.003), (0.007, za + 0.004), (0.004, za + 0.009),
             (0.007, za + 0.014), (0.002, za + 0.02)], 0.0, 0.0, 0.0, METAL, lados=16)
    return m.terminar()


class MESH_OT_objetos_abajur(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um abajur na posição do cursor 3D"""
    bl_idname = "mesh.objetos_abajur"
    bl_label = "Abajur"

    icone = 'LIGHT_POINT'
    veios = 'XYZXXXX'

    tipo: EnumProperty(name="Base", items=(
        ('CERAMICA', "Cerâmica", "Bojo redondo com pé de madeira"),
        ('TRIPE', "Tripé", "Três pés de madeira"), ('METAL', "Metal", "Haste fina")))
    altura: medida("Altura", 0.48, 0.25, 0.9)
    diametro: medida("Diâmetro da cúpula", 0.28, 0.12, 0.6)
    cupula_alt: medida("Altura da cúpula", 0.2, 0.08, 0.4)
    cupula: EnumProperty(name="Cúpula", items=(
        ('CONICA', "Cônica", ""), ('CILINDRICA', "Cilíndrica", ""),
        ('IMPERIO', "Império", "Bem fechada em cima, com curva")))
    potencia: FloatProperty(
        name="Potência", description="Força da luz (0 deixa apagada)", default=8,
        min=0, soft_max=60, unit='POWER')
    cor_luz: prop_cor((1.0, 0.72, 0.42, 1.0), "Cor da luz")
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_base: prop_cor((0.16, 0.27, 0.28, 1.0), "Cor da cerâmica")
    cor_metal: prop_cor((0.55, 0.36, 0.15, 1.0), "Cor do metal")
    cor_cupula: prop_cor((0.8, 0.74, 0.64, 1.0), "Cor da cúpula")

    grupos = (
        ("Abajur", ("tipo", "altura")),
        ("Cúpula", ("cupula", "diametro", "cupula_alt")),
        ("Luz", ("potencia", "cor_luz")),
    )

    @property
    def acabamento(self):
        madeira = super().acabamento if self.tipo != 'METAL' else ("suavizacao",)
        return (*madeira, *(("cor_base",) if self.tipo == 'CERAMICA' else ()), "cor_metal",
                "cor_cupula")

    def gerar(self):
        return criar_geometria(self.tipo, self.altura, self.diametro, self.cupula_alt, self.cupula)

    def materiais(self):
        return [
            *(self.materiais_de_madeira() if self.tipo != 'METAL'
              else [criar_material("Madeira", self.cor)] * 3),
            criar_material("Cerâmica", self.cor_base, rugosidade=0.15),
            criar_material("Metal", self.cor_metal, metalico=1.0, rugosidade=0.28),
            criar_tecido_fino("Cúpula", self.cor_cupula, 0.55),
            criar_material("Lâmpada", self.cor_luz, rugosidade=0.3,
                           emissao=8.0 if self.potencia else 0.0),
        ]

    def completar(self, context, objeto):
        """Cria uma luz de verdade em cima da lâmpada, presa ao abajur."""
        if not self.potencia:
            return
        z0, z1 = medidas_da_cupula(self.altura, self.diametro, self.cupula_alt)
        dados = bpy.data.lights.new("Luz do abajur", 'POINT')
        dados.energy = self.potencia
        dados.color = self.cor_luz[:3]
        dados.shadow_soft_size = 0.012
        luz = bpy.data.objects.new("Luz do abajur", dados)
        prender(objeto, luz, (0, 0, z0 + (z1 - z0) * 0.72))
