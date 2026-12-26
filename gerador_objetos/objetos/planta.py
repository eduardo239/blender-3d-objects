# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin
from random import Random

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import vasilha
from ..eletro import Montagem
from ..geometria import curva, dar_espessura, faces_da_grade
from ..pecas import corda

VASO, TERRA, FOLHA, CAULE, BORDA = range(5)
ANGULO_AUREO = pi * (3 - 5 ** 0.5)
Z = (0.0, 0.0, 1.0)


def unitario(v):
    tam = sum(k * k for k in v) ** 0.5
    return tuple(k / tam for k in v)


def produto(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def folha(m, origem, eixo, comprimento, largura, cai, contorno, material=FOLHA, linhas=7,
          colunas=5, dobra=0.12, borda=None, lado=None):
    """Folha fina que sai da origem na direção do eixo e se curva para baixo.

    borda é o material da beira, quando ela tem outra cor."""
    eixo = unitario(eixo)
    lado = lado or unitario(produto(Z, eixo) if abs(eixo[2]) < 0.97 else (1.0, 0.0, 0.0))
    cima = produto(eixo, lado)
    pontos, grossuras = [], []
    for i in range(linhas):
        t = i / (linhas - 1)
        meia = largura / 2 * curva(contorno, t)
        for j in range(colunas):
            u = 2 * j / (colunas - 1) - 1
            sobe = dobra * 2 * meia * u * u
            p = [o + e * comprimento * t + s * meia * u + c * sobe
                 for o, e, s, c in zip(origem, eixo, lado, cima)]
            p[2] -= cai * comprimento * t * t
            pontos.append(tuple(p))
            grossuras.append(min(0.0016, meia * 0.3))
    faces = faces_da_grade(linhas, colunas)
    verts, solido = dar_espessura(pontos, grossuras, faces)
    if borda is None:
        m.partes.append((verts, solido, material))
        return
    cores = [borda if j in (0, colunas - 2) else material for _ in range(linhas - 1)
             for j in range(colunas - 1)] * 2
    m.partes.append((verts, solido, cores + [borda] * (len(solido) - len(cores))))


def criar_vaso(m, tipo, raio, altura):
    """Vaso com terra. Devolve a altura da terra."""
    parede = raio * 0.07
    afina = {'CONICO': 0.68, 'CILINDRO': 0.98, 'REDONDO': 0.62}[tipo]

    def fora(z):
        t = z / altura
        if tipo == 'REDONDO':
            return raio * curva(((0, afina), (0.3, 0.95), (0.55, 1.0), (0.85, 0.86), (1, 0.8)), t)
        return raio * (afina + (1 - afina) * t)

    vasilha(m, fora, altura, parede, parede, raio * 0.1, 0.0, VASO, VASO, 48)
    z = altura * 0.88
    r = fora(z) - parede * 0.7
    m.disco([(r * 0.3, z - altura * 0.12), (r * 0.94, z - altura * 0.12), (r * 0.98, z),
             (r * 0.8, z + raio * 0.02), (r * 0.55, z + raio * 0.035), (r * 0.2, z + raio * 0.045)],
             0.0,
            0.0, 0.0, TERRA, lados=32)
    return z + raio * 0.02, r


def folha_recortada(m, origem, eixo, tamanho):
    """Folha de costela-de-adão: larga, com fendas que vão das beiras até perto do meio."""
    contorno = ((0, 0.62), (0.12, 0.95), (0.35, 1.0), (0.65, 0.76), (0.86, 0.42), (1, 0.05))
    eixo = unitario(eixo)
    lado = unitario(produto(Z, eixo))
    cima = produto(eixo, lado)
    # Em cada gomo: três linhas no lóbulo e duas na fenda.
    gomos = 6
    linhas = [(0.0, False)]
    for i in range(gomos):
        linhas += [((i + f) / gomos * 0.93, f > 0.85) for f in (0.18, 0.45, 0.72, 0.88, 1.0)]
    linhas.append((1.0, False))
    colunas = (-1.0, -0.7, -0.34, -0.17, 0.0, 0.17, 0.34, 0.7, 1.0)
    pontos = []
    for t, fenda in linhas:
        meia = tamanho * 0.46 * curva(contorno, t)
        for u in colunas:
            v = abs(u)
            if fenda:
                v = {1.0: 0.44, 0.7: 0.39}.get(v, v)
            # Os lóbulos se inclinam para a ponta da folha.
            longe = tamanho * (t + 0.13 * v * (1 - 0.7 * t) * min(1.0, t * 5))
            sobe = -0.16 * meia * v * v - 0.25 * tamanho * t * t
            x = meia * v * (1 if u > 0 else -1)
            pontos.append(tuple(o + e * longe + s * x + c * sobe
                                for o, e, s, c in zip(origem, eixo, lado, cima)))
    faces = faces_da_grade(len(linhas), len(colunas))
    grossura = max(0.0018, tamanho * 0.0065)
    m.partes.append((*dar_espessura(pontos, [grossura] * len(pontos), faces), FOLHA))


def costela(m, z0, livre, altura, abrir, folhas, sorte):
    """Costela-de-adão: caules em arco com folhas largas e recortadas."""
    alto = altura - z0
    for i in range(folhas):
        k = (i + 0.5) / folhas  # as de dentro são mais altas
        a = i * ANGULO_AUREO + sorte.uniform(-0.2, 0.2)
        c, s = cos(a), sin(a)
        longe = abrir * (0.2 + 0.62 * k ** 0.7)
        topo = z0 + alto * (0.93 - 0.55 * k + sorte.uniform(-0.04, 0.04))
        p = livre * 0.35 * k ** 0.5
        pontos = [(c * (p + (longe - p) * t ** 1.7), s * (p + (longe - p) * t ** 1.7),
                   z0 - 0.02 + (topo - z0 + 0.02) * (1 - (1 - t) ** 1.25))
                  for t in (0.0, 0.17, 0.34, 0.5, 0.67, 0.84, 1.0)]
        corda(m, pontos, [0.009 - 0.0045 * j / 6 for j in range(7)], CAULE, 7)
        tamanho = alto * 0.36 * (0.75 + 0.35 * k) * sorte.uniform(0.88, 1.08)
        folha_recortada(m, pontos[-1], (c, s, sorte.uniform(-0.75, -0.35)), tamanho)


def palmeira(m, z0, livre, altura, abrir, folhas, sorte):
    """Areca: hastes em arco com folhinhas dos dois lados."""
    contorno = ((0, 0.4), (0.3, 1.0), (0.7, 0.75), (1, 0.08))
    alto = altura - z0
    for i in range(folhas):
        k = (i + 0.5) / folhas
        a = i * ANGULO_AUREO
        c, s = cos(a), sin(a)
        longe = abrir * (0.35 + 0.65 * k ** 0.8)
        topo = alto * (1.0 - 0.42 * k) * sorte.uniform(0.94, 1.0)
        p = livre * 0.4 * k ** 0.5

        def lugar(t):
            d = p + (longe - p) * t ** 1.8
            # Sobe quase reta e pende na ponta.
            return c * d, s * d, z0 - 0.02 + (topo + 0.02) * (1.32 * t - 0.36 * t ** 3.2) / 0.99

        pontos = [lugar(t / 9) for t in range(10)]
        corda(m, pontos, [0.0075 - 0.0055 * j / 9 for j in range(10)], CAULE, 6)
        pares = 13
        for j in range(pares):
            t = 0.38 + 0.6 * j / (pares - 1)
            q, d = lugar(t), lugar(min(1.0, t + 0.02))
            b = lugar(t - 0.02)
            frente = unitario([v - u for u, v in zip(b, d)])
            tamanho = alto * 0.24 * (0.55 + 0.45 * sin(pi * min(1.0,
                                                                0.18 + 0.75 * j / (pares - 1))))
            for w in (-1, 1):
                eixo = [f * 0.75 + w * g for f, g in zip(frente, (-s, c, 0.0))]
                folha(m, q, eixo, tamanho, tamanho * 0.13, 0.32, contorno, linhas=5, colunas=3,
                      dobra=0.25)


def espada(m, z0, livre, altura, abrir, folhas, sorte):
    """Espada-de-são-jorge: folhas em pé, com a beira clara."""
    contorno = ((0, 0.55), (0.25, 0.85), (0.55, 1.0), (0.8, 0.8), (0.95, 0.3), (1, 0.05))
    alto = altura - z0
    for i in range(folhas):
        k = (i / max(1, folhas - 1)) ** 0.5
        a = i * ANGULO_AUREO
        c, s = cos(a), sin(a)
        p = livre * 0.72 * k
        tomba = 0.05 + 0.22 * k
        tamanho = alto * (1.0 - 0.45 * k) * sorte.uniform(0.86, 1.0) + 0.02
        g = a + pi / 2 + sorte.uniform(-0.7, 0.7)
        eixo = unitario((c * tomba, s * tomba, 1.0))
        lado = unitario(produto(produto(eixo, (cos(g), sin(g), 0.0)), eixo))
        folha(m, (c * p, s * p, z0 - 0.02), eixo, tamanho, min(0.075, livre * 0.6), 0.0, contorno,
              linhas=9, colunas=6, dobra=0.22, borda=BORDA, lado=lado)


def arvore(m, z0, livre, altura, abrir, folhas, sorte):
    """Ficus: tronco fino com galhos e uma copa de folhas largas."""
    contorno = ((0, 0.2), (0.2, 0.6), (0.6, 1.0), (0.85, 0.85), (1, 0.25))
    alto = altura - z0

    def tronco(t):
        return (0.05 * alto * sin(3 * t), 0.035 * alto * sin(4 * t + 1) - 0.035 * alto * sin(1),
                z0 - 0.03 + (alto * 0.9) * t)

    corda(m, [tronco(t / 10) for t in range(11)], [0.021 - 0.014 * t / 10 for t in range(11)],
          CAULE, 10)
    galhos = [(tronco, 0.42, 1.0)]
    for i in range(6):
        t0 = 0.42 + 0.085 * i
        a = i * ANGULO_AUREO + 0.4
        longe = abrir * (0.72 - 0.07 * i)
        b = tronco(t0)

        def galho(t, a=a, b=b, longe=longe):
            return (b[0] + cos(a) * longe * t, b[1] + sin(a) * longe * t,
                    b[2] + alto * 0.2 * (1.3 * t - 0.3 * t * t))

        corda(m, [galho(t / 5) for t in range(6)], [0.009 - 0.0055 * t / 5 for t in range(6)],
              CAULE, 7)
        galhos.append((galho, 0.25, 1.0))
    n = folhas * 9
    for i in range(n):
        ramo, t0, t1 = galhos[i % len(galhos)]
        t = t0 + (t1 - t0) * ((i // len(galhos)) + 0.6) / (n // len(galhos) + 1)
        a = i * ANGULO_AUREO
        eixo = (cos(a), sin(a), sorte.uniform(-0.45, 0.9))
        tamanho = min(0.26, alto * 0.16) * sorte.uniform(0.75, 1.1)
        folha(m, ramo(min(1.0, t)), eixo, tamanho, tamanho * 0.58, 0.3, contorno, linhas=7,
              colunas=5, dobra=0.1)


ESPECIES = {'COSTELA': costela, 'PALMEIRA': palmeira, 'ESPADA': espada, 'FICUS': arvore}


class MESH_OT_objetos_planta(ObjetoBase, bpy.types.Operator):
    """Adiciona uma planta grande em vaso na posição do cursor 3D"""
    bl_idname = "mesh.objetos_planta"
    bl_label = "Planta em vaso"

    icone = 'OUTLINER_OB_CURVES'
    acabamento = ("cor", "cor_folhas", "suavizacao")
    grupos = (("Planta", ("especie", "altura", "copa", "folhas", "semente")),
              ("Vaso", ("vaso", "vaso_diam", "vaso_alt")))

    especie: EnumProperty(name="Planta", items=(
        ('COSTELA', "Costela-de-adão", ""), ('PALMEIRA', "Palmeira areca", ""),
        ('ESPADA', "Espada-de-são-jorge", ""), ('FICUS', "Ficus", "Arvorezinha de folhas largas")))
    altura: medida("Altura total", 1.4, 0.6, 2.4, "Com o vaso")
    copa: FloatProperty(name="Abertura", description="Quanto as folhas se abrem para os lados",
                        default=1.0, min=0.5, max=1.6)
    folhas: IntProperty(name="Folhas", description="Quantidade de folhas ou de hastes", default=14,
                        min=5, max=30)
    semente: IntProperty(name="Variação", default=1, min=0, max=1000)
    vaso: EnumProperty(name="Formato", items=(
        ('CONICO', "Cônico", ""), ('CILINDRO', "Cilindro", ""), ('REDONDO', "Redondo", "")))
    vaso_diam: medida("Diâmetro", 0.38, 0.2, 0.6)
    vaso_alt: medida("Altura", 0.36, 0.18, 0.6)
    cor: prop_cor((0.7, 0.68, 0.63, 1.0), "Cor do vaso")
    cor_folhas: prop_cor((0.045, 0.17, 0.045, 1.0), "Cor das folhas")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        m = Montagem()
        vaso_alt = min(self.vaso_alt, self.altura * 0.6)
        z0, livre = criar_vaso(m, self.vaso, self.vaso_diam / 2, vaso_alt)
        abrir = (self.altura - z0) * 0.5 * self.copa
        ESPECIES[self.especie](m, z0, livre, self.altura, abrir, self.folhas, Random(self.semente))
        return m.terminar()

    def materiais(self):
        r, g, b, _ = self.cor_folhas
        caule = ((0.13, 0.08, 0.045, 1.0) if self.especie == 'FICUS'
                 else (min(1, r * 1.8), min(1, g * 1.35), b, 1.0))
        return [criar_material("Vaso", self.cor, rugosidade=0.55),
                criar_material("Terra", (0.035, 0.02, 0.012, 1.0), rugosidade=1.0),
                criar_material("Folhas", self.cor_folhas, rugosidade=0.35),
                criar_material("Caule", caule, rugosidade=0.6),
                criar_material("Beira da folha", (0.5, 0.5, 0.12, 1.0), rugosidade=0.4)]
