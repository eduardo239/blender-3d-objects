# SPDX-License-Identifier: GPL-3.0-or-later
from math import pi

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import virar
from ..pecas import corda

METAL, MADEIRA, PILAR, TOPO, TRINCO = range(5)


def criar_folha(m, tipo, w, h, z0, puxador):
    """Folha do portão entre x = 0 e x = w. puxador é o lado do trinco, ou 0 sem ele."""
    t = 0.045
    g = 0.02  # metade da grossura
    m.em_pe([(0.0, z0, w, h)], [(t, z0 + t, w - t, h - t)], -g, g, METAL, 0.004)
    zm = z0 + (h - z0) * 0.32
    if tipo == 'GRADE':
        m.caixa((t - 0.002, -g * 0.7, zm - 0.018), (w - t + 0.002, g * 0.7, zm + 0.018), METAL,
                0.003)
        n = max(2, round((w - 2 * t) / 0.115))
        for i in range(1, n):
            x = t + (w - 2 * t) * i / n
            for a, b in ((z0 + t - 0.002, zm - 0.017), (zm + 0.017, h - t + 0.002)):
                m.caixa((x - 0.009, -0.009, a), (x + 0.009, 0.009, b), METAL, 0.002)
    elif tipo == 'CHAPA':
        # Chapa dobrada em gomos.
        n = max(2, round((w - 2 * t) / 0.1))
        passo = (w - 2 * t) / n
        m.caixa((t - 0.002, -0.004, z0 + t - 0.002), (w - t + 0.002, 0.004, h - t + 0.002), METAL,
                0.001)
        for i in range(n):
            x = t + passo * i
            m.caixa((x + passo * 0.18, -0.014, z0 + t + 0.004),
                    (x + passo * 0.82, 0.014, h - t - 0.004), METAL, 0.005)
    else:
        n = max(3, round((h - z0 - 2 * t) / 0.11))
        passo = (h - z0 - 2 * t) / n
        for i in range(n):
            z = z0 + t + passo * i
            m.caixa((t - 0.012, -0.011, z + passo * 0.07), (w - t + 0.012, 0.011, z + passo * 0.93),
                    MADEIRA, 0.003)
    if puxador:
        x = w - t * 0.5 if puxador > 0 else t * 0.5
        for s in (-1, 1):
            y = s * (g + 0.045)
            z = 1.02 if h > 1.3 else h * 0.75
            corda(m, [(x, s * (g - 0.004), z - 0.13), (x, y * 0.9, z - 0.13), (x, y, z - 0.12),
                      (x, y, z), (x, y, z + 0.12), (x, y * 0.9, z + 0.13),
                      (x, s * (g - 0.004), z + 0.13)],
                  0.008, TRINCO, 10)
        m.caixa((x - 0.018, -g - 0.004, z - 0.24), (x + 0.018, g + 0.004, z - 0.17), TRINCO, 0.003)


def criar_geometria(tipo, abrir, largura, altura, folhas, abertura, pilares, pilar):
    m = Montagem()
    w, h = largura / 2, altura
    z0 = 0.06
    folga = 0.012
    partes = []
    if abrir == 'CORRER':
        # Uma folha só, que corre por trás do pilar direito, sobre um trilho.
        p = Montagem()
        criar_folha(p, tipo, largura + 0.06, h, z0, -1)
        y = pilar / 2 + 0.05 if pilares else 0.05
        for x in (0.25, largura - 0.19):
            p.disco([(0.012, -0.012), (0.04, -0.012), (0.036, 0.0), (0.04, 0.012), (0.012, 0.012)],
                    x, 0.0, 0.046, TRINCO, True, 24)
        dx = -w - 0.03 + largura * abertura
        partes += [([(a + dx, b + y, c) for a, b, c in v], f, mat) for v, f, mat in p.partes]
        m.caixa((-w, y - 0.012, 0.0), (w * 3 + 0.05, y + 0.012, 0.009), TRINCO, 0.002)
    else:
        largas = [(-w, 1, w * 2)] if folhas == 1 else [(-w, 1, w), (w, -1, w)]
        for x, s, tamanho in largas:
            p = Montagem()
            criar_folha(p, tipo, tamanho - folga * (2 if folhas == 1 else 1.5), h, z0, 1)
            for z in (z0 + 0.25, h - 0.25):
                p.disco([(0.004, z - 0.05), (0.013, z - 0.05), (0.013, z + 0.05),
                         (0.004, z + 0.05)],
                        -0.004, 0.0, 0.0, TRINCO, lados=14)
            angulo = abertura * pi / 2
            for verts, faces, mat in p.partes:
                if s < 0:
                    # A outra folha é a mesma, girada de meia-volta.
                    verts = virar(verts, pi - angulo)
                else:
                    verts = virar(verts, angulo)
                partes.append(([(a + x + s * folga, b, c) for a, b, c in verts], faces, mat))
    m.partes += partes
    if pilares:
        q = pilar / 2
        alto = h + 0.12
        for s in (-1, 1):
            x = s * (w + q)
            m.caixa((x - q, -q, 0.0), (x + q, q, alto), PILAR, 0.006)
            m.caixa((x - q - 0.03, -q - 0.03, alto), (x + q + 0.03, q + 0.03, alto + 0.05), TOPO,
                    0.008)
            m.caixa((x - q * 0.8, -q * 0.8, alto + 0.045), (x + q * 0.8, q * 0.8, alto + 0.085),
                    TOPO, 0.02)
    return m.terminar()


class MESH_OT_objetos_portao(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um portão na posição do cursor 3D"""
    bl_idname = "mesh.objetos_portao"
    bl_label = "Portão"

    icone = 'MOD_LATTICE'
    veios = 'ZXXXZ'

    tipo: EnumProperty(name="Fechamento", items=(
        ('RIPAS', "Ripas de madeira", ""), ('GRADE', "Grade", ""), ('CHAPA', "Chapa fechada", "")))
    abrir: EnumProperty(name="Abre", items=(
        ('GIRAR', "Girando", ""), ('CORRER', "Correndo", "Sobre um trilho, para a direita")))
    folhas: IntProperty(name="Folhas", default=2, min=1, max=2)
    largura: medida("Largura", 3.0, 0.8, 5)
    altura: medida("Altura", 2.0, 0.9, 3)
    abertura: FloatProperty(name="Abertura", default=0.0, min=0, max=1, subtype='FACTOR')
    pilares: BoolProperty(name="Pilares", default=True)
    pilar: medida("Largura do pilar", 0.3, 0.15, 0.5)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_metal: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor do metal")
    cor_pilar: prop_cor((0.66, 0.64, 0.6, 1.0), "Cor dos pilares")

    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        folhas = ("folhas",) if self.abrir == 'GIRAR' else ()
        pilar = ("pilar",) if self.pilares else ()
        return (("Portão", ("tipo", "abrir", *folhas, "largura", "altura", "abertura")),
                ("Pilares", ("pilares", *pilar)))

    @property
    def acabamento(self):
        madeira = super().acabamento if self.tipo == 'RIPAS' else ("suavizacao",)
        return (*madeira, "cor_metal", *(("cor_pilar",) if self.pilares else ()))

    def gerar(self):
        return criar_geometria(self.tipo, self.abrir, self.largura, self.altura, self.folhas,
                               self.abertura, self.pilares, self.pilar)

    def materiais(self):
        metal = criar_material("Metal", self.cor_metal, metalico=0.4, rugosidade=0.4)
        return [metal,
                self.materiais_de_madeira()[0] if self.tipo == 'RIPAS' else metal,
                criar_material("Pilar", self.cor_pilar, rugosidade=0.9),
                criar_material("Topo do pilar", (0.4, 0.39, 0.37, 1.0), rugosidade=0.85),
                criar_material("Trinco", (0.45, 0.45, 0.45, 1.0), metalico=1.0, rugosidade=0.3)]
