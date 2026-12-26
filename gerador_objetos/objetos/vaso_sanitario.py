# SPDX-License-Identifier: GPL-3.0-or-later
from math import copysign, cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular, inclinar, ligar_aneis

LOUCA, ASSENTO, METAL, AGUA = range(4)


def anel_oval(meio_x, tras, frente, z, pontos=40):
    """Contorno de vaso sanitário: redondo na frente e mais quadrado atrás."""
    centro = tras + (frente - tras) * 0.45
    anel = []
    for k in range(pontos):
        a = 2 * pi * k / pontos
        c, s = cos(a), sin(a)
        e = 0.62 if s > 0 else 0.92
        x = copysign(abs(c) ** e, c) * meio_x
        y = abs(s) ** e * ((tras - centro) if s > 0 else (frente - centro))
        anel.append((x, centro + y, z))
    return anel


def criar_geometria(tipo, largura, comprimento, altura, caixa_alt, tampa, levantar):
    mx, d, h = largura / 2, comprimento, altura
    suspenso = tipo == 'SUSPENSO'
    fundo_caixa = min(0.19, d * 0.29)
    # Onde a tampa dobra.
    dobra = -0.1 if suspenso else -fundo_caixa - 0.035
    m = Montagem()

    # Bacia: sobe por fora, passa pela borda e desce por dentro.
    if suspenso:
        fora = ((0.4, -0.05, 0.42, 0.22), (0.72, -0.004, 0.6, 0.22), (0.78, 0.0, 0.66, 0.24),
                (0.88, 0.0, 0.81, 0.4), (0.96, 0.0, 0.94, 0.62), (0.995, 0.0, 0.995, 0.84),
                (1.0, 0.0, 1.0, 0.97))
    else:
        fora = ((0.35, -0.1, 0.55, 0.0), (0.61, -0.034, 0.755, 0.0), (0.62, -0.03, 0.76, 0.015),
                (0.6, -0.03, 0.755, 0.2), (0.63, -0.03, 0.78, 0.42), (0.76, -0.025, 0.87, 0.65),
                (0.93, -0.015, 0.97, 0.83), (1.0, -0.01, 1.0, 0.93), (1.0, -0.01, 1.0, 0.98))
    aneis = [anel_oval(mx * x, tras, -d * frente, h * z) for x, tras, frente, z in fora]
    aneis.append(anel_oval(mx - 0.006, -0.014, -d + 0.006, h))
    tras, frente = dobra - 0.045, -d + 0.055
    centro = tras + (frente - tras) * 0.45
    fundura = h * 0.45
    for k, z in ((1.0, 0.0), (0.97, 0.03), (0.95, 0.12), (0.88, 0.4), (0.7, 0.7), (0.48, 0.92),
                 (0.36, 1.0), (0.15, 1.0)):
        aneis.append(anel_oval((mx - 0.055) * k, centro + (tras - centro) * k,
                               centro + (frente - centro) * k, h - fundura * z))
    m.aneis(aneis, LOUCA)
    m.aneis([anel_oval((mx - 0.055) * k, centro + (tras - centro) * k,
                       centro + (frente - centro) * k, h - fundura * z)
             for k, z in ((0.3, 0.8), (0.63, 0.8), (0.67, 0.735), (0.3, 0.735))], AGUA)

    # Assento e tampa giram juntos na mesma dobra.
    eixo = h + 0.021

    def girar(verts, angulo):
        return inclinar(verts, angulo, dobra, eixo)

    def dentro(folga, z):
        return anel_oval(mx - 0.062 - folga, dobra - 0.055 - folga, -d + 0.062 + folga, z)

    def borda(folga, z):
        return anel_oval(mx + 0.002 - folga, dobra + 0.012 - folga, -d - 0.004 + folga, z)

    verts, faces = ligar_aneis([
        borda(0.004, h + 0.002), borda(0.0, h + 0.006), borda(0.0, h + 0.015),
        borda(0.006, h + 0.02), borda(0.02, h + 0.0215), dentro(-0.012, h + 0.0205),
        dentro(0.0, h + 0.014), dentro(0.0, h + 0.006), dentro(-0.004, h + 0.002)], True)
    m.partes.append((girar(verts, tampa if levantar else 0.0), faces, ASSENTO))
    verts, faces = ligar_aneis([
        borda(mx * 0.6, h + 0.0235), borda(0.006, h + 0.0235), borda(0.0, h + 0.026),
        borda(0.0, h + 0.034), borda(0.006, h + 0.0395), borda(0.03, h + 0.0425),
        borda(mx * 0.6, h + 0.0445)])
    m.partes.append((girar(verts, tampa), faces, ASSENTO))
    for s in (-1, 1):
        m.caixa((s * mx * 0.42 - 0.016, dobra - 0.009, h - 0.002),
                (s * mx * 0.42 + 0.016, dobra + 0.011, h + 0.019), METAL, 0.004)

    if suspenso:
        # Placa de acionamento na parede.
        z = h + 0.62
        m.caixa((-0.12, -0.012, z - 0.08), (0.12, 0.0, z + 0.08), ASSENTO, 0.004)
        m.caixa((-0.095, -0.016, z - 0.045), (0.018, -0.01, z + 0.045), METAL, 0.003)
        m.caixa((0.026, -0.016, z - 0.045), (0.095, -0.01, z + 0.045), METAL, 0.003)
    else:
        # Caixa acoplada, com tampa e botão.
        w, p, yc = mx * 1.03, fundo_caixa / 2 - 0.004, -fundo_caixa / 2 - 0.002
        topo = h + caixa_alt

        def anel(folga, z):
            return anel_retangular(0.0, yc, w - folga, p - folga, 0.035, z)

        m.aneis([anel(0.05, h - 0.004), anel(0.018, h - 0.004), anel(0.012, h + 0.008),
                 anel(0.009, h + caixa_alt * 0.3), anel(0.005, topo - 0.045),
                 anel(0.005, topo - 0.03), anel(0.05, topo - 0.03)], LOUCA)
        m.aneis([anel(0.05, topo - 0.032), anel(0.003, topo - 0.032), anel(0.0, topo - 0.028),
                 anel(0.0, topo - 0.012), anel(0.006, topo - 0.004), anel(0.02, topo),
                 anel(0.05, topo + 0.001)], LOUCA)
        for raio, x, z in ((0.026, 0.0, 0.004), (0.011, 0.01, 0.0065)):
            m.disco([(raio * 0.4, -0.004), (raio, -0.004), (raio, z - 0.001),
                     (raio * 0.92, z), (raio * 0.4, z)], x, yc, topo, METAL, lados=24)
    return m.terminar()


class MESH_OT_objetos_vaso_sanitario(ObjetoBase, bpy.types.Operator):
    """Adiciona um vaso sanitário na posição do cursor 3D"""
    bl_idname = "mesh.objetos_vaso_sanitario"
    bl_label = "Vaso sanitário"

    icone = 'MATFLUID'

    tipo: EnumProperty(name="Tipo", items=(
        ('CAIXA', "Caixa acoplada", "Apoiado no chão, com a caixa atrás"),
        ('SUSPENSO', "Suspenso", "Preso na parede, com placa de acionamento")))
    largura: medida("Largura", 0.37, 0.28, 0.5)
    comprimento: medida("Comprimento", 0.67, 0.5, 0.85)
    altura: medida("Altura da bacia", 0.4, 0.25, 0.55)
    caixa_alt: medida("Altura da caixa", 0.37, 0.2, 0.5)
    tampa: FloatProperty(name="Abertura da tampa", default=0.0, min=0.0, max=radians(92),
                         subtype='ANGLE')
    levantar: BoolProperty(name="Levantar o assento junto", default=False)
    cor: prop_cor((0.86, 0.86, 0.85, 1.0), "Cor da louça")
    cor_assento: prop_cor((0.84, 0.84, 0.83, 1.0), "Cor do assento")
    acabamento = ("cor", "cor_assento", "suavizacao")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=2, min=0, max=3)

    @property
    def grupos(self):
        caixa = ("caixa_alt",) if self.tipo == 'CAIXA' else ()
        return (("Vaso", ("tipo", "largura", "comprimento", "altura", *caixa)),
                ("Tampa", ("tampa", "levantar")))

    def gerar(self):
        return criar_geometria(self.tipo, self.largura, self.comprimento, self.altura,
                               self.caixa_alt, self.tampa, self.levantar)

    def materiais(self):
        return [
            criar_material("Louça", self.cor, rugosidade=0.08),
            criar_material("Assento", self.cor_assento, rugosidade=0.2),
            criar_material("Metal", (0.65, 0.65, 0.65, 1.0), metalico=1.0, rugosidade=0.12),
            criar_material("Água", (0.9, 0.97, 1.0, 1.0), rugosidade=0.0, transmissao=1.0,
                           ior=1.33),
        ]
