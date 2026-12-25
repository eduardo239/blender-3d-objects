# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import medida
from ..eletro import CORPO, LUZ, METAL, PRETO, Eletrodomestico, Montagem
from ..geometria import anel_retangular, ligar_aneis


def criar_geometria(largura, profundidade, altura, teto, aba, cone, duto):
    altura = min(altura, teto * 0.85)
    livre = teto - altura
    aba = min(aba, livre * 0.3)
    cone = min(cone, livre * 0.5)
    duto = min(duto, largura * 0.7, profundidade * 0.8)
    meio = largura / 2

    def anel(meio_x, prof, z, folga=0.0):
        """Anel encostado na parede (y = 0), menor que o contorno pela folga."""
        return anel_retangular(0.0, -prof / 2, meio_x - folga, prof / 2 - folga, 0.006, z)

    m = Montagem()
    # Aba reta, cone e duto até o teto, em uma peça só.
    z1 = altura + aba
    z2 = z1 + cone
    aneis = [anel(meio, profundidade, altura, min(largura, profundidade) * 0.2),
             anel(meio, profundidade, altura, 0.004), anel(meio, profundidade, altura + 0.004),
             anel(meio, profundidade, z1 - 0.004), anel(meio, profundidade, z1 + 0.002, 0.004)]
    for t in (0.3, 0.6, 0.85, 1.0):
        s = 1 - (1 - t) ** 1.7  # o cone fecha rápido e depois sobe
        aneis.append(anel(meio + (duto / 2 - meio) * s, profundidade + (duto - profundidade) * s,
                          z1 + cone * t))
    aneis += [anel(duto / 2, duto, z2 + (teto - z2) * 0.1), anel(duto / 2, duto, teto - 0.004),
              anel(duto / 2, duto, teto, 0.002), anel(duto / 2, duto, teto, duto * 0.2)]
    m.partes.append((*ligar_aneis(aneis), CORPO))

    # Por baixo: dois filtros e duas lâmpadas na parte da frente.
    y0, y1 = -profundidade * 0.72, -profundidade * 0.08
    for s in (-1, 1):
        x0, x1 = sorted((s * meio * 0.03, s * meio * 0.92))
        m.caixa((x0, y0, altura - 0.005), (x1, y1, altura + 0.002), METAL)
        n = 7
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5) / n
            m.caixa((x0 + 0.015, y - 0.006, altura - 0.007), (x1 - 0.015, y + 0.006, altura),
                    PRETO, 0.001)
        raio = min(0.03, profundidade * 0.07)
        m.disco([(raio * 0.5, -0.004), (raio, -0.004), (raio, 0.002), (raio * 0.5, 0.002)],
                s * meio * 0.55, -profundidade * 0.86, altura, LUZ)

    # Botões na frente da aba.
    b = min(0.008, aba * 0.2)
    for i in range(4):
        m.disco([(b * 0.5, -0.002), (b, -0.002), (b, 0.003), (b * 0.5, 0.003)],
                (i - 1.5) * b * 4, -profundidade, altura + aba / 2, PRETO, de_frente=True, lados=12)
    return m.terminar()


class MESH_OT_objetos_coifa(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma coifa de parede, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_coifa"
    bl_label = "Coifa"

    icone = 'MOD_FLUID'
    grupos = (
        ("Coifa", ("largura", "profundidade", "aba", "cone", "duto", "inox")),
        ("Posição no ambiente", ("altura", "teto")),
    )

    largura: medida("Largura", 0.6, 0.4, 1.2)
    profundidade: medida("Profundidade", 0.5, 0.3, 0.8)
    aba: medida("Altura da aba", 0.06, 0.02, 0.15)
    cone: medida("Altura do cone", 0.25, 0.05, 0.6)
    duto: medida("Largura do duto", 0.25, 0.1, 0.4)
    altura: medida("Altura da coifa ao chão", 1.6, 0.5, 2.2)
    teto: medida("Altura do teto", 2.6, 1, 4, "Distância do chão até o teto")

    def gerar(self):
        return criar_geometria(self.largura, self.profundidade, self.altura, self.teto,
                               self.aba, self.cone, self.duto)
