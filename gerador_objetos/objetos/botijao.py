# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, prop_cor
from ..cozinha import rosca
from ..eletro import Montagem
from ..geometria import dar_espessura
from ..pecas import corda
from ..rotacao import girar_anel

CORPO, METAL, PRETO, MANGUEIRA = range(4)


def gola(m, raio, z0, z1, vaos):
    """Chapa curva em volta da válvula, com aberturas para as mãos."""
    lados = 48
    alturas = (0.0, 0.15, 0.3, 0.76, 0.9, 1.0)
    niveis = len(alturas)
    pontos = [(raio * cos(2 * pi * i / lados), raio * sin(2 * pi * i / lados),
               z0 + (z1 - z0) * t) for i in range(lados) for t in alturas]
    faces = []
    for i in range(lados):
        g = (i + 0.5) / lados * vaos % 1.0
        for j in range(niveis - 1):
            if 0.24 < g < 0.76 and j == 2:
                continue  # abertura
            n = (i + 1) % lados
            faces.append((i * niveis + j, n * niveis + j, n * niveis + j + 1, i * niveis + j + 1))
    m.partes.append((*dar_espessura(pontos, [0.003] * len(pontos), faces), CORPO))
    rosca(m, raio, 0.0045, 0.0, 0.0, z1, CORPO, 48)


def criar_geometria(tipo, registro):
    m = Montagem()
    if tipo == 'P13':
        r, z0, z1, topo = 0.18, 0.035, 0.36, 0.46
    else:
        r, z0, z1, topo = 0.19, 0.05, 1.14, 1.28
    # Corpo com as duas calotas, a solda no meio e o pé.
    b = r * 0.52
    perfil = [(r * 0.25, z0), (r * 0.55, z0 + b * 0.08), (r * 0.8, z0 + b * 0.27),
              (r * 0.95, z0 + b * 0.6), (r, z0 + b)]
    meio = (z0 + z1) / 2
    perfil += [(r, meio - 0.014), (r + 0.003, meio - 0.008), (r + 0.003, meio + 0.008),
               (r, meio + 0.014)]
    perfil += [(r, z1 - b), (r * 0.95, z1 - b * 0.6), (r * 0.8, z1 - b * 0.27),
               (r * 0.55, z1 - b * 0.08), (r * 0.25, z1)]
    m.disco(perfil, 0.0, 0.0, 0.0, CORPO, lados=48)
    p = r * 0.78
    verts = [(p, 0.0), (p + 0.004, 0.0), (p + 0.004, z0 + b * 0.3), (p, z0 + b * 0.3)]
    m.partes.append((*girar_anel(verts, 48), CORPO))
    rosca(m, p + 0.002, 0.005, 0.0, 0.0, 0.005, CORPO, 48)
    gola(m, r * 0.58, z1 - b * 0.13, topo, 3 if tipo == 'P13' else 2)

    # Válvula, registro com a borboleta e mangueira.
    m.disco([(0.008, z1 - 0.004), (0.021, z1 - 0.004), (0.021, z1 + 0.008), (0.014, z1 + 0.012),
             (0.014, z1 + 0.032), (0.008, z1 + 0.034)], 0.0, 0.0, 0.0, METAL, lados=24)
    if not registro:
        m.disco([(0.007, z1 + 0.03), (0.0165, z1 + 0.03), (0.0165, z1 + 0.045),
                 (0.007, z1 + 0.047)], 0.0,
                0.0, 0.0, PRETO, lados=20)
        return m.terminar()
    z = z1 + 0.05
    m.almofada((-0.03, -0.012, z - 0.022), (0.03, 0.012, z - 0.002), 0.006, PRETO)
    m.disco([(0.012, z - 0.004), (0.033, z - 0.004), (0.036, z + 0.004), (0.034, z + 0.014),
             (0.012, z + 0.018)], 0.0, 0.0, 0.0, METAL, lados=32)
    m.disco([(0.008, z + 0.016), (0.014, z + 0.016), (0.014, z + 0.024), (0.008, z + 0.026)], 0.0,
            0.0, 0.0, PRETO, lados=20)
    m.almofada((-0.02, -0.004, z + 0.018), (0.02, 0.004, z + 0.038), 0.003, PRETO)
    corda(m, [(0.03, 0.0, z + 0.004), (0.05, 0.0, z + 0.004), (0.066, 0.0, z + 0.004)], 0.007,
          METAL, 12)
    alto = topo + 0.05
    corda(m, [(0.056, 0.0, z + 0.004), (0.075, 0.0, z + 0.01), (0.092, 0.002, z + 0.035),
              (0.108, 0.01, alto - 0.004), (0.135, 0.022, alto + 0.008), (0.17, 0.04, alto - 0.015),
              (r + 0.018, 0.055, topo - 0.06), (r + 0.03, 0.07, z1 * 0.72),
              (r + 0.03, 0.09, z1 * 0.4),
              (r + 0.035, 0.11, 0.09), (r + 0.06, 0.13, 0.025), (r + 0.12, 0.16, 0.0085),
              (r + 0.24, 0.2, 0.0085)], 0.0075, MANGUEIRA, 10)
    return m.terminar()


class MESH_OT_objetos_botijao(ObjetoBase, bpy.types.Operator):
    """Adiciona um botijão de gás na posição do cursor 3D"""
    bl_idname = "mesh.objetos_botijao"
    bl_label = "Botijão de gás"

    icone = 'MOD_FLUID'
    grupos = (("Botijão", ("tipo", "registro")),)

    tipo: EnumProperty(name="Tamanho", items=(
        ('P13', "P13", "O de cozinha, com 13 kg"), ('P45', "P45", "Cilindro alto, com 45 kg")))
    registro: BoolProperty(name="Registro e mangueira", default=True)
    cor: prop_cor((0.05, 0.16, 0.36, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.tipo, self.registro)

    def materiais(self):
        return [criar_material("Pintura do botijão", self.cor, metalico=0.2, rugosidade=0.4),
                criar_material("Metal", (0.6, 0.55, 0.42, 1.0), metalico=1.0, rugosidade=0.3),
                criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.5),
                criar_material("Mangueira", (0.75, 0.36, 0.03, 1.0), rugosidade=0.5)]
