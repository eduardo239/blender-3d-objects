# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..geometria import almofada

TECIDO, PES, ENFEITE = range(3)


def inclinar(verts, angulo, y, z):
    """Gira os pontos em torno do eixo X que passa por (y, z), deitando para trás."""
    c, s = cos(angulo), sin(angulo)
    return [(a, y + (b - y) * c + (h - z) * s, z + (h - z) * c - (b - y) * s) for a, b, h in verts]


def criar_geometria(lugares, lugar, profundidade, altura, assento, braco, chaise, chaise_prof,
                    enfeites):
    meio = lugares * lugar / 2
    total = meio + braco
    p = profundidade
    pe = min(0.1, assento * 0.3)
    altura = max(altura, assento * 1.4)
    colchao = min(0.17, (assento - pe) * 0.5)
    base = assento - colchao  # topo da estrutura, embaixo das almofadas
    encosto = min(0.2, p * 0.25)
    fofo = min(0.05, colchao * 0.35, lugar * 0.15)
    # O lado comprido da chaise fica em um dos lugares da ponta.
    ponta = {'DIREITA': lugares - 1, 'ESQUERDA': 0}.get(chaise, -1)
    avanco = max(0.0, chaise_prof - p) if ponta >= 0 else 0.0

    m = Montagem()
    m.almofada((-total + 0.004, -p + 0.02, pe), (total - 0.004, -0.01, base), 0.025, TECIDO)
    m.almofada((-total, -encosto * 0.75, pe), (total, 0.0, altura * 0.92), 0.05, TECIDO)
    alto_braco = min(assento + 0.17, altura * 0.85)
    for s in (-1, 1):
        a, b = sorted((s * total, s * meio))
        m.almofada((a, -p, pe), (b, -0.005, alto_braco), min(0.05, braco * 0.4), TECIDO, 0.008)
    if avanco > 0:
        x0 = -meio + ponta * lugar
        fora = braco if ponta == 0 else 0.0, braco if ponta == lugares - 1 else 0.0
        m.almofada((x0 - fora[0], -p - avanco, pe), (x0 + lugar + fora[1], -p + 0.1, base), 0.025,
                   TECIDO)

    # Almofadas do assento e do encosto.
    folga = 0.004
    deita = radians(10)
    for i in range(lugares):
        x0, x1 = -meio + i * lugar + folga, -meio + (i + 1) * lugar - folga
        frente = -p - 0.015 - (avanco if i == ponta else 0.0)
        m.almofada((x0, frente, base - 0.005), (x1, -encosto * 0.6, assento), fofo, TECIDO, 0.018)
        y = -encosto * 0.7
        grosso = min(0.17, p * 0.2)
        verts, faces = almofada((x0, y - grosso, assento - 0.01), (x1, y, altura), fofo * 1.2, 0.03,
                                1)
        m.partes.append((inclinar(verts, deita, y, assento), faces, TECIDO))
    if enfeites:
        lado = min(0.42, lugar * 0.7, (altura - assento) * 1.1)
        for s in (-1, 1) if lugares > 1 else (1,):
            x = s * (meio - lado * 0.55)
            y = -encosto * 0.7 - min(0.17, p * 0.2) - 0.05
            verts, faces = almofada((x - lado / 2, y - 0.05, assento + 0.005),
                                    (x + lado / 2, y + 0.05, assento + lado), 0.045, 0.045, 1)
            m.partes.append((inclinar(verts, radians(20), y, assento), faces, ENFEITE))

    # Pés.
    r = min(0.025, braco * 0.2)
    cantos = [(s * (total - 0.07), y) for s in (-1, 1) for y in (-0.08, -p + 0.08)]
    if avanco > 0:
        x0 = -meio + ponta * lugar
        cantos += [(x0 + 0.06, -p - avanco + 0.07), (x0 + lugar - 0.06, -p - avanco + 0.07)]
    for x, y in cantos:
        m.disco([(r * 0.3, 0.0), (r * 0.6, 0.0), (r * 0.65, pe * 0.06), (r, pe * 0.95),
                 (r, pe + 0.004), (r * 0.4, pe + 0.004)], x, y, 0.0, PES, lados=16)
    return m.terminar()


class MESH_OT_objetos_sofa(ObjetoBase, bpy.types.Operator):
    """Adiciona um sofá na posição do cursor 3D"""
    bl_idname = "mesh.objetos_sofa"
    bl_label = "Sofá"

    icone = 'MESH_CUBE'
    acabamento = ("cor", "cor_enfeite", "cor_pes", "suavizacao")

    lugares: IntProperty(name="Lugares", default=3, min=1, max=6)
    lugar: medida("Largura de cada lugar", 0.65, 0.4, 1.1)
    profundidade: medida("Profundidade", 0.92, 0.6, 1.3)
    altura: medida("Altura", 0.82, 0.5, 1.2)
    assento: medida("Altura do assento", 0.44, 0.25, 0.6)
    braco: medida("Largura do braço", 0.17, 0.06, 0.35)
    chaise: EnumProperty(name="Chaise", items=(
        ('SEM', "Sem chaise", ""), ('DIREITA', "À direita", "Visto de frente"),
        ('ESQUERDA', "À esquerda", "Visto de frente")))
    chaise_prof: medida("Comprimento da chaise", 1.55, 0.8, 2.2)
    enfeites: BoolProperty(name="Almofadas soltas", default=True)
    cor: prop_cor((0.36, 0.37, 0.38, 1.0), "Cor do tecido")
    cor_enfeite: prop_cor((0.55, 0.25, 0.08, 1.0), "Cor das almofadas soltas")
    cor_pes: prop_cor((0.16, 0.08, 0.035, 1.0), "Cor dos pés")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=2, min=0, max=3)

    @property
    def grupos(self):
        chaise = ["chaise"] + (["chaise_prof"] if self.chaise != 'SEM' else [])
        return (
            ("Sofá", ("lugares", "lugar", "profundidade", "altura", "assento", "braco")),
            ("Extras", (*chaise, "enfeites")),
        )

    def gerar(self):
        return criar_geometria(self.lugares, self.lugar, self.profundidade, self.altura,
                               self.assento, self.braco, self.chaise, self.chaise_prof,
                               self.enfeites)

    def materiais(self):
        return [
            criar_tecido("Tecido do sofá", self.cor),
            criar_material("Pés do sofá", self.cor_pes, rugosidade=0.4),
            criar_tecido("Tecido das almofadas", self.cor_enfeite, 700.0),
        ]
