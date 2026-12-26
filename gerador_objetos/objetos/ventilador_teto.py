# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_madeira, criar_material, medida, prender, prop_cor
from ..eletro import Montagem
from ..geometria import curva, virar

CORPO, PA, VIDRO = range(3)


def criar_geometria(teto, haste, diametro, pas, giro, lustre):
    m = Montagem()
    r = diametro / 2
    k = min(1.0, diametro / 1.0)
    # Canopla, haste e motor.
    c = teto
    m.disco([(0.012, c - 0.06 * k), (0.03 * k, c - 0.06 * k), (0.05 * k, c - 0.045 * k),
             (0.066 * k, c - 0.015 * k), (0.068 * k, c), (0.02 * k, c)], 0.0, 0.0, 0.0, CORPO,
             lados=36)
    z = c - 0.05 * k - haste
    m.disco([(0.004, z - 0.02), (0.0125, z - 0.02), (0.0125, z + haste * 0.5),
             (0.0125, c - 0.04 * k), (0.004, c - 0.04 * k)], 0.0, 0.0, 0.0, CORPO, lados=20)
    rm = 0.12 * k
    alto = 0.11 * k
    base = z - alto
    m.disco([(rm * 0.4, base), (rm * 0.8, base), (rm * 0.93, base + alto * 0.08),
             (rm, base + alto * 0.25), (rm, base + alto * 0.55), (rm * 0.9, base + alto * 0.76),
             (rm * 0.55, base + alto * 0.92), (rm * 0.25, base + alto * 1.02),
             (rm * 0.15, z + 0.012)],
            0.0, 0.0, 0.0, CORPO, lados=48)

    # Cada pá é uma tábua fina e inclinada, presa por um braço de metal.
    zp = base + alto * 0.4
    inclina = 0.21
    ini, larga = rm * 1.45, 0.075 * min(1.0, r / 0.6)
    largo = ((0, 0.55), (0.06, 0.72), (0.4, 0.92), (0.85, 1.0), (0.96, 0.82), (1, 0.45))
    for i in range(pas):
        pa = Montagem()
        aneis = []
        for t in (0.0, 0.015, 0.06, 0.2, 0.4, 0.6, 0.8, 0.9, 0.96, 0.988, 1.0):
            x = ini + (r - ini) * t
            b = larga * curva(largo, t)
            anel = []
            for y, h in ((1, -0.5), (1, 0.5), (0.9, 1), (0.3, 1), (-0.3, 1), (-0.9, 1), (-1, 0.5),
                         (-1, -0.5), (-0.9, -1), (-0.3, -1), (0.3, -1), (0.9, -1)):
                h *= 0.0035
                anel.append((x, y * b * cos(inclina) - h * sin(inclina),
                             zp + y * b * sin(inclina) + h * cos(inclina)))
            aneis.append(anel)
        pa.aneis(aneis, PA)
        aneis = []
        for t, b in ((0.0, 0.02), (0.12, 0.02), (0.45, 0.013), (0.7, 0.024), (0.95, 0.03),
                     (1.0, 0.018)):
            x = rm * 0.85 + (ini + (r - ini) * 0.13 - rm * 0.85) * t
            g = inclina * min(1.0, t * 1.6)
            sobe = -0.0062 * min(1.0, t * 1.6)
            aneis.append([(x, k * b * y * cos(g) - (h + sobe) * sin(g),
                           zp + k * b * y * sin(g) + (h + sobe) * cos(g))
                          for y, h in ((1, -0.0015), (1, 0.0015), (0.8, 0.003), (-0.8, 0.003),
                                       (-1, 0.0015), (-1, -0.0015), (-0.8, -0.003), (0.8, -0.003))])
        pa.aneis(aneis, CORPO)
        m.partes += [(virar(v, giro + 2 * pi * i / pas), f, mat) for v, f, mat in pa.partes]

    if lustre:
        q = rm * 0.95
        m.disco([(q * 0.4, base - 0.022 * k), (q * 0.98, base - 0.022 * k),
                 (q * 1.02, base - 0.012 * k),
                 (q * 0.98, base + 0.004 * k), (q * 0.4, base + 0.004 * k)], 0.0, 0.0, 0.0, CORPO,
                lados=48)
        b = base - 0.018 * k
        m.disco([(q * 0.15, b - q * 0.62), (q * 0.45, b - q * 0.58), (q * 0.72, b - q * 0.44),
                 (q * 0.89, b - q * 0.24), (q * 0.94, b - q * 0.06), (q * 0.93, b), (q * 0.4, b)],
                 0.0,
                0.0, 0.0, VIDRO, lados=40)
    return m.terminar(), base - 0.02 - rm * 0.75


class MESH_OT_objetos_ventilador_teto(ObjetoBase, bpy.types.Operator):
    """Adiciona um ventilador de teto, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_ventilador_teto"
    bl_label = "Ventilador de teto"

    icone = 'FORCE_WIND'

    teto: medida("Altura do teto", 2.6, 1.8, 5, "Distância do chão até o teto")
    haste: medida("Comprimento da haste", 0.16, 0.04, 1.0)
    diametro: medida("Diâmetro", 1.15, 0.7, 1.8)
    pas: IntProperty(name="Pás", default=4, min=2, max=6)
    giro: FloatProperty(name="Posição das pás", default=0.35, min=0.0, max=2 * pi, subtype='ANGLE')
    lustre: BoolProperty(name="Luminária", default=True)
    potencia: FloatProperty(
        name="Potência", description="Força da luz (0 deixa apagada)", default=40,
        min=0, soft_max=200, unit='POWER')
    cor_luz: prop_cor((1.0, 0.86, 0.68, 1.0), "Cor da luz")
    pas_de: EnumProperty(name="Pás de", items=(('MADEIRA', "Madeira", ""),
                                               ('COR', "Cor do corpo", "")))
    cor_madeira: prop_cor((0.3, 0.15, 0.07, 1.0), "Cor da madeira")
    cor: prop_cor((0.7, 0.69, 0.66, 1.0), "Cor do corpo")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        luz = ("potencia", "cor_luz") if self.lustre else ()
        return (("Ventilador", ("teto", "haste", "diametro", "pas", "giro")),
                ("Luz", ("lustre", *luz)))

    @property
    def acabamento(self):
        madeira = ("cor_madeira",) if self.pas_de == 'MADEIRA' else ()
        return ("pas_de", *madeira, "cor", "suavizacao")

    def montar(self):
        return criar_geometria(self.teto, self.haste, self.diametro, self.pas, self.giro,
                               self.lustre)

    def gerar(self):
        return self.montar()[0]

    def materiais(self):
        corpo = criar_material("Corpo", self.cor, metalico=0.2, rugosidade=0.35)
        return [corpo,
                criar_madeira("Pás", self.cor_madeira) if self.pas_de == 'MADEIRA' else corpo,
                criar_material("Vidro leitoso", self.cor_luz, rugosidade=0.4,
                               emissao=3.0 if self.potencia else 0.0)]

    def completar(self, context, objeto):
        if not (self.lustre and self.potencia):
            return
        dados = bpy.data.lights.new("Luz do ventilador", 'AREA')
        dados.energy = self.potencia
        dados.color = self.cor_luz[:3]
        dados.shape = 'DISK'
        dados.size = 0.2
        prender(objeto, bpy.data.objects.new("Luz do ventilador", dados), (0, 0, self.montar()[1]))
