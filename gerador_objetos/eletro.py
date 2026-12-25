# SPDX-License-Identifier: GPL-3.0-or-later
"""O que os eletrodomésticos têm em comum: materiais e montagem por peças.

Todos têm a frente virada para -Y e o fundo em y = 0, como o gabinete de cozinha."""

from bpy.props import BoolProperty, IntProperty

from .base import ObjetoBase, criar_material, prop_cor
from .geometria import caixa, juntar
from .rotacao import girar

CORPO, PRETO, VIDRO, METAL, LUZ = range(5)


class Montagem:
    """Junta as peças de um aparelho."""

    def __init__(self):
        self.partes = []

    def caixa(self, minimo, maximo, material, canto=0.002):
        self.partes.append((*caixa(minimo, maximo, canto), material))

    def disco(self, perfil, x, y, z, material, de_frente=False, lados=20):
        """Peça redonda de perfil (raio, altura), em pé ou virada para a frente."""
        verts, faces = girar(perfil, lados)
        if de_frente:
            verts = [(x + a, y - h, z + b) for a, b, h in verts]
        else:
            verts = [(x + a, y + b, z + h) for a, b, h in verts]
        self.partes.append((verts, faces, material))

    def botao(self, x, y, z, raio, altura, material=METAL):
        """Botão giratório saindo da frente do aparelho."""
        self.disco([(raio * 0.5, -0.002), (raio * 1.15, -0.002), (raio * 1.15, altura * 0.15),
                    (raio, altura * 0.25), (raio * 0.92, altura * 0.95), (raio * 0.85, altura),
                    (raio * 0.4, altura)], x, y, z, material, de_frente=True)

    def puxador(self, x, y, z, tamanho, vertical, grossura=0.016, afastar=0.04):
        """Barra presa por dois apoios, centrada em (x, z) na face da frente y."""
        g, meio = grossura / 2, tamanho / 2
        y0, y1 = y - afastar - g, y - afastar + g
        if vertical:
            self.caixa((x - g, y0, z - meio), (x + g, y1, z + meio), METAL, g * 0.6)
        else:
            self.caixa((x - meio, y0, z - g), (x + meio, y1, z + g), METAL, g * 0.6)
        for s in (-1, 1):
            px, pz = (x, z + s * meio * 0.82) if vertical else (x + s * meio * 0.82, z)
            self.caixa((px - g * 0.7, y1 - g * 0.5, pz - g * 0.7),
                       (px + g * 0.7, y + 0.002, pz + g * 0.7), METAL, g * 0.2)

    def terminar(self):
        return juntar(self.partes)


class Eletrodomestico(ObjetoBase):
    """Base dos operadores de eletrodomésticos."""
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)
    inox: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=True)
    cor: prop_cor((0.5, 0.51, 0.52, 1.0))

    def materiais(self):
        return [
            criar_material("Corpo", self.cor, metalico=1.0 if self.inox else 0.0,
                           rugosidade=0.32 if self.inox else 0.25),
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.45),
            criar_material("Vidro escuro", (0.008, 0.008, 0.01, 1.0), rugosidade=0.04),
            criar_material("Metal", (0.62, 0.62, 0.62, 1.0), metalico=1.0, rugosidade=0.22),
            criar_material("Luz do painel", (0.35, 0.8, 1.0, 1.0), emissao=2.0),
        ]
