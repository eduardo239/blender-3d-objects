# SPDX-License-Identifier: GPL-3.0-or-later
"""Peças que ficam sobre a pia do banheiro: saboneteira e porta-escovas."""

from math import atan2, cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import EIXO_Y, barra, vasilha
from ..eletro import Montagem
from ..geometria import anel_retangular, virar
from ..pecas import corda
from .toalheiro import criar_metal

LOUCA, METAL, SABONETE = range(3)
CERDAS, PASTA, TAMPA, ESCOVA = 2, 3, 4, 5
CORES = ((0.03, 0.25, 0.5, 1.0), (0.6, 0.08, 0.12, 1.0), (0.1, 0.4, 0.16, 1.0),
         (0.75, 0.4, 0.03, 1.0))


def criar_saboneteira(tipo, altura, diametro):
    m = Montagem()
    if tipo == 'LIQUIDO':
        r, h = min(diametro / 2, altura * 0.45), altura * 0.72
        m.disco([(r * 0.4, 0.0), (r * 0.94, 0.0), (r, h * 0.03), (r, h * 0.3), (r, h * 0.7),
                 (r * 0.99, h * 0.9), (r * 0.9, h * 0.97), (r * 0.6, h), (r * 0.3, h)], 0.0, 0.0,
                 0.0,
                LOUCA, lados=40)
        q = r * 0.42
        m.disco([(q * 0.4, h - r * 0.03), (q, h - r * 0.03), (q, h + r * 0.25),
                 (q * 0.85, h + r * 0.33), (q * 0.4, h + r * 0.35)], 0.0, 0.0, 0.0, METAL, lados=28)
        topo = altura - r * 0.18
        m.disco([(q * 0.12, h + r * 0.3), (q * 0.27, h + r * 0.3), (q * 0.27, topo),
                 (q * 0.12, topo)],
                0.0, 0.0, 0.0, METAL, lados=16)
        m.disco([(q * 0.3, topo - r * 0.05), (q * 0.75, topo - r * 0.05),
                 (q * 0.78, topo + r * 0.1),
                 (q * 0.6, topo + r * 0.17), (q * 0.3, topo + r * 0.18)], 0.0, 0.0, 0.0, METAL,
                 lados=24)
        z = topo + r * 0.05
        corda(m, [(0.0, 0.0, z), (0.0, -r * 0.6, z), (0.0, -r * 1.0, z - r * 0.02),
                  (0.0, -r * 1.12, z - r * 0.08), (0.0, -r * 1.14, z - r * 0.2)],
              [r * 0.1, r * 0.09, r * 0.075, r * 0.07, r * 0.065], METAL, 12)
        return m.terminar()
    # Prato raso com o sabonete.
    a, b, h = diametro * 0.75, diametro * 0.52, min(0.024, diametro * 0.3)
    e = h * 0.16

    def anel(recuo, z):
        return anel_retangular(0.0, 0.0, a - recuo, b - recuo, (b - recuo) * 0.8, z)

    m.aneis([anel(b * 0.7, 0.0), anel(b * 0.34, 0.0), anel(b * 0.28, h * 0.08),
             anel(b * 0.12, h * 0.5),
             anel(e * 0.2, h * 0.94), anel(e * 0.6, h), anel(e * 1.4, h * 0.95),
             anel(b * 0.12 + e, h * 0.58), anel(b * 0.3 + e, h * 0.26), anel(b * 0.4 + e, h * 0.2),
             anel(b * 0.75, h * 0.2)], LOUCA)
    m.almofada((-a * 0.56, -b * 0.5, h * 0.24), (a * 0.56, b * 0.5, h * 0.24 + b * 0.42), b * 0.19,
               SABONETE, b * 0.05)
    return m.terminar()


def criar_escova(material):
    """Escova de dentes em pé, apoiada em z = 0, com as cerdas para +X."""
    m = Montagem()
    barra(m, [(0.0, 0.0, 0.0), (0.001, 0.0, 0.05), (0.0, 0.0, 0.1), (0.0015, 0.0, 0.14),
              (0.0, 0.0, 0.16)],
          EIXO_Y, ((0, 0.007), (0.1, 0.011), (0.5, 0.012), (0.8, 0.007), (1, 0.006)),
          ((0, 0.005), (0.1, 0.007), (0.6, 0.007), (1, 0.004)), material, 4, 10)
    m.almofada((-0.0028, -0.0062, 0.155), (0.0028, 0.0062, 0.187), 0.0026, material)
    for i in range(4):
        for j in range(3):
            y, z = -0.0036 + 0.0036 * j, 0.1605 + 0.007 * i
            m.caixa((0.002, y - 0.0014, z - 0.0026),
                    (0.013 + 0.0012 * (i % 2), y + 0.0014, z + 0.0026), CERDAS, 0.0006)
    return m.partes


def criar_porta_escovas(altura, diametro, escovas, pasta):
    m = Montagem()
    r, h = min(diametro / 2, altura * 0.8), altura
    parede = min(0.004, r * 0.12)
    vasilha(m, lambda z: r * (0.93 + 0.07 * z / h), h, parede, parede * 1.5, r * 0.14, 0.0, LOUCA,
            LOUCA, 40)
    # Cada escova se apoia no fundo, perto do meio, e na borda.
    livre = r - parede - 0.0065
    base = livre * 0.4
    tomba = atan2(livre - base, h)
    c, s = cos(tomba), sin(tomba)
    z0 = parede * 1.5 + 0.0065 * s + 0.0005
    for i in range(escovas):
        for verts, faces, material in criar_escova(ESCOVA + i):
            tortas = [(base + x * c + z * s, y, z0 + z * c - x * s) for x, y, z in verts]
            m.partes.append((virar(tortas, 0.5 + 2 * pi * i / max(escovas, 3)), faces, material))
    if pasta:
        # Tubo de pasta deitado ao lado: redondo perto da tampa e chato na outra ponta.
        lados, aneis = 20, []
        for t, a, b, z in ((0.0, 0.5, 0.5, 1.0), (0.0, 0.95, 0.95, 1.0), (0.06, 1.0, 1.0, 1.0),
                           (0.35, 1.08, 0.86, 0.87), (0.7, 1.2, 0.5, 0.52), (0.92, 1.28, 0.12, 0.2),
                           (1.0, 1.28, 0.1, 0.18), (1.0, 0.6, 0.05, 0.18)):
            aneis.append([(r + 0.045 + 0.018 * a * cos(g), -0.055 + 0.13 * t,
                           0.0185 * z + 0.018 * b * sin(g))
                          for g in (-2 * pi * k / lados for k in range(lados))])
        m.aneis(aneis, PASTA)
        m.disco([(0.004, -0.002), (0.0105, -0.002), (0.011, 0.02), (0.01, 0.022), (0.004, 0.022)],
                r + 0.045, -0.055, 0.0185, TAMPA, True, 20)
    return m.terminar()


class MESH_OT_objetos_saboneteira(ObjetoBase, bpy.types.Operator):
    """Adiciona uma saboneteira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_saboneteira"
    bl_label = "Saboneteira"

    icone = 'MOD_FLUIDSIM'

    tipo: EnumProperty(name="Tipo", items=(
        ('LIQUIDO', "Sabonete líquido", "Frasco com bomba"), ('BARRA', "Sabonete em barra", "")))
    altura: medida("Altura", 0.17, 0.1, 0.25)
    diametro: medida("Diâmetro", 0.075, 0.05, 0.12)
    metal_preto: BoolProperty(name="Metal preto", default=False)
    cor: prop_cor((0.75, 0.73, 0.68, 1.0))
    cor_sabonete: prop_cor((0.75, 0.5, 0.42, 1.0), "Cor do sabonete")

    @property
    def grupos(self):
        altura = ("altura",) if self.tipo == 'LIQUIDO' else ()
        return (("Saboneteira", ("tipo", *altura, "diametro")),)

    @property
    def acabamento(self):
        return ("cor", "metal_preto" if self.tipo == 'LIQUIDO' else "cor_sabonete", "suavizacao")

    def gerar(self):
        return criar_saboneteira(self.tipo, self.altura, self.diametro)

    def materiais(self):
        return [criar_material("Louça", self.cor, rugosidade=0.2), criar_metal(self.metal_preto),
                criar_material("Sabonete", self.cor_sabonete, rugosidade=0.35)]


class MESH_OT_objetos_porta_escovas(ObjetoBase, bpy.types.Operator):
    """Adiciona um porta-escovas de dentes na posição do cursor 3D"""
    bl_idname = "mesh.objetos_porta_escovas"
    bl_label = "Porta-escovas"

    icone = 'BRUSH_DATA'
    grupos = (("Porta-escovas", ("altura", "diametro", "escovas", "pasta")),)

    altura: medida("Altura", 0.105, 0.07, 0.15)
    diametro: medida("Diâmetro", 0.075, 0.055, 0.12)
    escovas: IntProperty(name="Escovas", default=2, min=0, max=4)
    pasta: BoolProperty(name="Pasta de dentes", default=True)
    cor: prop_cor((0.75, 0.73, 0.68, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_porta_escovas(self.altura, self.diametro, self.escovas, self.pasta)

    def materiais(self):
        return [criar_material("Louça", self.cor, rugosidade=0.2), criar_metal(False),
                criar_material("Cerdas", (0.8, 0.84, 0.86, 1.0), rugosidade=0.7),
                criar_material("Tubo de pasta", (0.78, 0.1, 0.09, 1.0), rugosidade=0.3),
                criar_material("Tampa", (0.8, 0.8, 0.8, 1.0), rugosidade=0.35),
                *(criar_material("Escova", cor, rugosidade=0.3) for cor in CORES)]
