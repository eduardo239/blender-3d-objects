# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..geometria import juntar, virar

ESQUADRIA, VIDRO, PEDRA, METAL = range(4)
TIPOS = (('CORRER', "De correr", "Duas folhas que deslizam"),
         ('ABRIR', "De abrir", "Duas folhas que abrem para fora"),
         ('BASCULANTE', "Basculante", "Lâminas de vidro que inclinam juntas"))


def criar_folha(largura, altura, perfil, esp):
    """Folha de vidro com o canto de baixo em x = 0 e z = 0, centrada em y = 0."""
    m = Montagem()
    p = min(perfil, largura * 0.2, altura * 0.2)
    m.em_pe([(0.0, 0.0, largura, altura)], [(p, p, largura - p, altura - p)], -esp / 2, esp / 2,
            ESQUADRIA, 0.002)
    m.caixa((p * 0.8, -0.002, p * 0.8), (largura - p * 0.8, 0.002, altura - p * 0.8), VIDRO, 0.0005)
    return m.partes


def criar_geometria(largura, altura, peitoril, espessura, tipo, abertura):
    """Janela para um vão em uma parede que vai de y = 0 a espessura."""
    meio, menor = largura / 2, min(largura, altura)
    z0, z1 = peitoril, peitoril + altura
    m = Montagem()

    # Pedra do peitoril e marco em volta do vão.
    pedra = min(0.02, altura * 0.05)
    m.caixa((-meio - 0.03, -0.025, z0), (meio + 0.03, espessura + 0.035, z0 + pedra), PEDRA, 0.003)
    z0 += pedra * 0.8
    b = min(0.035, menor * 0.08)
    fundo = min(0.085, espessura * 0.9)
    centro = espessura / 2
    m.em_pe([(-meio, z0, meio, z1)], [(-meio + b, z0 + b, meio - b, z1 - b)],
            centro - fundo / 2, centro + fundo / 2, ESQUADRIA)
    # Acabamento por dentro.
    g = min(0.045, menor * 0.1)
    m.em_pe([(-meio - g, z0 + 0.002, meio + g, z1 + g)],
            [(-meio + b * 0.4, z0 - 1.0, meio - b * 0.4, z1 - b * 0.4)], -0.01, 0.001, ESQUADRIA)

    x0, x1, z0, z1 = -meio + b, meio - b, z0 + b, z1 - b
    larg, alto = x1 - x0, z1 - z0
    esp, perfil = fundo * 0.36, min(0.045, menor * 0.08)

    def por(partes, mover):
        m.partes += [([mover(*v) for v in verts], faces, material)
                     for verts, faces, material in partes]

    if tipo == 'CORRER':
        w = larg / 2 + perfil * 0.5
        desliza = abertura * (larg - w)
        folha = criar_folha(w, alto, perfil, esp)
        por(folha, lambda x, y, z: (x0 + desliza + x, centro - esp * 0.6 + y, z0 + z))
        por(folha, lambda x, y, z: (x1 - w + x, centro + esp * 0.6 + y, z0 + z))
        # Puxador da folha da frente.
        x, h = x0 + desliza + perfil * 0.5, min(0.12, alto * 0.2)
        zc = (z0 + z1) / 2
        m.caixa((x - perfil * 0.2, centro - esp * 1.1 - 0.012, zc - h / 2),
                (x + perfil * 0.2, centro - esp * 1.1 + 0.002, zc + h / 2), METAL, 0.003)
    elif tipo == 'ABRIR':
        w = larg / 2 - 0.0015
        angulo = abertura * pi * 0.6
        folha = [(virar(verts, 0.0, 0.0, -esp / 2), faces, material)
                 for verts, faces, material in criar_folha(w, alto, perfil, esp)]
        esquerda = [(virar(verts, angulo), faces, material) for verts, faces, material in folha]
        y = centro + fundo * 0.5
        por(esquerda, lambda x, y1, z: (x0 + x, y + y1, z0 + z))
        m.partes += [([(-x, y1, z) for x, y1, z in verts], [tuple(reversed(f)) for f in faces], mat)
                     for verts, faces, mat in m.partes[-len(esquerda):]]
    else:
        n = max(2, round(alto / 0.28))
        passo = alto / n
        a = abertura * pi / 3
        folha = criar_folha(larg, passo * 0.985, min(perfil * 0.6, passo * 0.15), esp * 0.7)
        for i in range(n):
            zc = z0 + passo * (i + 0.5)

            def inclinar(x, y, z):
                h = z - passo * 0.4925
                return (x0 + x, centro + y * cos(a) + h * sin(a), zc + h * cos(a) - y * sin(a))

            por(folha, inclinar)
    return juntar(m.partes)


def criar_materiais(cor=(0.8, 0.8, 0.8, 1.0), cor_pedra=(0.55, 0.53, 0.5, 1.0)):
    return [
        criar_material("Esquadria", cor, rugosidade=0.35),
        criar_vidro_plano("Vidro da janela"),
        criar_material("Peitoril", cor_pedra, rugosidade=0.25),
        criar_material("Fecho", (0.5, 0.5, 0.5, 1.0), metalico=1.0, rugosidade=0.3),
    ]


class MESH_OT_objetos_janela(ObjetoBase, bpy.types.Operator):
    """Adiciona uma janela, com o cursor 3D marcando o chão no meio do vão"""
    bl_idname = "mesh.objetos_janela"
    bl_label = "Janela"

    icone = 'MOD_LATTICE'
    acabamento = ("cor", "cor_pedra", "suavizacao")
    grupos = (
        ("Janela", ("tipo", "largura", "altura", "peitoril", "espessura", "abertura")),
    )

    tipo: EnumProperty(name="Tipo", items=TIPOS)
    largura: medida("Largura do vão", 1.4, 0.4, 3)
    altura: medida("Altura do vão", 1.2, 0.3, 2.4)
    peitoril: medida("Altura do peitoril", 1.0, 0, 2, "Do chão até o vão")
    espessura: medida("Espessura da parede", 0.15, 0.05, 0.4)
    abertura: FloatProperty(name="Abertura", default=0.0, min=0, max=1, subtype='FACTOR')
    cor: prop_cor((0.8, 0.8, 0.8, 1.0), "Cor da esquadria")
    cor_pedra: prop_cor((0.55, 0.53, 0.5, 1.0), "Cor do peitoril")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.peitoril, self.espessura,
                               self.tipo, self.abertura)

    def materiais(self):
        return criar_materiais(self.cor, self.cor_pedra)
