# SPDX-License-Identifier: GPL-3.0-or-later
from math import asin, cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import EIXO_Z, barra, rosca, vasilha
from ..eletro import Montagem

LOUCA, METAL, MACA, LARANJA, LIMAO, BANANA, CABINHO = range(7)


def criar_fruta(m, tipo, x, y, z, r, giro):
    """Fruta redonda com o centro em (x, y, z)."""
    if tipo == MACA:
        perfil = ((0.1, -0.82), (0.3, -0.9), (0.6, -0.8), (0.88, -0.4), (1.0, 0.1), (0.94, 0.5),
                  (0.7, 0.82), (0.4, 0.9), (0.2, 0.78), (0.07, 0.62))
    elif tipo == LARANJA:
        perfil = ((0.1, -0.97), (0.38, -0.92), (0.7, -0.7), (0.93, -0.35), (1.0, 0.0), (0.93, 0.35),
                  (0.7, 0.7), (0.38, 0.92), (0.12, 0.96), (0.06, 0.94))
    else:
        perfil = ((0.08, -1.0), (0.2, -0.95), (0.55, -0.75), (0.85, -0.4), (0.92, 0.0), (0.85, 0.4),
                  (0.55, 0.75), (0.2, 0.95), (0.12, 1.02), (0.05, 1.04))
    m.disco([(a * r, b * r) for a, b in perfil], x, y, z, tipo, lados=24)
    if tipo == MACA:
        c, s = cos(giro) * r * 0.16, sin(giro) * r * 0.16
        lado = (-sin(giro), cos(giro), 0.0)
        barra(m, [(x, y, z + r * 0.58), (x + c * 0.4, y + s * 0.4, z + r * 0.85),
                  (x + c, y + s, z + r * 1.12)], lado, r * 0.07, r * 0.07, CABINHO, 2, 8)


def criar_banana(m, raio, inicio, z, tamanho, grossura):
    """Banana deitada, em arco em volta do centro."""
    abre = tamanho / raio
    pontos = [(raio * cos(inicio + abre * t), raio * sin(inicio + abre * t), z)
              for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    g = grossura
    tabela = ((0, g * 0.3), (0.05, g * 0.42), (0.2, g * 0.9), (0.45, g), (0.7, g * 0.93),
              (0.88, g * 0.5), (0.95, g * 0.27), (1, g * 0.25))
    barra(m, pontos, EIXO_Z, tabela, tabela, BANANA, 4)
    for t, k in ((-0.01, 0.24), (1.0, 0.2)):
        a, b = inicio + abre * t, inicio + abre * (t + 0.018)
        meio = (a + b) / 2
        barra(m, [(raio * cos(q), raio * sin(q), z) for q in (a, meio, b)], EIXO_Z, g * k, g * k,
              CABINHO, 1, 8)


class Pilha:
    """Deixa frutas redondas pousarem em uma vasilha e umas sobre as outras."""

    def __init__(self, m, raio, altura, parede, fundo, base):
        self.m, self.base, self.frutas = m, base, []
        self.parede = [(raio(altura * k / 60) - parede, altura * k / 60) for k in range(61)
                       if altura * k / 60 >= fundo]
        self.fundo = fundo

    def pousar(self, tipo, x, y, r):
        q = (x * x + y * y) ** 0.5
        z = self.fundo + r
        for a, h in self.parede:
            if abs(a - q) < r:
                z = max(z, h + (r * r - (a - q) ** 2) ** 0.5)
        for x1, y1, z1, r1 in self.frutas:
            d = (x - x1) ** 2 + (y - y1) ** 2
            if d < (r + r1) ** 2:
                z = max(z, z1 + ((r + r1) ** 2 - d) ** 0.5)
        self.frutas.append((x, y, z, r))
        criar_fruta(self.m, tipo, x, y, self.base + z, r, 2.4 * len(self.frutas))

    def roda(self, tipos, quantas, raio, r, inicio=0.0):
        for i in range(quantas):
            a = inicio + 2 * pi * i / quantas
            self.pousar(tipos[i % len(tipos)], raio * cos(a), raio * sin(a), r)


def quantas_cabem(raio, r):
    """Quantas frutas de raio r cabem em roda."""
    return int(pi / asin(min(1.0, r * 1.02 / raio))) if raio > r else 1


def criar_tigela(m, r, h, frutas):
    parede = min(0.005, r * 0.05)
    pe = h * 0.14
    m.disco([(r * 0.2, 0.0), (r * 0.42, 0.0), (r * 0.43, pe * 0.2), (r * 0.36, pe),
             (r * 0.34, pe * 1.35), (r * 0.2, pe * 1.35)], 0.0, 0.0, 0.0, LOUCA, lados=40)
    alto = h - pe

    def raio(z):
        return r * (0.42 + 0.58 * (1 - (1 - min(1.0, z / alto)) ** 1.8) ** 0.8)

    vasilha(m, raio, alto, parede, parede * 1.4, min(r * 0.12, alto * 0.2), pe, LOUCA, LOUCA, 48)
    if frutas:
        a = min(0.037, r * 0.25)
        pilha = Pilha(m, raio, alto, parede, parede * 1.4, pe)
        pilha.pousar(LARANJA, 0.0, 0.0, a)
        n = max(3, quantas_cabem(r * 0.55, a))
        pilha.roda((MACA, LARANJA, MACA), n, max(r * 0.55, a * 2.05), a)
        pilha.roda((LARANJA, MACA, LIMAO), 3, a * 1.25, a * 0.97, 0.5)
        pilha.pousar(MACA, 0.0, 0.0, a * 0.95)


def criar_andares(m, r, h, andares, frutas):
    parede = min(0.004, r * 0.04)
    haste = max(0.004, r * 0.03)
    fundo_h = min(0.035, r * 0.26)
    # Três pés, a haste do meio e a argola.
    for i in range(3):
        a = 2 * pi * i / 3 + pi / 2
        m.disco([(0.003, 0.0), (0.008, 0.0), (0.009, 0.013), (0.003, 0.014)], r * 0.6 * cos(a),
                r * 0.6 * sin(a), 0.0, METAL, lados=16)
    topo = h - r * 0.3
    m.disco([(haste * 0.4, 0.01), (haste, 0.01), (haste, topo * 0.3), (haste, topo * 0.7),
             (haste, topo), (haste * 0.4, topo + haste * 0.4)], 0.0, 0.0, 0.0, METAL, lados=16)
    q = r * 0.15
    argola = Montagem()
    rosca(argola, q, haste * 0.65, 0.0, 0.0, 0.0, METAL, 32)
    verts, faces, _ = argola.partes[0]
    m.partes.append(([(x, -z, topo + q + y) for x, y, z in verts], faces, METAL))

    for i in range(andares):
        s = 1 - 0.2 * i
        ra = r * s
        z = 0.012 + (topo - 0.012 - fundo_h) * i / andares * 1.12

        def raio(a, ra=ra):
            return ra * (0.84 + 0.16 * (min(1.0, a / fundo_h)) ** 1.4)

        fundo = parede * 1.3
        vasilha(m, raio, fundo_h, parede, fundo, fundo_h * 0.3, z, LOUCA, LOUCA, 48)
        m.disco([(haste * 0.5, z + fundo * 0.6), (haste * 2.4, z + fundo * 0.6),
                 (haste * 2.2, z + fundo + haste), (haste * 0.5, z + fundo + haste * 1.4)], 0.0,
                 0.0,
                0.0, METAL, lados=20)
        if not frutas:
            continue
        if i == andares - 1:
            # Bananas no andar de cima, em volta da haste.
            g = min(0.034, ra * 0.3)
            meio = ra * 0.56
            for k in range(3):
                criar_banana(m, meio, 2 * pi * k / 3, z + fundo + g * 0.5, meio * 1.75, g)
        else:
            a = min(0.036, ra * 0.26)
            pilha = Pilha(m, raio, fundo_h, parede, fundo, z)
            meio = ra * 0.62
            tipos = (MACA, LARANJA) if i == 0 else (LIMAO, LARANJA)
            pilha.roda(tipos, quantas_cabem(meio, a), meio, a)


def criar_geometria(tipo, diametro, altura, andares, frutas):
    m = Montagem()
    r = diametro / 2
    if tipo == 'TIGELA':
        criar_tigela(m, r, min(altura * 0.32, r * 1.1), frutas)
    else:
        criar_andares(m, r, altura, andares, frutas)
    return m.terminar()


class MESH_OT_objetos_fruteira(ObjetoBase, bpy.types.Operator):
    """Adiciona uma fruteira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_fruteira"
    bl_label = "Fruteira"

    icone = 'OUTLINER_OB_META'

    tipo: EnumProperty(name="Tipo", items=(
        ('TIGELA', "Tigela", "Com pé baixo"), ('ANDARES', "De andares", "Pratos em uma haste")))
    diametro: medida("Diâmetro", 0.3, 0.16, 0.45)
    altura: medida("Altura", 0.36, 0.25, 0.6, "Dos andares; a tigela segue a proporção")
    andares: IntProperty(name="Andares", default=2, min=2, max=3)
    frutas: BoolProperty(name="Frutas", default=True)
    cor: prop_cor((0.75, 0.73, 0.68, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        andares = ("andares",) if self.tipo == 'ANDARES' else ()
        return (("Fruteira", ("tipo", "diametro", "altura", *andares, "frutas")),)

    def gerar(self):
        return criar_geometria(self.tipo, self.diametro, self.altura, self.andares, self.frutas)

    def materiais(self):
        return [
            criar_material("Louça", self.cor, rugosidade=0.18),
            criar_material("Metal", (0.6, 0.42, 0.2, 1.0), metalico=1.0, rugosidade=0.25),
            criar_material("Maçã", (0.5, 0.025, 0.02, 1.0), rugosidade=0.25),
            criar_material("Laranja", (0.85, 0.27, 0.02, 1.0), rugosidade=0.45),
            criar_material("Limão", (0.2, 0.38, 0.03, 1.0), rugosidade=0.35),
            criar_material("Banana", (0.85, 0.55, 0.05, 1.0), rugosidade=0.45),
            criar_material("Cabinho", (0.09, 0.05, 0.02, 1.0), rugosidade=0.8),
        ]
