# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import inclinar
from ..pecas import chapa_em_pe, corda, moldura, quinas

MADEIRA, ESPELHO, METAL = range(3)


def contorno(formato, w, h, recuo):
    """Pontos (x, z) da moldura no sentido anti-horário, com a base em z = 0."""
    a, z0, z1 = w / 2 - recuo, recuo, h - recuo
    if formato == 'RETANGULAR':
        return quinas([(-a, z0), (a, z0), (a, z1), (-a, z1)], 0.012)
    if formato == 'OVAL':
        c = h / 2
        voltas = (2 * pi * k / 56 for k in range(56))
        return [(a * cos(g), c + (c - recuo) * sin(g)) for g in voltas]
    # Arco: reto embaixo e meia-volta em cima.
    centro = h - w / 2
    baixo = quinas([(-a, z0), (a, z0), (a, centro), (-a, centro)], 0.012)[1:5]
    lado = [(a, z0 + (centro - z0) * t) for t in (0.5, 0.85)]
    arco = [(a * cos(g), centro + a * sin(g)) for g in (pi * k / 24 for k in range(25))]
    outro = [(-x, z) for x, z in reversed(lado)]
    return [*baixo[:3], *lado, *arco, *outro, (-a, z0 + 0.012)]


def criar_geometria(formato, apoio, largura, altura, borda, inclina, chao):
    m = Montagem()
    w, h = largura, max(altura, largura * 1.05)
    e = 0.028
    borda = min(borda, w * 0.2)
    moldura(m, contorno(formato, w, h, 0.0), contorno(formato, w, h, borda), -e, 0.0, MADEIRA)
    chapa_em_pe(m, contorno(formato, w, h, borda * 0.6), -e * 0.55, -e * 0.4, ESPELHO)
    chapa_em_pe(m, contorno(formato, w, h, borda * 0.55), -e * 0.38, -e * 0.08, METAL)
    if apoio == 'PAREDE':
        m.partes = [([(x, y, z + chao) for x, y, z in v], f, mat) for v, f, mat in m.partes]
        return m.terminar()
    recuo = h * sin(inclina) + 0.001
    if apoio == 'PE':
        # Pé de trás, preso no meio das costas, que abre até o chão.
        abre = h * 0.62 * sin(inclina) + h * 0.2
        recuo = max(recuo, abre + 0.015)
    m.partes = [([(x, y - recuo, z + e * sin(inclina)) for x, y,
                  z in inclinar(v, inclina, 0.0, 0.0)], f,
                 mat) for v, f, mat in m.partes]
    if apoio == 'PE':
        zt = h * 0.62
        yt = -recuo + zt * sin(inclina) - 0.004
        zt = zt * cos(inclina) + e * sin(inclina)
        for s in (-1, 1):
            corda(m, [(s * w * 0.12, yt, zt), (s * w * 0.2, (yt - 0.012) / 2, zt / 2),
                      (s * w * 0.28, -0.012, 0.009)], 0.009, METAL, 10)
        t = 0.45
        x, y, z = w * (0.12 + 0.16 * t), yt + (-0.012 - yt) * t, zt + (0.009 - zt) * t
        corda(m, [(-x, y, z), (0.0, y, z), (x, y, z)], 0.006, METAL, 10)
    return m.terminar()


class MESH_OT_objetos_espelho(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um espelho de corpo inteiro na posição do cursor 3D"""
    bl_idname = "mesh.objetos_espelho"
    bl_label = "Espelho de corpo inteiro"

    icone = 'MOD_MIRROR'
    veios = 'ZZZ'

    formato: EnumProperty(name="Formato", items=(
        ('ARCO', "Arco", "Redondo em cima"), ('RETANGULAR', "Retangular", ""),
        ('OVAL', "Oval", "")))
    apoio: EnumProperty(name="Apoio", items=(
        ('ENCOSTADO', "Encostado na parede", "No chão, um pouco inclinado"),
        ('PE', "Com pé", "Fica em pé sozinho"), ('PAREDE', "Preso na parede", "")))
    largura: medida("Largura", 0.65, 0.35, 1.2)
    altura: medida("Altura", 1.75, 1.0, 2.2)
    borda: medida("Largura da moldura", 0.035, 0.012, 0.1)
    inclina: FloatProperty(name="Inclinação", default=0.09, min=0.02, max=0.3, subtype='ANGLE')
    chao: medida("Distância do chão", 0.2, 0.0, 1.0)
    moldura: EnumProperty(name="Moldura", items=(
        ('MADEIRA', "Madeira", ""), ('METAL', "Pintada", "Com a cor escolhida")))
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_moldura: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor da moldura")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        apoio = "chao" if self.apoio == 'PAREDE' else "inclina"
        return (("Espelho", ("formato", "largura", "altura", "borda")), ("Apoio", ("apoio", apoio)))

    @property
    def acabamento(self):
        if self.moldura == 'MADEIRA':
            return ("moldura", *super().acabamento)
        return ("moldura", "cor_moldura", "suavizacao")

    def gerar(self):
        return criar_geometria(self.formato, self.apoio, self.largura, self.altura, self.borda,
                               self.inclina, self.chao)

    def materiais(self):
        borda = (self.materiais_de_madeira()[2] if self.moldura == 'MADEIRA'
                 else criar_material("Moldura", self.cor_moldura, metalico=0.4, rugosidade=0.35))
        return [borda,
                criar_material("Espelho", (0.92, 0.93, 0.93, 1.0), metalico=1.0, rugosidade=0.0),
                criar_material("Costas", (0.05, 0.05, 0.055, 1.0), rugosidade=0.6)]
