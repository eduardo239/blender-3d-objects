# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, radians, sin

import bpy
from bpy.props import EnumProperty, FloatProperty

from ..base import ObjetoBase, criar_material, medida, prender, prop_cor
from ..eletro import Montagem
from ..geometria import inclinar
from ..luminarias import criar_lampada
from ..rotacao import afastar

CORPO, METAL, LAMPADA = range(3)
LADO = (1.0, 0.0, 0.0)


def articular(altura, inclina, avanca):
    """Pontos da luminária no plano YZ: base, cotovelo e ponta do braço de cima."""
    l1 = altura * 0.72
    l2 = altura * 0.72
    a = (0.0, 0.05)
    b = (a[0] + l1 * sin(inclina), a[1] + l1 * cos(inclina))
    c = (b[0] - l2 * cos(avanca), b[1] + l2 * sin(avanca))
    return a, b, c


def eixo(m, y, z, raio, meia):
    """Parafuso atravessado em uma articulação."""
    m.haste([(-meia, y, z), (0.0, y, z), (meia, y, z)], (0.0, 0.0, 1.0), raio * 2, raio * 2, METAL,
            1)


def criar_articulada(m, altura, cupula, inclina, avanca, aponta):
    a, b, c = articular(altura, inclina, avanca)
    r = max(0.07, altura * 0.17)
    m.disco([(r * 0.4, 0.0), (r * 0.97, 0.0), (r, 0.003), (r, 0.013), (r * 0.94, 0.019),
             (r * 0.3, 0.022)], 0.0, 0.0, 0.0, CORPO, lados=40)
    m.disco([(0.005, 0.02), (0.013, 0.02), (0.013, 0.038), (0.005, 0.038)], 0.0, 0.0, 0.0, METAL,
            lados=20)
    m.caixa((-0.008, -0.009, 0.034), (0.008, 0.009, 0.062), CORPO, 0.003)

    # Cada braço são duas varetas paralelas com uma mola no meio.
    f = 0.0055
    for (p, q), abre in (((a, b), 0.0135), ((b, c), 0.0135)):
        for s in (-1, 1):
            m.haste([(s * abre, p[0], p[1]), (s * abre, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2),
                     (s * abre, q[0], q[1])], LADO, f, f * 1.6, CORPO, 1)
        linha = [(0.0, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                 for t in (0.0, 0.05, *(0.1 + 0.32 * k / 24 for k in range(25)))]
        mola(m, linha[2:])
        m.haste(linha[:3], LADO, 0.003, 0.003, METAL, 1)
    m.caixa((-0.0085, b[0] - 0.013, b[1] - 0.013), (0.0085, b[0] + 0.013, b[1] + 0.013), CORPO,
            0.004)
    for p in (a, b, c):
        eixo(m, p[0], p[1], 0.006, 0.021)

    # Cúpula de metal, construída em pé na ponta e depois virada.
    cab = Montagem()
    y, z = c
    r, h = cupula / 2, cupula * 0.72
    topo = -0.012
    fora = [(r, topo - h), (r * 0.985, topo - h * 0.93), (r * 0.82, topo - h * 0.62),
            (r * 0.58, topo - h * 0.38), (r * 0.36, topo - h * 0.24), (r * 0.31, topo - h * 0.18),
            (r * 0.3, topo - h * 0.02)]
    dentro = afastar(fora, 0.0016)
    perfil = [(r * 0.1, topo - h * 0.06), *[p for p in dentro[::-1] if p[1] < topo - h * 0.1],
              (r - 0.0008, topo - h - 0.0008), *fora, (r * 0.26, topo), (r * 0.1, topo)]
    cab.disco(perfil, 0.0, y, z, CORPO, lados=40)
    cab.caixa((-0.0085, y - 0.008, z - 0.016), (0.0085, y + 0.008, z + 0.01), CORPO, 0.003)
    q = min(0.026, r * 0.34)
    zl = topo - h * 0.6
    cab.disco([(q * 0.4, zl + q * 0.7), (q * 0.55, zl + q * 0.7), (q * 0.55, topo - h * 0.05),
               (q * 0.4, topo - h * 0.05)], 0.0, y, z, METAL, lados=16)
    cab.disco([(q * cos(g), zl + q * sin(g)) for g in (-1.4, -1.0, -0.6, -0.2, 0.2, 0.6, 1.0)], 0.0,
              y, z, LAMPADA, lados=20)
    m.partes += [(inclinar(v, aponta, y, z), faces, mat) for v, faces, mat in cab.partes]
    return inclinar([(0.0, y, z + zl - q * 1.35)], aponta, y, z)[0]


def mola(m, pontos):
    """Mola: um cilindro com gomos ao longo de uma linha."""
    grossuras = [0.0095 if k % 2 else 0.0062 for k in range(len(pontos))]
    m.haste(pontos, LADO, grossuras, grossuras, METAL, 1)


def criar_led(m, altura, comprimento, inclina):
    """Luminária fina, com uma barra de LED deitada."""
    m.almofada((-0.085, -0.06, 0.0), (0.085, 0.06, 0.018), 0.008, CORPO)
    m.disco([(0.004, 0.017), (0.011, 0.017), (0.011, 0.0195), (0.004, 0.0195)], 0.05, -0.03, 0.0,
            METAL, lados=20)
    y0, z0 = 0.04, 0.012
    y1, z1 = y0 + altura * sin(inclina), altura
    m.haste([(0.0, y0, z0), (0.0, (y0 + y1) / 2, (z0 + z1) / 2), (0.0, y1, z1)], LADO, 0.026, 0.01,
            CORPO, 3)
    m.haste([(-0.018, y1, z1), (0.0, y1, z1), (0.018, y1, z1)], (0.0, 0.0, 1.0), 0.018, 0.018,
            METAL, 1)
    m.caixa((-0.02, y1 - comprimento, z1 - 0.004), (0.02, y1 + 0.012, z1 + 0.007), CORPO, 0.003)
    m.caixa((-0.0145, y1 - comprimento + 0.01, z1 - 0.0052), (0.0145, y1 - 0.05, z1 - 0.003),
            LAMPADA, 0.0006)
    return 0.0, y1 - comprimento / 2 - 0.02, z1 - 0.012


class MESH_OT_objetos_luminaria_mesa(ObjetoBase, bpy.types.Operator):
    """Adiciona uma luminária de mesa na posição do cursor 3D"""
    bl_idname = "mesh.objetos_luminaria_mesa"
    bl_label = "Luminária de mesa"

    icone = 'LIGHT_SPOT'

    tipo: EnumProperty(name="Tipo", items=(
        ('ARTICULADA', "Articulada", "Dois braços com mola e cúpula de metal"),
        ('LED', "Barra de LED", "Fina e moderna")))
    altura: medida("Altura", 0.45, 0.25, 0.7)
    cupula: medida("Tamanho da cúpula", 0.16, 0.09, 0.24)
    comprimento: medida("Comprimento da barra", 0.36, 0.2, 0.55)
    inclina: FloatProperty(name="Braço de baixo", description="Quanto ele deita para trás",
                           default=radians(22), min=0.0, max=radians(50), subtype='ANGLE')
    avanca: FloatProperty(name="Braço de cima", description="Quanto ele sobe",
                          default=radians(22), min=radians(-15), max=radians(60), subtype='ANGLE')
    aponta: FloatProperty(name="Cúpula", description="Para onde a luz aponta",
                          default=radians(-18), min=radians(-70), max=radians(40), subtype='ANGLE')
    potencia: FloatProperty(
        name="Potência", description="Força da luz (0 deixa apagada)", default=6,
        min=0, soft_max=40, unit='POWER')
    cor_luz: prop_cor((1.0, 0.8, 0.56, 1.0), "Cor da luz")
    cor: prop_cor((0.03, 0.03, 0.033, 1.0))

    @property
    def grupos(self):
        partes = (("altura", "cupula", "inclina", "avanca", "aponta") if self.tipo == 'ARTICULADA'
                  else ("altura", "comprimento", "inclina"))
        return (("Luminária", ("tipo", *partes)), ("Luz", ("potencia", "cor_luz")))

    def montar(self):
        m = Montagem()
        if self.tipo == 'LED':
            luz = criar_led(m, self.altura, self.comprimento, self.inclina * 0.4)
        else:
            luz = criar_articulada(m, self.altura, self.cupula, self.inclina, self.avanca,
                                   self.aponta)
        return m, luz

    def gerar(self):
        return self.montar()[0].terminar()

    def materiais(self):
        return [
            criar_material("Pintura", self.cor, metalico=0.2, rugosidade=0.38),
            criar_material("Metal", (0.62, 0.62, 0.62, 1.0), metalico=1.0, rugosidade=0.25),
            criar_material("Lâmpada", self.cor_luz, rugosidade=0.3,
                           emissao=8.0 if self.potencia else 0.0),
        ]

    def completar(self, context, objeto):
        if not self.potencia:
            return
        local = self.montar()[1]
        if self.tipo == 'ARTICULADA':
            criar_lampada(objeto, "Luz da luminária", self.potencia, self.cor_luz, local)
            return
        dados = bpy.data.lights.new("Luz da luminária", 'AREA')
        dados.energy = self.potencia
        dados.color = self.cor_luz[:3]
        dados.shape = 'RECTANGLE'
        dados.size, dados.size_y = 0.03, self.comprimento * 0.8
        prender(objeto, bpy.data.objects.new("Luz da luminária", dados), local)
