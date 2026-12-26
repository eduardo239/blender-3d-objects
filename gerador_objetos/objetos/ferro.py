# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import EIXO_Y, barra
from ..eletro import Montagem
from ..geometria import curva
from ..pecas import corda

CORPO, METAL, PRETO, AGUA = range(4)


def criar_ferro(m, comprimento, corpo=CORPO, metal=METAL, preto=PRETO, agua=AGUA, fio=True):
    """Ferro de passar apoiado em z = 0, com o bico para +X. Os índices são os materiais."""
    k = comprimento / 0.27
    largo = ((0, 0.62), (0.06, 0.86), (0.3, 1.0), (0.55, 0.88), (0.8, 0.5), (0.94, 0.2), (1, 0.05))
    passos = (0.0, 0.03, 0.09, 0.2, 0.34, 0.48, 0.61, 0.73, 0.83, 0.91, 0.965, 1.0)

    def anel(z, sx=1.0, sy=1.0, dx=0.0):
        """Contorno da base, encolhido e deslocado."""
        ida = [(-0.135 + 0.27 * t, -0.058 * curva(largo, t)) for t in passos]
        volta = [(x, -y) for x, y in reversed(ida)]
        return [(k * (x * sx + dx), k * y * sy, k * z) for x, y in ida + volta]

    m.aneis([anel(0.0, 0.5, 0.5), anel(0.0, 0.97, 0.95), anel(0.0015), anel(0.0075),
             anel(0.009, 0.97, 0.95), anel(0.009, 0.5, 0.5)], metal)
    m.aneis([anel(0.0085, 0.5, 0.5), anel(0.0085, 0.93, 0.9), anel(0.011, 0.95, 0.93),
             anel(0.024, 0.95, 0.93), anel(0.027, 0.9, 0.86), anel(0.027, 0.5, 0.5)], preto)
    m.aneis([anel(0.026, 0.5, 0.5, -0.004), anel(0.026, 0.88, 0.84, -0.004),
             anel(0.03, 0.9, 0.87, -0.004),
             anel(0.045, 0.82, 0.78, -0.012), anel(0.06, 0.7, 0.62, -0.02),
             anel(0.072, 0.58, 0.48, -0.026), anel(0.077, 0.48, 0.38, -0.028),
             anel(0.077, 0.25, 0.2, -0.028)], corpo)
    # Alça em arco, com o visor de água na frente e o botão de temperatura embaixo dela.
    barra(m, [(0.045 * k, 0.0, 0.055 * k), (0.052 * k, 0.0, 0.09 * k), (0.03 * k, 0.0, 0.122 * k),
              (-0.03 * k, 0.0, 0.13 * k), (-0.09 * k, 0.0, 0.122 * k), (-0.112 * k, 0.0, 0.085 * k),
              (-0.1 * k, 0.0, 0.045 * k)], EIXO_Y,
          ((0, 0.036 * k), (0.3, 0.03 * k), (0.7, 0.03 * k), (1, 0.05 * k)),
          ((0, 0.022 * k), (0.3, 0.021 * k), (0.7, 0.022 * k), (1, 0.026 * k)), corpo, 5)
    m.almofada((0.056 * k, -0.013 * k, 0.034 * k), (0.092 * k, 0.013 * k, 0.05 * k), 0.006 * k,
               agua)
    m.disco([(0.008 * k, 0.074 * k), (0.021 * k, 0.074 * k), (0.021 * k, 0.082 * k),
             (0.019 * k, 0.085 * k), (0.008 * k, 0.085 * k)], -0.03 * k, 0.0, 0.0, preto, lados=28)
    for i in range(2):
        x = (0.012 - 0.024 * i) * k
        m.disco([(0.003 * k, 0.136 * k), (0.0075 * k, 0.136 * k), (0.0075 * k, 0.144 * k),
                 (0.003 * k, 0.1455 * k)], x, 0.0, 0.0, preto, lados=16)
    if fio:
        corda(m, [(-0.1 * k, 0.0, 0.11 * k), (-0.128 * k, 0.0, 0.118 * k),
                  (-0.15 * k, 0.004, 0.118 * k)],
              [0.0065 * k, 0.0055 * k, 0.0042 * k], preto, 10)
        corda(m, [(-0.145 * k, 0.004, 0.118 * k), (-0.185 * k, 0.012, 0.1 * k),
                  (-0.215 * k, 0.03, 0.05 * k), (-0.235 * k, 0.06, 0.014 * k),
                  (-0.24 * k, 0.1, 0.0045),
                  (-0.2 * k, 0.15, 0.0035), (-0.12 * k, 0.16, 0.0035), (-0.05 * k, 0.13, 0.0035),
                  (0.0, 0.14, 0.0035), (0.03 * k, 0.18, 0.0035)], 0.0033, preto, 8)


def materiais_do_ferro(cor):
    return [criar_material("Plástico do ferro", cor, rugosidade=0.3),
            criar_material("Metal", (0.65, 0.65, 0.65, 1.0), metalico=1.0, rugosidade=0.15),
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.45),
            criar_material("Visor de água", (0.25, 0.5, 0.75, 1.0), rugosidade=0.08)]


class MESH_OT_objetos_ferro(ObjetoBase, bpy.types.Operator):
    """Adiciona um ferro de passar na posição do cursor 3D"""
    bl_idname = "mesh.objetos_ferro"
    bl_label = "Ferro de passar"

    icone = 'MOD_SMOOTH'
    grupos = (("Ferro", ("comprimento", "fio")),)

    comprimento: medida("Comprimento", 0.27, 0.15, 0.35)
    fio: BoolProperty(name="Fio", default=True)
    cor: prop_cor((0.08, 0.2, 0.42, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        m = Montagem()
        criar_ferro(m, self.comprimento, fio=self.fio)
        return m.terminar()

    def materiais(self):
        return materiais_do_ferro(self.cor)
