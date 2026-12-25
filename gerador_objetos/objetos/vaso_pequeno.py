# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin, sqrt

import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import curva, dar_espessura, faces_da_grade, juntar
from ..rotacao import girar, perfil_recipiente
from .vaso import PETALA, VASO, base_local, criar_arranjo


def criar_tulipa(centro, direcao, raio):
    """Seis pétalas em forma de copo: três por dentro e três por fora."""
    e1, e2 = base_local(direcao)
    abertura = [(0, 0.12), (0.2, 0.62), (0.5, 0.88), (0.8, 0.8), (1, 0.62)]
    largura = [(0, 0.9), (0.4, 1.0), (0.75, 0.75), (1, 0.18)]
    partes = []
    for i in range(6):
        fora = i % 2
        pontos = []
        for linha in range(8):
            t = linha / 7
            r = raio * curva(abertura, t) * (1.0 if fora else 0.86)
            z = raio * (2.3 * t - 0.05 * fora)
            for coluna in range(7):
                u = coluna / 3 - 1
                a = pi / 3 * i + u * 1.0 * curva(largura, t)
                pontos.append(tuple(
                    centro[k] + (e1[k] * cos(a) + e2[k] * sin(a)) * r + direcao[k] * z
                    for k in range(3)))
        partes.append((*dar_espessura(pontos, [raio * 0.04] * len(pontos),
                                      faces_da_grade(8, 7)), PETALA))
    return partes


def criar_geometria(altura, diametro, boca_diam, parede, flores, flores_alt, flor_diam,
                    segmentos):
    bojo = min(diametro / 2, altura * 0.9)
    boca = max(bojo * 0.5, bojo - altura * 0.35, min(boca_diam / 2, bojo))
    gargalo = boca * 0.94
    base = bojo * 0.62
    parede = min(parede, gargalo * 0.2, base * 0.2, altura * 0.05)
    fundo = parede * 1.5
    canto = min(base * 0.15, altura * 0.06)

    contorno = [(0, base), (altura * 0.18, base + (bojo - base) * 0.6), (altura * 0.47, bojo),
                (altura * 0.88, gargalo), (altura, boca)]
    alturas = [canto + (altura - canto) * i / 14 for i in range(1, 14)]
    perfil = perfil_recipiente(lambda z: curva(contorno, z), altura, parede, fundo, canto,
                               alturas)
    partes = [(*girar(perfil, segmentos), VASO)]

    flor_raio = flor_diam / 2
    abrir = min(flores_alt * 0.7, flor_raio * 1.3 * sqrt(flores))
    partes += criar_arranjo(altura, altura * 0.88, gargalo - parede, fundo, flores,
                            flores_alt, abrir, flor_raio, criar_tulipa, folha=2.6)
    return juntar(partes)


class MESH_OT_objetos_vaso_pequeno(ObjetoBase, bpy.types.Operator):
    """Adiciona um vaso pequeno com tulipas na posição do cursor 3D"""
    bl_idname = "mesh.objetos_vaso_pequeno"
    bl_label = "Vaso pequeno de tulipas"

    icone = 'OUTLINER_OB_CURVES'
    grupos = (
        ("Vaso", ("altura", "diametro", "boca_diam", "parede", "segmentos")),
        ("Tulipas", ("flores", "flores_alt", "flor_diam", "cor_petalas")),
    )

    altura: medida("Altura", 0.085, 0.03, 0.25)
    diametro: medida("Diâmetro", 0.1, 0.02, 0.25)
    boca_diam: medida("Diâmetro da boca", 0.068, 0.01, 0.25)
    parede: medida("Espessura da parede", 0.0035, 0.001, 0.01)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta do vaso",
        default=32, min=12, max=128)
    flores: IntProperty(
        name="Quantidade", description="Número de tulipas (0 deixa o vaso vazio)",
        default=7, min=0, max=20)
    flores_alt: medida("Altura das tulipas", 0.1, 0.02, 0.3, "Altura acima da boca do vaso")
    flor_diam: medida("Diâmetro da tulipa", 0.034, 0.008, 0.08)
    cor_petalas: prop_cor((0.9, 0.55, 0.06, 1.0), "Cor das pétalas")
    cor: prop_cor((0.85, 0.83, 0.78, 1.0), "Cor do vaso")

    def gerar(self):
        return criar_geometria(
            self.altura, self.diametro, self.boca_diam, self.parede, self.flores,
            self.flores_alt, self.flor_diam, self.segmentos)

    def materiais(self):
        return [
            criar_material("Vaso", self.cor, rugosidade=0.35),
            criar_material("Caule", (0.1, 0.32, 0.08, 1.0), rugosidade=0.6),
            criar_material("Pétala", self.cor_petalas, rugosidade=0.5),
        ]
