# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin, sqrt

import bpy
from bpy.props import IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import curva, dar_espessura, faces_da_grade, juntar, tubo
from ..rotacao import girar, perfil_recipiente

VASO, CAULE, PETALA, MIOLO = range(4)
PETALAS = 10
ANGULO_AUREO = pi * (3 - sqrt(5))  # espalha as flores sem repetir direções


def base_local(direcao):
    """Dois eixos perpendiculares à direção dada (e entre si)."""
    x, y, z = direcao
    tam = sqrt(x * x + z * z)
    e1 = (z / tam, 0.0, -x / tam)
    e2 = (y * e1[2] - z * e1[1], z * e1[0] - x * e1[2], x * e1[1] - y * e1[0])
    return e1, e2


def criar_folha(origem, eixo, lado, cima, comprimento, largura, curvar, espessura):
    """Pétala ou folha: chapa fina que sai da origem na direção do eixo."""
    contorno = [(0, 0.3), (0.3, 0.75), (0.65, 1), (0.9, 0.7), (1, 0.35)]
    pontos = []
    for i in range(7):
        t = i / 6
        meia = largura / 2 * curva(contorno, t)
        for u in (-1, -0.5, 0, 0.5, 1):
            sobe = curvar * comprimento * t * t + 0.12 * largura * u * u
            pontos.append(tuple(
                origem[k] + eixo[k] * comprimento * t + lado[k] * meia * u + cima[k] * sobe
                for k in range(3)))
    return dar_espessura(pontos, [espessura] * len(pontos), faces_da_grade(7, 5))


def criar_flor(centro, direcao, raio):
    e1, e2 = base_local(direcao)
    partes = []
    for i in range(PETALAS):
        a = 2 * pi * i / PETALAS
        eixo = tuple(cos(a) * e1[k] + sin(a) * e2[k] for k in range(3))
        lado = tuple(-sin(a) * e1[k] + cos(a) * e2[k] for k in range(3))
        # Pétalas vizinhas ficam em alturas diferentes, para não se atravessarem.
        nivel = raio * 0.05 * (i % 2)
        origem = tuple(centro[k] + eixo[k] * raio * 0.12 + direcao[k] * nivel
                       for k in range(3))
        partes.append((*criar_folha(origem, eixo, lado, direcao, raio * 0.88, raio * 0.5,
                                    0.22, raio * 0.025), PETALA))

    miolo, faces = girar([(raio * r, raio * z) for r, z in (
        (0.1, -0.06), (0.24, -0.02), (0.29, 0.07), (0.22, 0.16), (0.08, 0.19))], 12)
    verts = [tuple(centro[k] + e1[k] * x + e2[k] * y + direcao[k] * z for k in range(3))
             for x, y, z in miolo]
    partes.append((verts, faces, MIOLO))
    return partes


def criar_arranjo(altura, gargalo_z, gargalo, fundo, flores, flores_alt, abrir, flor_raio,
                  criar, folha=1.5):
    """Caules, folhas e flores saindo de um vaso. gargalo é o raio livre por dentro, em
    gargalo_z, e criar(centro, direção, raio) monta cada flor."""
    caule = min(flor_raio * 0.07, gargalo * 0.12)
    passa = gargalo - caule * 2  # espaço livre para os caules no gargalo
    partes = []
    for i in range(flores):
        # A primeira flor fica no meio e as outras em volta, um pouco mais baixas.
        longe = sqrt(i / (flores - 1)) if flores > 1 else 0.0
        a = i * ANGULO_AUREO
        dx, dy = cos(a), sin(a)
        topo = altura + flores_alt * (1 - 0.4 * longe)
        inicio = fundo + caule
        desvio = [(inicio, 0), (gargalo_z, passa * 0.6 * longe),
                  (altura, passa * 0.85 * longe), (topo, abrir * longe)]

        def ponto(z):
            # Depois da boca, o caule abre em curva para o lado.
            d = curva(desvio, z)
            if z > altura:
                t = (z - altura) / (topo - altura)
                d = desvio[2][1] + (desvio[3][1] - desvio[2][1]) * t ** 1.6
            return dx * d, dy * d, z

        zs = [inicio + (altura - inicio) * k / 6 for k in range(6)]
        zs += [altura + (topo - altura) * k / 8 for k in range(9)]
        centros = [ponto(z) for z in zs]
        partes.append((*tubo(centros, [caule] * len(centros), 6), CAULE))

        p, q = centros[-2], centros[-1]
        tam = sqrt(sum((q[k] - p[k]) ** 2 for k in range(3)))
        direcao = tuple((q[k] - p[k]) / tam for k in range(3))
        partes += criar(q, direcao, flor_raio)

        # Uma folha no caule, para o lado de fora.
        b = a + 0.9
        eixo = (cos(b) * 0.8, sin(b) * 0.8, 0.6)
        cima = (-cos(b) * 0.6, -sin(b) * 0.6, 0.8)
        partes.append((*criar_folha(
            ponto(altura + (topo - altura) * 0.35), eixo, (-sin(b), cos(b), 0.0), cima,
            flor_raio * folha, flor_raio * 0.5, -0.25, flor_raio * 0.025), CAULE))
    return partes


def criar_geometria(altura, bojo_diam, gargalo_diam, boca_diam, parede, flores,
                    flores_alt, flor_diam, segmentos):
    bojo = min(bojo_diam / 2, altura * 0.6)
    gargalo = max(bojo * 0.25, bojo - altura * 0.3, min(gargalo_diam / 2, bojo))
    boca = max(gargalo, min(boca_diam / 2, gargalo + altura * 0.08))
    base = bojo * 0.65
    menor = min(gargalo, base)
    parede = min(parede, menor * 0.2, altura * 0.04)
    fundo = parede * 1.5
    canto = min(menor * 0.15, altura * 0.05)

    contorno = [(0, base), (altura * 0.4, bojo), (altura * 0.82, gargalo), (altura, boca)]
    alturas = [canto + (altura - canto) * i / 14 for i in range(1, 14)]
    perfil = perfil_recipiente(lambda z: curva(contorno, z), altura, parede, fundo, canto,
                               alturas)
    partes = [(*girar(perfil, segmentos), VASO)]

    flor_raio = flor_diam / 2
    abrir = min(flores_alt * 0.65, flor_raio * 1.1 * sqrt(flores))
    partes += criar_arranjo(altura, altura * 0.82, gargalo - parede, fundo, flores,
                            flores_alt, abrir, flor_raio, criar_flor)
    return juntar(partes)


class MESH_OT_objetos_vaso(ObjetoBase, bpy.types.Operator):
    """Adiciona um vaso de flores na posição do cursor 3D"""
    bl_idname = "mesh.objetos_vaso"
    bl_label = "Vaso de flores"

    icone = 'OUTLINER_OB_CURVES'
    grupos = (
        ("Vaso", ("altura", "bojo_diam", "gargalo_diam", "boca_diam", "parede",
                  "segmentos")),
        ("Flores", ("flores", "flores_alt", "flor_diam", "cor_petalas")),
    )

    altura: medida("Altura", 0.2, 0.05, 0.5)
    bojo_diam: medida("Diâmetro do corpo", 0.115, 0.03, 0.3)
    gargalo_diam: medida("Diâmetro do gargalo", 0.055, 0.01, 0.3)
    boca_diam: medida("Diâmetro da boca", 0.075, 0.01, 0.3)
    parede: medida("Espessura da parede", 0.004, 0.001, 0.015)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta do vaso",
        default=40, min=12, max=128)
    flores: IntProperty(
        name="Quantidade", description="Número de flores (0 deixa o vaso vazio)",
        default=7, min=0, max=20)
    flores_alt: medida("Altura das flores", 0.19, 0.03, 0.5, "Altura acima da boca do vaso")
    flor_diam: medida("Diâmetro da flor", 0.075, 0.01, 0.2)
    cor_petalas: prop_cor((0.85, 0.22, 0.38, 1.0), "Cor das pétalas")
    cor: prop_cor((0.12, 0.3, 0.42, 1.0), "Cor do vaso")

    def gerar(self):
        return criar_geometria(
            self.altura, self.bojo_diam, self.gargalo_diam, self.boca_diam, self.parede,
            self.flores, self.flores_alt, self.flor_diam, self.segmentos)

    def materiais(self):
        return [
            criar_material("Vaso", self.cor),
            criar_material("Caule", (0.08, 0.28, 0.06, 1.0), rugosidade=0.6),
            criar_material("Pétala", self.cor_petalas, rugosidade=0.6),
            criar_material("Miolo", (0.8, 0.5, 0.05, 1.0), rugosidade=0.8),
        ]
