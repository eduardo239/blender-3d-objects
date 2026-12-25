# SPDX-License-Identifier: GPL-3.0-or-later
from math import pi, sin, sqrt

import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import dar_espessura, faces_da_grade
from ..rotacao import girar

TECIDO, BORDA = range(2)


def baixar(verts, topo):
    """Desce o objeto para que o topo dele fique em Z = 0."""
    return [(x, y, z - topo) for x, y, z in verts]


def criar_redondo(diametro, espessura, borda, aneis, segmentos):
    raio = diametro / 2
    borda = min(borda, raio * 0.4)
    dentro = raio - borda
    passo = dentro / (aneis + 0.5)
    espessura = min(espessura, borda * 0.8, raio * 0.2)
    sulco = min(espessura * 0.45, passo * 0.4)  # fundura entre um anel e outro

    canto = espessura * 0.3
    perfil = [(passo * 0.5, 0.0), (dentro, 0.0), (raio - canto, 0.0), (raio, canto),
              (raio, espessura - canto), (raio - canto, espessura),
              (dentro + min(canto, borda * 0.2), espessura)]
    # Em cima, de fora para dentro: sulco e crista de cada anel.
    for i in range(aneis, 0, -1):
        perfil.append((passo * (i + 0.5), espessura - sulco))
        perfil.append((passo * i, espessura))
    perfil.append((passo * 0.5, espessura - sulco))

    verts, faces = girar(perfil, segmentos)
    # As faixas 1 a 6 do perfil formam a borda; as duas últimas faces são as tampas.
    indices = [BORDA if 1 <= i // segmentos <= 6 else TECIDO for i in range(len(faces) - 2)]
    return verts, faces, indices + [TECIDO, TECIDO], espessura


def arredondar_canto(x, y, meio_x, meio_y, raio):
    """Leva um ponto do canto reto para o canto redondo, sem mexer no resto."""
    a = (abs(x) - (meio_x - raio)) / raio
    b = (abs(y) - (meio_y - raio)) / raio
    if a <= 0 or b <= 0:
        return x, y
    novo_x = meio_x - raio + raio * a * sqrt(1 - b * b / 2)
    novo_y = meio_y - raio + raio * b * sqrt(1 - a * a / 2)
    return (novo_x if x > 0 else -novo_x), (novo_y if y > 0 else -novo_y)


def criar_retangular(largura, profundidade, espessura, borda, canto, ripas):
    meio_x, meio_y = largura / 2, profundidade / 2
    menor = min(meio_x, meio_y)
    borda = min(borda, menor * 0.4)
    canto = max(menor * 0.02, min(canto, menor * 0.9, borda * 3))
    dentro_x, dentro_y = meio_x - borda, meio_y - borda
    passo = 2 * dentro_y / ripas
    espessura = min(espessura, borda * 0.8, menor * 0.2)
    sulco = min(espessura * 0.45, passo * 0.4)  # fundura entre uma ripa e outra

    colunas = 16
    xs = [-meio_x, -meio_x + borda / 2]
    # Mais linhas perto das pontas, onde ficam os cantos redondos.
    xs += [dentro_x * sin(pi / 2 * (2 * i / colunas - 1)) for i in range(colunas + 1)]
    xs += [meio_x - borda / 2, meio_x]
    ys = [-meio_y, -meio_y + borda / 2]
    ys += [-dentro_y + passo * i / 2 for i in range(2 * ripas + 1)]
    ys += [meio_y - borda / 2, meio_y]

    def na_borda(i, j):
        return i < 2 or i >= len(ys) - 3 or j < 2 or j >= len(xs) - 3

    pontos, espessuras = [], []
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            no_tecido = 2 <= i <= len(ys) - 3 and 2 <= j <= len(xs) - 3
            e = espessura - sulco if no_tecido and i % 2 == 0 else espessura
            px, py = arredondar_canto(x, y, meio_x, meio_y, canto)
            pontos.append((px, py, e / 2))
            espessuras.append(e)

    verts, faces = dar_espessura(pontos, espessuras, faces_da_grade(len(ys), len(xs)))
    piso = min(z for _, _, z in verts)
    verts = [(x, y, z - piso) for x, y, z in verts]

    # A ordem das faces é: em cima, embaixo e, por fim, a lateral.
    lado = [BORDA if na_borda(i, j) else TECIDO
            for i in range(len(ys) - 1) for j in range(len(xs) - 1)]
    indices = lado * 2
    indices += [BORDA] * (len(faces) - len(indices))
    return verts, faces, indices, espessura


class JogoAmericano(ObjetoBase):
    """O que os dois formatos têm em comum."""
    icone = 'MESH_PLANE'

    espessura: medida("Espessura", 0.004, 0.0005, 0.015)
    borda: medida("Largura da borda", 0.012, 0.003, 0.05)
    sob_prato: BoolProperty(
        name="Topo na altura do prato",
        description="Desce o jogo americano até o topo ficar na altura do cursor, para "
                    "encaixar embaixo de um prato já criado ali",
        default=False)
    cor: prop_cor((0.55, 0.38, 0.2, 1.0))
    cor_borda: prop_cor((0.16, 0.08, 0.04, 1.0), "Cor da borda")

    def formato(self):
        """Devolve (vértices, faces, materiais das faces, altura do topo)."""
        raise NotImplementedError

    def gerar(self):
        verts, faces, indices, topo = self.formato()
        if self.sob_prato:
            verts = baixar(verts, topo)
        return verts, faces, indices

    def materiais(self):
        return [criar_material("Tecido", self.cor, rugosidade=0.85),
                criar_material("Borda", self.cor_borda, rugosidade=0.8)]


class MESH_OT_objetos_jogo_redondo(JogoAmericano, bpy.types.Operator):
    """Adiciona um jogo americano redondo na posição do cursor 3D"""
    bl_idname = "mesh.objetos_jogo_redondo"
    bl_label = "Jogo americano redondo"

    icone = 'MESH_CIRCLE'
    grupos = (
        ("Jogo americano", ("diametro", "espessura", "borda", "aneis", "segmentos",
                            "cor_borda", "sob_prato")),
    )

    diametro: medida("Diâmetro", 0.36, 0.05, 0.6)
    aneis: IntProperty(
        name="Anéis", description="Quantidade de anéis em relevo", default=18, min=1, max=60)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta do jogo americano",
        default=48, min=12, max=128)

    def formato(self):
        return criar_redondo(
            self.diametro, self.espessura, self.borda, self.aneis, self.segmentos)


class MESH_OT_objetos_jogo_retangular(JogoAmericano, bpy.types.Operator):
    """Adiciona um jogo americano retangular na posição do cursor 3D"""
    bl_idname = "mesh.objetos_jogo_retangular"
    bl_label = "Jogo americano retangular"

    grupos = (
        ("Jogo americano", ("largura", "profundidade", "espessura", "borda", "canto",
                            "ripas", "cor_borda", "sob_prato")),
    )

    largura: medida("Largura", 0.46, 0.05, 0.8)
    profundidade: medida("Profundidade", 0.32, 0.05, 0.6)
    canto: medida("Canto arredondado", 0.02, 0, 0.1)
    ripas: IntProperty(
        name="Ripas", description="Quantidade de faixas em relevo", default=36, min=1, max=100)

    def formato(self):
        return criar_retangular(
            self.largura, self.profundidade, self.espessura, self.borda, self.canto,
            self.ripas)
