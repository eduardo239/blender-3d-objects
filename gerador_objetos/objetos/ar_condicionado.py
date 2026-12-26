# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..pecas import corda, regua, rosca_de_frente

CORPO, PRETO, METAL, LUZ = range(4)

# Contorno visto de lado, com profundidade e altura 1. Vai do canto de trás, embaixo.
PERFIL = ((0.0, 0.0), (0.0, 0.04), (0.0, 0.5), (0.0, 0.96), (-0.03, 1.0), (-0.45, 1.0),
          (-0.8, 0.985),
          (-0.94, 0.93), (-0.99, 0.82), (-1.0, 0.6), (-0.995, 0.42), (-0.95, 0.27), (-0.82, 0.12),
          (-0.66, 0.03), (-0.5, 0.0), (-0.25, 0.0))


def criar_split(largura, altura, profundidade, centro, abertura, ligado):
    m = Montagem()
    w, h, d = largura / 2, altura, profundidade
    z0 = centro - h / 2

    def lugar(p, q):
        return p * d, z0 + q * h

    aneis = []
    for x, k in ((-1.0, 0.5), (-1.0, 0.955), (-0.996, 0.985), (-0.985, 1.0), (-0.5, 1.0),
                 (0.0, 1.0), (0.5, 1.0), (0.985, 1.0), (0.996, 0.985), (1.0, 0.955), (1.0, 0.5)):
        anel = []
        for p, q in PERFIL:
            y, z = lugar(p * k if p else 0.0, 0.5 + (q - 0.5) * k)
            # As costas ficam sempre encostadas na parede.
            anel.append((x * w, y, z))
        aneis.append(anel)
    m.aneis(aneis, CORPO)
    # Friso entre a tampa da frente e a saída de ar.
    a, b = lugar(-1.0, 0.36), lugar(-0.99, 0.345)
    regua(m, (a[0] - 0.0004, a[1]), (b[0] - 0.0004, b[1]), 0.003, -w * 0.985, w * 0.985, PRETO,
          0.0004)
    # Saída de ar escura e a aleta, que abre para baixo.
    p, q = lugar(-0.955, 0.265), lugar(-0.67, 0.035)
    regua(m, q, p, 0.007, -w * 0.88, w * 0.88, PRETO, 0.001)
    s, c = sin(abertura), cos(abertura)
    dy, dz = p[0] - q[0], p[1] - q[1]
    ponta = (q[0] + dy * c - dz * s * 1.0, q[1] + dz * c + dy * s)
    fora = 0.0065
    regua(m, (q[0] - fora * 0.6, q[1] - fora), (ponta[0] - fora * 0.6, ponta[1] - fora), 0.005,
          -w * 0.87, w * 0.87, CORPO, 0.0015)
    for i in range(9):
        x = w * 0.8 * (i / 4 - 1)
        meio = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if abertura > 0.35:
            m.caixa((x - 0.001, meio[0] - 0.012, meio[1] - 0.012), (x + 0.001, meio[0] + 0.012,
                                                                  meio[1] + 0.012), CORPO, 0.0004)
    # Visor discreto na frente.
    y, z = lugar(-0.998, 0.56)
    if ligado:
        for i in range(2):
            x = w * 0.78 + 0.017 * i
            m.caixa((x, y - 0.0014, z - 0.01), (x + 0.011, y + 0.004, z + 0.01), LUZ, 0.0005)
    return m.terminar()


def criar_condensadora(largura, altura, profundidade):
    """Unidade de fora, com a grade redonda do ventilador."""
    m = Montagem()
    w, h, d = largura / 2, altura, profundidade
    pe = 0.03
    for s in (-1, 1):
        x = s * w * 0.66
        m.caixa((x - 0.025, -d - 0.015, 0.0), (x + 0.025, 0.0, pe), PRETO, 0.004)
    m.caixa((-w, -d, pe - 0.002), (w, -0.001, h), CORPO, 0.012)
    m.caixa((-w - 0.004, -d - 0.004, h - 0.012), (w + 0.004, 0.0, h + 0.006), CORPO, 0.004)
    r = min(h * 0.41, w * 0.62)
    x, z = -w + r + w * 0.1, pe + (h - pe) / 2
    y = -d
    m.disco([(r * 0.4, -0.002), (r * 0.98, -0.002), (r * 0.98, 0.002), (r * 0.4, 0.002)], x, y, z,
            PRETO, True, 48)
    # Pás do ventilador, atrás da grade.
    for i in range(3):
        g = 2 * pi * i / 3 + 0.4
        aneis = []
        for t, b in ((0.12, 0.1), (0.2, 0.16), (0.5, 0.34), (0.75, 0.42), (0.88, 0.36),
                     (0.92, 0.2)):
            anel = []
            for u, e in ((-1, 0), (-0.3, 1), (0.3, 1), (1, 0), (0.3, -1), (-0.3, -1)):
                a = g + u * b
                anel.append((x + r * t * cos(a), y - 0.005 - 0.0022 * u + 0.0008 * e,
                             z + r * t * sin(a)))
            aneis.append(anel)
        m.aneis(aneis, METAL)
    m.disco([(r * 0.06, 0.0), (r * 0.17, 0.0), (r * 0.17, 0.006), (r * 0.13, 0.013),
             (r * 0.05, 0.015)], x, y, z, METAL, True, 28)
    for i in range(7):
        rosca_de_frente(m, r * (0.22 + 0.13 * i), 0.0016 if i < 6 else 0.006, x, y - 0.017, z,
                        CORPO, 48)
    for i in range(12):
        g = 2 * pi * i / 12
        c, s = cos(g), sin(g)
        corda(m, [(x + r * 0.15 * c, y - 0.017, z + r * 0.15 * s),
                  (x + r * 0.6 * c, y - 0.018, z + r
                                                                   * 0.6 * s),
                  (x + r * 0.97 * c, y - 0.017, z + r * 0.97 * s), (x + r * 1.0 * c, y + 0.002,
                                                                    z + r * 1.0 * s)], 0.0018,
                                                                    CORPO, 6)
    # Registros e canos do lado direito.
    m.caixa((w - 0.001, -d * 0.75, pe + h * 0.12), (w + 0.012, -d * 0.35, pe + h * 0.42), PRETO,
            0.004)
    for i in range(2):
        zc = pe + h * (0.2 + 0.13 * i)
        corda(m, [(w + 0.005, -d * 0.55, zc), (w + 0.03, -d * 0.55, zc), (w + 0.045, -d * 0.52, zc),
                  (w + 0.05, -d * 0.4, zc + 0.01), (w + 0.05, -0.02, zc + 0.02)],
              0.007 + 0.003 * i, METAL if i else PRETO, 10)
    return m.terminar()


class MESH_OT_objetos_ar_condicionado(ObjetoBase, bpy.types.Operator):
    """Adiciona um ar-condicionado, com o cursor 3D marcando o chão junto à parede"""
    bl_idname = "mesh.objetos_ar_condicionado"
    bl_label = "Ar-condicionado"

    icone = 'FREEZE'

    tipo: EnumProperty(name="Unidade", items=(
        ('SPLIT', "Interna (split)", "Aparelho de parede"),
        ('EXTERNA', "Externa", "Condensadora, apoiada no cursor")))
    largura: medida("Largura", 0.85, 0.6, 1.3)
    altura: medida("Altura", 0.29, 0.22, 0.4)
    profundidade: medida("Profundidade", 0.21, 0.15, 0.32)
    centro: medida("Altura até o chão", 2.2, 0.5, 4)
    abertura: FloatProperty(name="Abertura da aleta", default=0.6, min=0.0, max=1.3,
                            subtype='ANGLE')
    ligado: BoolProperty(name="Visor aceso", default=True)
    cor: prop_cor((0.8, 0.8, 0.79, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        partes = ("centro", "abertura", "ligado") if self.tipo == 'SPLIT' else ()
        return (("Ar-condicionado", ("tipo", "largura", "altura", "profundidade", *partes)),)

    def gerar(self):
        if self.tipo == 'EXTERNA':
            # A condensadora é mais alta e mais funda que o split.
            return criar_condensadora(self.largura * 0.92, self.altura * 1.9,
                                      self.profundidade * 1.3)
        return criar_split(self.largura, self.altura, self.profundidade, self.centro, self.abertura,
                           self.ligado)

    def materiais(self):
        return [criar_material("Plástico", self.cor, rugosidade=0.35),
                criar_material("Preto", (0.015, 0.015, 0.017, 1.0), rugosidade=0.6),
                criar_material("Metal", (0.25, 0.26, 0.27, 1.0), metalico=0.5, rugosidade=0.4),
                criar_material("Visor", (0.6, 0.9, 1.0, 1.0), emissao=3.0)]
