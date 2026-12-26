# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, sin

import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import EIXO_Y, aro_deitado, barra, vasilha
from ..eletro import Montagem
from ..geometria import anel_retangular
from ..rotacao import girar

ARAME, PLASTICO, LOUCA, METAL = range(4)


def criar_geometria(comprimento, largura, altura, pratos, talheres, bandeja):
    m = Montagem()
    mx, my = comprimento / 2, min(largura, comprimento) / 2
    fio = 0.0022
    chao = 0.03  # altura do fundo do cesto
    topo = chao + altura
    abre = min(0.02, my * 0.15)
    canto = min(0.04, my * 0.4)

    if bandeja:
        a, b = mx + abre + 0.012, my + abre + 0.012
        aneis = [(0.05, 0.0), (0.006, 0.0), (0.001, 0.003), (0.0, 0.012), (0.0015, 0.0145),
                 (0.0035, 0.012), (0.005, 0.0055), (0.01, 0.0035), (0.05, 0.0035)]
        m.aneis([anel_retangular(0.0, 0.0, a - r, b - r, canto + 0.03 - r, z) for r, z in aneis],
                PLASTICO)
    # Molduras: a de baixo, a do meio e a de cima, mais grossa.
    for z, k, grosso in ((chao, 0.0, 1.0), (chao + altura * 0.5, 0.5, 1.0), (topo, 1.0, 1.7)):
        aro_deitado(m, anel_retangular(0.0, 0.0, mx + abre * k, my + abre * k, canto + abre * k, z),
                    fio * grosso, ARAME)

    # Arames em U, de um lado ao outro, que também separam os pratos.
    passo = 0.028
    n = max(2, int((2 * mx - 2 * canto) / passo))
    xs = [-mx + canto + (2 * mx - 2 * canto) * i / n for i in range(n + 1)]
    ligado = (1.0, 0.0, 0.0)
    for x in xs:
        barra(m, [(x, -my - abre, topo), (x, -my - abre * 0.5, chao + altura * 0.5), (x, -my, chao),
                  (x, -my * 0.5, chao), (x, 0.0, chao), (x, my * 0.5, chao), (x, my, chao),
                  (x, my + abre * 0.5, chao + altura * 0.5), (x, my + abre, topo)], ligado, fio * 2,
              fio * 2, ARAME, 1, 8)
    for s in (-1, 1):
        for i in range(5):
            y = (my - canto) * (-1 + i / 2)
            barra(m, [(s * mx, y, chao), (s * (mx + abre * 0.5), y, chao + altura * 0.5),
                      (s * (mx + abre), y, topo)], EIXO_Y, fio * 2, fio * 2, ARAME, 2, 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.disco([(0.003, 0.003 if bandeja else 0.0), (0.007, 0.003 if bandeja else 0.0),
                     (0.006, chao + 0.004), (0.003, chao + 0.005)], sx * (mx - canto * 0.3),
                    sy * (my - canto * 0.3), 0.0, PLASTICO, lados=12)

    # Pratos em pé, um em cada vão, um pouco deitados.
    livre = mx - (0.095 if talheres else 0.0)
    vaos = [(a + b) / 2 for a, b in zip(xs, xs[1:]) if b < livre]
    r = min(0.115, my * 0.8)
    perfil = [(r * 0.3, 0.0), (r * 0.6, 0.0), (r * 0.68, 0.002), (r * 0.98, 0.0085), (r, 0.01),
              (r * 0.98, 0.0112), (r * 0.66, 0.0048), (r * 0.56, 0.0028), (r * 0.3, 0.0026)]
    prato = girar(perfil, 40)
    tomba = 0.1
    for x in vaos[:pratos]:
        c, s = cos(tomba), sin(tomba)
        verts = []
        for a, b, h in prato[0]:
            # O prato é virado de lado e tombado em volta do ponto em que toca o fundo.
            u, w = h - 0.01, b + r
            verts.append((x + 0.006 + u * c - w * s, a, chao + fio + w * c + u * s))
        m.partes.append((verts, prato[1], LOUCA))

    if talheres:
        x, y, z = mx - 0.05, -my + 0.055, chao + fio
        alto = max(0.09, altura * 0.95)
        vasilha(m, lambda a: 0.036 + 0.004 * a / alto, alto, 0.002, 0.003, 0.006, z, PLASTICO,
                PLASTICO, 32, x, y)
        for i, (dx, dy, t) in enumerate(((-0.6, -0.5, -0.1), (0.1, -0.7, 0.05), (0.7, 0.0, 0.16),
                                         (-0.3, 0.5, -0.06), (0.4, 0.6, 0.1))):
            x0, y0, ze = x + dx * 0.016, y + dy * 0.034, z + 0.005
            sobe = 0.185 + 0.01 * (i % 3)
            pontos = [(x0, y0 + t * 0.16 * k, ze + sobe * k) for k in (0.0, 0.35, 0.7, 1.0)]
            barra(m, pontos, ligado, ((0, 0.006), (0.5, 0.007), (0.9, 0.017), (1, 0.009)), 0.0022,
                  METAL, 4)
    return m.terminar()


class MESH_OT_objetos_escorredor(ObjetoBase, bpy.types.Operator):
    """Adiciona um escorredor de louça na posição do cursor 3D"""
    bl_idname = "mesh.objetos_escorredor"
    bl_label = "Escorredor de louça"

    icone = 'MOD_WIREFRAME'
    grupos = (("Escorredor", ("comprimento", "largura", "altura", "bandeja")),
              ("Louça", ("pratos", "talheres")))

    comprimento: medida("Comprimento", 0.42, 0.25, 0.7)
    largura: medida("Largura", 0.28, 0.2, 0.45)
    altura: medida("Altura", 0.1, 0.05, 0.2, "Do cesto")
    bandeja: BoolProperty(name="Bandeja", default=True)
    pratos: IntProperty(name="Pratos", description="Limitado pelos vãos do escorredor", default=6,
                        min=0, max=20)
    talheres: BoolProperty(name="Porta-talheres", default=True)
    preto: BoolProperty(name="Arame preto", description="Desligado, o arame é cromado",
                        default=False)
    cor: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor do plástico")
    cor_louca: prop_cor((0.78, 0.77, 0.73, 1.0), "Cor dos pratos")
    acabamento = ("preto", "cor", "cor_louca", "suavizacao")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.comprimento, self.largura, self.altura, self.pratos,
                               self.talheres, self.bandeja)

    def materiais(self):
        metal = criar_material("Metal", (0.65, 0.65, 0.65, 1.0), metalico=1.0, rugosidade=0.18)
        arame = (criar_material("Arame", (0.02, 0.02, 0.022, 1.0), rugosidade=0.4) if self.preto
                 else metal)
        return [arame, criar_material("Plástico", self.cor, rugosidade=0.4),
                criar_material("Louça", self.cor_louca, rugosidade=0.12), metal]
