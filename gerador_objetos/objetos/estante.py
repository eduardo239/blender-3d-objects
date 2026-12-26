# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, radians, sin
from random import Random

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from .. import livros
from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, METAL, LOUCA_A, LOUCA_B, LIVROS = range(7)


def criar_enfeite(m, qual, x, y, z, espaco, alto):
    """Vaso, esfera ou caixinha, no tamanho que couber."""
    if qual == 0:
        r = min(0.055, espaco * 0.4, alto * 0.24)
        perfil = [(0.3, 0.0), (0.6, 0.0), (0.66, 0.08), (0.95, 0.75), (1.0, 1.25), (0.8, 1.9),
                  (0.42, 2.4), (0.36, 2.75), (0.46, 3.05), (0.4, 3.08), (0.28, 2.75), (0.1, 2.6)]
        m.disco([(r * a, r * b) for a, b in perfil], x, y, z, LOUCA_A, lados=28)
    elif qual == 1:
        r = min(0.05, espaco * 0.4, alto * 0.3)
        m.disco([(r * 0.3, 0.0), (r * 0.55, 0.0), (r * 0.55, r * 0.2), (r * 0.3, r * 0.22)], x, y,
                z, METAL, lados=24)
        m.disco([(r * cos(a), r * 1.12 + r * sin(a))
                 for a in (radians(g) for g in range(-80, 81, 20))], x, y, z, LOUCA_B, lados=28)
    else:
        a = min(0.075, espaco * 0.42)
        h = min(0.09, alto * 0.45)
        m.caixa((x - a, y - 0.06, z), (x + a, y + 0.06, z + h * 0.72), LOUCA_B, 0.004)
        m.caixa((x - a - 0.002, y - 0.062, z + h * 0.7), (x + a + 0.002, y + 0.062, z + h), LOUCA_B,
                0.004)


def encher(m, sorte, x0, x1, frente, fundo, z, livre, cheio, enfeites):
    """Põe livros e enfeites em uma prateleira, da esquerda para a direita."""
    x, fim = x0 + 0.004, x1 - 0.004
    limite = x + (fim - x) * cheio
    maximo = min(livre - 0.015, 0.3)
    prof = min(fundo - 0.03, 0.2)
    if maximo < 0.06 or prof < 0.05:
        return
    if enfeites and sorte.random() < 0.3:
        w = min(0.16, (fim - x) * 0.4)
        criar_enfeite(m, sorte.randrange(3), x + w / 2 + 0.01, frente + fundo * 0.5, z, w, livre)
        x += w + 0.03
    antes = 0.0
    while x < limite:
        if sorte.random() < 0.08 and limite - x > 0.24:
            # Pilha de livros deitados.
            largo, alto = sorte.uniform(0.17, 0.22), 0.0
            for _ in range(sorte.randint(2, 4)):
                g = sorte.uniform(0.018, 0.035)
                if alto + g > maximo:
                    break
                livros.livro_deitado(m, x + 0.115, frente + 0.02 + prof / 2, z + alto, largo,
                                     prof * 0.9, g, sorte.randrange(len(livros.CORES)), LIVROS,
                                     sorte.uniform(-0.04, 0.04))
                alto += g
            x += 0.24
            antes = 0.0
            continue
        cor, faixa = sorte.randrange(len(livros.CORES)), sorte.random() < 0.4
        # Coleções: alguns livros iguais seguidos.
        serie = sorte.choice((1, 1, 1, 2, 4))
        g, h = sorte.uniform(0.016, 0.045), maximo * sorte.uniform(0.68, 0.98)
        f = prof * sorte.uniform(0.8, 1.0)
        for _ in range(serie):
            if x + g > limite:
                x = limite
                break
            livros.livro_em_pe(m, x, frente + 0.02 + sorte.uniform(0.0, 0.006), z, g, f, h, cor,
                               LIVROS, faixa)
            x += g + 0.0008
            antes = h
    # O último livro, quando sobra espaço, fica tombado sobre os outros.
    tomba, h, g = radians(13), maximo * 0.8, 0.026
    if antes > h * 0.97 and fim - x > h * sin(tomba) + g + 0.01:
        livros.livro_em_pe(m, x + h * sin(tomba) + 0.001, frente + 0.022, z + 0.0005, g, prof * 0.9,
                           h, sorte.randrange(len(livros.CORES)), LIVROS, True, tomba)
        x += h * sin(tomba) + g + 0.03
    if enfeites and fim - x > 0.13 and sorte.random() < 0.75:
        criar_enfeite(m, sorte.randrange(3), (x + fim) / 2 + 0.01, frente + fundo * 0.5, z,
                      min(0.16, fim - x - 0.03), livre)


def criar_geometria(largura, altura, profundidade, colunas, linhas, estrutura, cheio, enfeites,
                    semente):
    meio, p = largura / 2, profundidade
    sorte = Random(semente)
    m = Montagem()
    if estrutura == 'MADEIRA':
        e = 0.022
        pe = 0.06
        for i in range(colunas + 1):
            x = -meio + e / 2 + (largura - e) * i / colunas
            ponta = i in (0, colunas)
            m.caixa((x - e / 2, -p + (0.0 if ponta else 0.002), 0.0 if ponta else pe),
                    (x + e / 2, 0.0, altura if ponta else altura - e * 0.5), MADEIRA_Z, 0.002)
        m.caixa((-meio + e * 0.9, -p + 0.03, 0.0), (meio - e * 0.9, -p + 0.045, pe + 0.002),
                MADEIRA_X, 0.002)
        m.caixa((-meio + e * 0.5, -0.01, pe), (meio - e * 0.5, -0.003, altura - e * 0.4), MADEIRA_X,
                0.001)
        passo = (altura - e - pe) / linhas
        for j in range(linhas + 1):
            z = pe + passo * j
            m.caixa((-meio + e * 0.9, -p + 0.001, z), (meio - e * 0.9, -0.004, z + e), MADEIRA_X,
                    0.002)
        fundo = p - 0.012
    else:
        # Montantes de metal, com pranchas de madeira.
        t, e = 0.022, 0.028
        baixo = 0.1
        for i in range(colunas + 1):
            x = -meio + t / 2 + (largura - t) * i / colunas
            for y in (-p, -t):
                m.caixa((x - t / 2, y, 0.0), (x + t / 2, y + t, altura), METAL, 0.002)
            for z in (baixo - t, altura - t):
                m.caixa((x - t / 2 + 0.0006, -p + t * 0.5, z),
                        (x + t / 2 - 0.0006, -t * 0.5, z + t - 0.0006), METAL, 0.002)
        passo = (altura - t - e - baixo) / linhas
        for j in range(linhas + 1):
            z = baixo + passo * j
            m.caixa((-meio + 0.002, -p + 0.003, z), (meio - 0.002, -0.003, z + e), MADEIRA_X, 0.003)
        # Um X fino atrás, para firmar.
        for s in (-1, 1):
            m.haste([(-s * (meio - 0.01), -0.004, baixo + 0.02),
                     (0.0, -0.004, (baixo + altura) / 2),
                     (s * (meio - 0.01), -0.004, altura - 0.03)], (0.0, 1.0, 0.0), 0.006, 0.012,
                    METAL, 1)
        fundo = p - 0.02
    base = pe if estrutura == 'MADEIRA' else baixo
    for j in range(linhas):
        z = base + passo * j + e
        for i in range(colunas):
            a = -meio + largura * i / colunas + 0.024
            b = -meio + largura * (i + 1) / colunas - 0.024
            encher(m, sorte, a, b, -p, fundo, z, passo - e, cheio * sorte.uniform(0.75, 1.0),
                   enfeites)
    return m.terminar()


class MESH_OT_objetos_estante(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma estante com livros na posição do cursor 3D"""
    bl_idname = "mesh.objetos_estante"
    bl_label = "Estante com livros"

    icone = 'ASSET_MANAGER'
    veios = 'XYZXXX' + 'X' * livros.QUANTOS
    grupos = (
        ("Estante", ("estrutura", "largura", "altura", "profundidade", "colunas", "linhas")),
        ("Livros", ("cheio", "enfeites", "semente")),
    )

    estrutura: EnumProperty(name="Estrutura", items=(
        ('MADEIRA', "Madeira", "Fechada atrás"),
        ('METAL', "Metal e madeira", "Aberta, estilo industrial")))
    largura: medida("Largura", 1.2, 0.4, 2.4)
    altura: medida("Altura", 1.95, 0.7, 2.6)
    profundidade: medida("Profundidade", 0.3, 0.2, 0.45)
    colunas: IntProperty(name="Colunas", default=2, min=1, max=5)
    linhas: IntProperty(name="Prateleiras", default=5, min=1, max=8)
    cheio: FloatProperty(name="Quantidade de livros", default=0.95, min=0.0, max=1.0,
                         subtype='FACTOR')
    enfeites: BoolProperty(name="Enfeites", default=True)
    semente: IntProperty(name="Variação", description="Cada número arruma de outro jeito",
                         default=1, min=0, max=1000)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_metal: prop_cor((0.03, 0.03, 0.032, 1.0), "Cor do metal")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_metal",) if self.estrutura == 'METAL' else ()))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.colunas,
                               self.linhas, self.estrutura, self.cheio, self.enfeites, self.semente)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_material("Metal", self.cor_metal, metalico=0.6, rugosidade=0.35),
            criar_material("Vaso", (0.13, 0.25, 0.26, 1.0), rugosidade=0.15),
            criar_material("Enfeite", (0.72, 0.66, 0.57, 1.0), rugosidade=0.4),
            *livros.criar_materiais(),
        ]
