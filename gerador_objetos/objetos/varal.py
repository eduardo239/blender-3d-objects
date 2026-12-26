# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..pecas import corda, pano, sobre_barra

ARAME, PLASTICO, ROUPA = range(3)
CORES = ((0.7, 0.7, 0.68, 1.0), (0.12, 0.2, 0.34, 1.0), (0.5, 0.16, 0.12, 1.0),
         (0.62, 0.5, 0.3, 1.0))


def estender(m, lugares, w, chao, roupas):
    """Pendura peças nas varas dadas por (y, z). chao é o limite de baixo."""
    # Cada peça tem uma vara, uma posição, uma largura e um caimento.
    pecas = ((0.0, -0.45, 0.62, 0.62), (0.99, 0.12, 0.7, 0.5), (0.5, -0.1, 0.45, 0.42),
             (0.25, 0.48, 0.4, 0.55), (0.75, -0.55, 0.36, 0.35), (0.12, 0.5, 0.35, 0.3))
    usadas = set()
    for i, (onde, x, largo, cai) in enumerate(pecas[:roupas]):
        k = min(len(lugares) - 1, int(onde * len(lugares)))
        while k in usadas and k < len(lugares) - 1:
            k += 1
        if k in usadas:
            continue
        usadas.add(k)
        y, z = lugares[k]
        meio = largo * w / 2
        x = max(-w + meio + 0.03, min(w - meio - 0.03, x * w))
        cai = min(cai, z - chao)
        pano(m, x - meio, x + meio, sobre_barra(y, z, 0.0075, cai, cai * 0.88), 0.005,
             ROUPA + i % len(CORES), 0.003, semente=0.37 * i)


def criar_de_chao(m, comprimento, largura, altura, abas, roupas):
    w, d, h = comprimento / 2, largura / 2, altura
    f = 0.009
    # Pernas em X, com o eixo no meio e uma barra no pé e no topo de cada par.
    for s in (-1, 1):
        x = w - (0.0 if s > 0 else 0.024)
        for t in (-1, 1):
            corda(m, [(t * x, -s * d, 0.012), (t * x, 0.0, h / 2), (t * x, s * d, h)], f, ARAME, 10)
            corda(m, [(t * (x - 0.02), -s * d, 0.012), (t * x, -s * d, 0.012),
                      (t * (x + 0.02), -s * d, 0.012)], 0.013, PLASTICO, 10)
        corda(m, [(-x, -s * d, 0.03), (0.0, -s * d, 0.03), (x, -s * d, 0.03)], f * 0.8, ARAME, 10)
        corda(m, [(-w, s * d, h), (0.0, s * d, h), (w, s * d, h)], f, ARAME, 10)
    for t in (-1, 1):
        corda(m, [(t * (w - 0.034), 0.0, h / 2), (t * (w - 0.012), 0.0, h / 2),
                  (t * (w + 0.012), 0.0, h / 2)], 0.012, PLASTICO, 12)
        corda(m, [(t * w, -d, h), (t * w, 0.0, h), (t * w, d, h)], f, ARAME, 10)
    n = max(3, round(2 * d / 0.09))
    varas = [(-d + 2 * d * i / n, h) for i in range(1, n)]
    if abas:
        # As abas sobem um pouco para fora.
        for s in (-1, 1):
            y1, z1 = s * (d + 0.42), h + 0.16
            for t in (-1, 1):
                x = t * (w - 0.03)
                corda(m, [(x, s * d, h), (x, (s * d + y1) / 2, (h + z1) / 2), (x, y1, z1)],
                      f * 0.85, ARAME, 10)
                corda(m, [(t * (w - 0.01), s * (d + 0.02), h * 0.72),
                          (t * (w - 0.015), s * (d + 0.1),
                                                                    h * 0.86),
                          (x, s * (d + 0.2), h + 0.075)], f * 0.6, ARAME, 8)
            corda(m, [(-w + 0.03, y1, z1), (0.0, y1, z1), (w - 0.03, y1, z1)], f * 0.85, ARAME, 10)
            varas += [(s * (d + 0.42 * k / 5), h + 0.16 * k / 5) for k in range(1, 5)]
    varas.sort()
    for y, z in varas:
        corda(m, [(-w + 0.004, y, z), (0.0, y, z), (w - 0.004, y, z)], 0.0035, ARAME, 8)
    estender(m, varas, w, 0.12, roupas)


def criar_de_teto(m, comprimento, largura, teto, descida, roupas):
    w, d = comprimento / 2, largura / 2
    z = teto - descida
    for s in (-1, 1):
        x = s * w * 0.82
        # Suporte no teto, cordinhas e a barra que segura as varas.
        m.caixa((x - 0.018, -d * 0.7, teto - 0.022), (x + 0.018, d * 0.7, teto), PLASTICO, 0.004)
        for t in (-1, 1):
            corda(m, [(x, t * d * 0.6, teto - 0.018), (x, t * d * 0.6, teto - descida / 2),
                      (x, t * d * 0.6, z + 0.01)], 0.002, PLASTICO, 6)
        m.caixa((x - 0.011, -d, z - 0.014), (x + 0.011, d, z + 0.014), PLASTICO, 0.003)
    n = max(3, round(2 * d / 0.09))
    varas = [(-d * 0.93 + 1.86 * d * i / n, z) for i in range(n + 1)]
    for y, _ in varas:
        corda(m, [(-w, y, z), (0.0, y, z), (w, y, z)], 0.0055, ARAME, 10)
    estender(m, varas, w * 0.8, z - 0.9, roupas)


class MESH_OT_objetos_varal(ObjetoBase, bpy.types.Operator):
    """Adiciona um varal na posição do cursor 3D, que marca o chão"""
    bl_idname = "mesh.objetos_varal"
    bl_label = "Varal"

    icone = 'MOD_CLOTH'

    tipo: EnumProperty(name="Tipo", items=(
        ('CHAO', "De chão", "Dobrável, com abas"), ('TETO', "De teto", "Pendurado por cordinhas")))
    comprimento: medida("Comprimento", 1.05, 0.6, 1.8)
    largura: medida("Largura", 0.56, 0.35, 0.8)
    altura: medida("Altura", 0.92, 0.6, 1.2)
    teto: medida("Altura do teto", 2.6, 1.8, 5, "Distância do chão até o teto")
    descida: medida("Distância do teto", 0.55, 0.15, 1.2)
    abas: BoolProperty(name="Abas", default=True)
    roupas: IntProperty(name="Roupas", default=4, min=0, max=6)
    cor: prop_cor((0.75, 0.75, 0.75, 1.0), "Cor das varas")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        partes = ("altura", "abas") if self.tipo == 'CHAO' else ("teto", "descida")
        return (("Varal", ("tipo", "comprimento", "largura", *partes, "roupas")),)

    def gerar(self):
        m = Montagem()
        if self.tipo == 'CHAO':
            criar_de_chao(m, self.comprimento, self.largura, self.altura, self.abas, self.roupas)
        else:
            criar_de_teto(m, self.comprimento, self.largura, self.teto, self.descida, self.roupas)
        return m.terminar()

    def materiais(self):
        return [criar_material("Varas", self.cor, metalico=0.4, rugosidade=0.3),
                criar_material("Plástico", (0.3, 0.32, 0.34, 1.0), rugosidade=0.45),
                *(criar_tecido("Roupa", cor, 700.0) for cor in CORES)]
