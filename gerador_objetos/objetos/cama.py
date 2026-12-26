# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..geometria import almofada, inclinar, ligar_aneis

(MADEIRA_X, MADEIRA_Y, MADEIRA_Z, COLCHAO, LENCOL, COLCHA, MANTA, ESTOFADO) = range(8)

# Largura e comprimento do colchão.
TAMANHOS = {'SOLTEIRO': (0.88, 1.88), 'CASAL': (1.38, 1.88), 'QUEEN': (1.58, 1.98),
            'KING': (1.93, 2.03)}


def contorno(meio_x, meio_y, raio, pontos):
    """Retângulo de cantos redondos, com pontos a distâncias iguais: (x, y, nx, ny)."""
    a, b, arco = meio_x - raio, meio_y - raio, pi / 2 * raio
    trechos = []  # tamanho, começo, direção (reta) ou centro e ângulo (canto)
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        # Canto k e depois a reta até o próximo canto.
        trechos.append((arco, (sx * a, sy * b, k * pi / 2), True))
        fim = (k + 1) * pi / 2
        trechos.append((2 * (a if k % 2 == 0 else b),
                        (sx * a + raio * cos(fim), sy * b + raio * sin(fim), fim), False))
    total = sum(t[0] for t in trechos)
    saida, i, usado = [], 0, 0.0
    for n in range(pontos):
        d = total * n / pontos
        while d - usado > trechos[i][0]:
            usado += trechos[i][0]
            i += 1
        s, (x, y, ang), canto = d - usado, trechos[i][1], trechos[i][2]
        if canto:
            ang += s / raio
            saida.append((x + raio * cos(ang), y + raio * sin(ang), cos(ang), sin(ang)))
        else:
            saida.append((x - sin(ang) * s, y + cos(ang) * s, cos(ang), sin(ang)))
    return saida


def faixas(face, inicio):
    """Divide uma face de muitos lados (número par) em faixas a partir de um canto."""
    n = len(face)
    f = [face[(inicio + i) % n] for i in range(n)]
    meio = n // 2
    return ([(f[0], f[1], f[-1])]
            + [(f[i], f[i + 1], f[-i - 1], f[-i]) for i in range(1, meio - 1)]
            + [(f[meio - 1], f[meio], f[meio + 1])])


def pano(m, meio_x, y0, y1, topo, barra, material, onda=0.012, grosso=0.02):
    """Pano estendido sobre a cama, que cai dos lados com ondas na barra."""
    cy, meio_y = (y0 + y1) / 2, (y1 - y0) / 2
    raio = min(0.09, meio_x * 0.4, meio_y * 0.4)
    linha = contorno(meio_x, meio_y, raio, 176)
    cai = topo - barra
    curva = min(0.045, cai * 0.4)

    def anel(fora, z, forca=0.0):
        pontos = []
        for i, (x, y, nx, ny) in enumerate(linha):
            a = 2 * pi * i / len(linha)
            d = fora + forca * onda * (sin(23 * a) + 0.5 * sin(41 * a + 1.3))
            pontos.append((x + nx * d, cy + y + ny * d, z))
        return pontos

    def tampa(escala, z):
        return [(x * escala, cy + y * escala, z) for x, y, _, _ in linha]

    fundo = topo - grosso
    aneis = [tampa(0.2, fundo), tampa(0.5, fundo), anel(-grosso - curva * 0.7, fundo),
             anel(-grosso, fundo - curva * 0.7)]
    aneis += [anel(-grosso, fundo - curva + (barra - fundo + curva) * t, t)
              for t in (0.35, 0.7, 1.0)]
    aneis.append(anel(-grosso / 2, barra - grosso * 0.3, 1.0))
    aneis += [anel(0.0, topo - curva + (barra - topo + curva) * t, t)
              for t in (1.0, 0.7, 0.35, 0.0)]
    aneis += [anel(-curva * 0.3, topo - curva * 0.3), anel(-curva, topo), tampa(0.5, topo + 0.006),
              tampa(0.2, topo + 0.008)]
    verts, faces = ligar_aneis(aneis)
    # As duas pontas viram faixas de quadriláteros: o Subdivision Surface do Blender 4.2
    # demora mais de um minuto com uma face de tantos lados.
    canto = max(range(len(linha)), key=lambda i: linha[i][0] + linha[i][1])
    pontas = [faixas(faces.pop(), canto), faixas(faces.pop(), len(linha) - 1 - canto)]
    m.partes.append((verts, faces + pontas[0] + pontas[1], material))


def criar_geometria(largura, comprimento, altura, cabeceira, cabeceira_alt, com_colcha, com_manta,
                    travesseiros):
    meio = largura / 2
    grossa = 0.09 if cabeceira == 'ESTOFADA' else 0.04
    colchao = min(0.24, altura * 0.45)
    base = altura - colchao  # onde o colchão começa
    pe = min(0.14, base * 0.45)
    y0, y1 = -grossa - comprimento, -grossa  # do pé à cabeceira
    m = Montagem()

    # Estrado: quatro tábuas, com o colchão um pouco encaixado.
    t = 0.03
    fora = meio + t + 0.004
    alto = base + 0.03
    for s in (-1, 1):
        a, b = sorted((s * fora, s * (fora - t)))
        m.caixa((a, y0 - t, pe), (b, y1 + 0.005, alto), MADEIRA_Y, 0.006)
    m.caixa((-fora + t * 0.5, y0 - t, pe), (fora - t * 0.5, y0 - 0.004, alto), MADEIRA_X, 0.006)
    m.caixa((-fora + t * 0.5, y0, base - 0.03), (fora - t * 0.5, y1, base), MADEIRA_X, 0.004)
    r = 0.03
    for s in (-1, 1):
        for y in (y0 + 0.04, y1 - 0.08):
            m.disco([(r * 0.3, 0.0), (r * 0.65, 0.0), (r * 0.7, 0.005), (r, pe * 0.95),
                     (r, pe + 0.005), (r * 0.4, pe + 0.005)], s * (fora - 0.05), y, 0.0, MADEIRA_Z,
                    lados=16)

    # Cabeceira.
    topo = max(cabeceira_alt, altura + 0.1)
    if cabeceira == 'ESTOFADA':
        m.caixa((-fora - 0.03, -0.025, 0.0), (fora + 0.03, 0.0, topo), ESTOFADO, 0.006)
        n = max(3, round(2 * fora / 0.3))
        w = (2 * fora + 0.06) / n
        for i in range(n):
            x = -fora - 0.03 + w * i
            m.almofada((x + 0.001, -grossa + 0.008, pe), (x + w - 0.001, -0.015, topo + 0.004),
                       0.022, ESTOFADO, 0.012, 1)
    else:
        m.caixa((-fora - 0.02, -grossa, 0.0), (-fora + 0.05, 0.0, topo), MADEIRA_Z, 0.006)
        m.caixa((fora - 0.05, -grossa, 0.0), (fora + 0.02, 0.0, topo), MADEIRA_Z, 0.006)
        n = 3
        z0 = base - 0.05
        w = (topo - 0.02 - z0) / n
        for i in range(n):
            m.caixa((-fora + 0.04, -grossa * 0.8, z0 + w * i + 0.006),
                    (fora - 0.04, -grossa * 0.2, z0 + w * (i + 1) - 0.006), MADEIRA_X, 0.005)

    m.almofada((-meio, y0, base), (meio, y1 - 0.003, altura), 0.045, COLCHAO)

    # Lençol virado, colcha e manta. A parte de cima do pano entra no colchão.
    if com_colcha:
        comeca = y1 - min(0.62, comprimento * 0.35)
        barra = max(pe + 0.03, base - 0.09)
        # O pano cai por fora das tábuas do estrado.
        pano(m, meio + 0.06, y0 - 0.06, comeca, altura + 0.035, barra, COLCHA)
        pano(m, meio + 0.064, comeca - 0.26, comeca + 0.02, altura + 0.052,
             altura - colchao * 0.55, LENCOL, 0.004, 0.018)
    if com_manta:
        z = altura + (0.05 if com_colcha else 0.022)
        frente = y0 + 0.16
        pano(m, meio + (0.078 if com_colcha else 0.05), frente,
             frente + min(0.55, comprimento * 0.3), z, altura - colchao * 0.85, MANTA, 0.006, 0.016)

    # Travesseiros encostados na cabeceira.
    colunas = 1 if largura < 1.1 else 2
    w = min(0.7, (largura - 0.06) / colunas)
    for fila in range(travesseiros):
        for i in range(colunas):
            x = (i - (colunas - 1) / 2) * (w + 0.03)
            y = y1 - 0.07 - 0.14 * fila
            alt = 0.44 - 0.06 * fila
            verts, faces = almofada((x - w / 2, y - 0.05, altura + 0.012),
                                    (x + w / 2, y + 0.05, altura + 0.012 + alt), 0.045, 0.05, 1)
            verts = inclinar(verts, radians(34), y, altura + 0.03)
            # Deitado para trás, o travesseiro apoia a parte de cima na cabeceira.
            verts = [(a, b - alt * 0.56, max(c, altura + 0.004)) for a, b, c in verts]
            m.partes.append((verts, faces, LENCOL))
    return m.terminar()


class MESH_OT_objetos_cama(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma cama, com a cabeceira no cursor 3D"""
    bl_idname = "mesh.objetos_cama"
    bl_label = "Cama"

    icone = 'MESH_PLANE'
    veios = 'XYZXXXXX'

    tamanho: EnumProperty(name="Tamanho", default='QUEEN', items=(
        ('SOLTEIRO', "Solteiro", "Colchão de 0,88 x 1,88 m"),
        ('CASAL', "Casal", "Colchão de 1,38 x 1,88 m"),
        ('QUEEN', "Queen", "Colchão de 1,58 x 1,98 m"),
        ('KING', "King", "Colchão de 1,93 x 2,03 m"),
        ('OUTRO', "Outra medida", "Escolher a largura e o comprimento")))
    largura: medida("Largura do colchão", 1.58, 0.6, 2.4)
    comprimento: medida("Comprimento do colchão", 1.98, 1.0, 2.4)
    altura: medida("Altura do colchão ao chão", 0.55, 0.3, 0.8)
    cabeceira: EnumProperty(name="Cabeceira", items=(
        ('ESTOFADA', "Estofada", "Gomos de tecido na vertical"),
        ('MADEIRA', "Madeira", "Três tábuas na horizontal")))
    cabeceira_alt: medida("Altura da cabeceira", 1.15, 0.5, 1.8)
    travesseiros: IntProperty(name="Filas de travesseiros", default=2, min=0, max=2)
    colcha: BoolProperty(name="Colcha", default=True)
    manta: BoolProperty(name="Manta nos pés", default=True)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_colcha: prop_cor((0.62, 0.62, 0.6, 1.0), "Cor da colcha")
    cor_manta: prop_cor((0.1, 0.2, 0.22, 1.0), "Cor da manta")
    cor_lencol: prop_cor((0.8, 0.79, 0.77, 1.0), "Cor dos travesseiros")
    cor_estofado: prop_cor((0.42, 0.37, 0.31, 1.0), "Cor do estofado")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        medidas = ["tamanho"]
        if self.tamanho == 'OUTRO':
            medidas += ["largura", "comprimento"]
        return (("Cama", (*medidas, "altura", "cabeceira", "cabeceira_alt")),
                ("Roupa de cama", ("travesseiros", "colcha", "manta")))

    @property
    def acabamento(self):
        cores = [("cor_colcha", self.colcha), ("cor_manta", self.manta), ("cor_lencol", True),
                 ("cor_estofado", self.cabeceira == 'ESTOFADA')]
        return (*super().acabamento, *(nome for nome, usa in cores if usa))

    def gerar(self):
        largura, comprimento = TAMANHOS.get(self.tamanho, (self.largura, self.comprimento))
        return criar_geometria(largura, comprimento, self.altura, self.cabeceira,
                               self.cabeceira_alt, self.colcha, self.manta, self.travesseiros)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_tecido("Colchão", (0.75, 0.74, 0.72, 1.0)),
            criar_tecido("Lençol", self.cor_lencol, 1500.0),
            criar_tecido("Colcha", self.cor_colcha),
            criar_tecido("Manta", self.cor_manta, 300.0),
            criar_tecido("Estofado", self.cor_estofado),
        ]
