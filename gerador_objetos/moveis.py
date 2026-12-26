# SPDX-License-Identifier: GPL-3.0-or-later
"""O que os móveis com gavetas têm em comum: caixa, gavetas, pés, puxadores e materiais.

Ficam com a frente virada para -Y e o fundo em y = 0."""

from math import cos, pi, sin

from bpy.props import EnumProperty, FloatProperty, IntProperty

from .base import ObjetoDeMadeira, criar_material, prop_cor

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, FRENTE, METAL = range(5)
ESPESSURA = 0.018


def pe_palito(m, x, y, z0, z1, raio, abre_x=0.0, abre_y=0.0, material=MADEIRA_Z):
    """Pé redondo que afina para baixo e pode abrir para fora."""
    aneis = []
    alto = z1 - z0
    for t, r in ((0.0, 0.3), (0.0, 0.56), (0.02, 0.62), (0.5, 0.82), (0.96, 1.0), (1.0, 1.0),
                 (1.0, 0.4)):
        dx, dy = abre_x * (1 - t), abre_y * (1 - t)
        aneis.append([(x + dx + raio * r * cos(a), y + dy + raio * r * sin(a), z0 + alto * t)
                      for a in (2 * pi * k / 14 for k in range(14))])
    m.aneis(aneis, material)


def criar_pes(m, tipo, x0, x1, p, z0):
    """Apoio embaixo de um móvel que começa na altura z0."""
    if tipo == 'PALITO':
        r = min(0.019, z0 * 0.4)
        recuo = min(0.06, (x1 - x0) * 0.15)
        abre = min(0.03, z0 * 0.2)
        for x, s in ((x0 + recuo, -1), (x1 - recuo, 1)):
            for y, sy in ((-p + recuo, -1), (-recuo, 1)):
                pe_palito(m, x, y, 0.0, z0 + 0.002, r, s * abre, sy * abre * 0.6)
    elif tipo == 'RODAPE':
        m.caixa((x0 + 0.01, -p + 0.05, 0.0), (x1 - 0.01, -0.01, z0 + 0.002), MADEIRA_X, 0.002)


def criar_gaveta(m, x0, x1, p, z0, z1, puxador, fora):
    """Gaveta com a frente entre x0 e x1. fora é quanto ela está puxada."""
    folga = 0.0015
    y = -p - fora
    cava = 0.02 if puxador == 'CAVA' else 0.0
    m.caixa((x0 + folga, y, z0 + folga), (x1 - folga, y + 0.019, z1 - folga - cava), FRENTE, 0.002)
    meio, alto = (x0 + x1) / 2, z1 - z0
    if puxador == 'BARRA':
        m.puxador(meio, y, z0 + alto * 0.55, min(0.3, (x1 - x0) * 0.42), False, 0.01, 0.022, METAL)
    elif puxador == 'REDONDO':
        r = min(0.014, alto * 0.14)
        largo = x1 - x0
        for x in ((meio,) if largo < 0.5 else (meio - largo * 0.28, meio + largo * 0.28)):
            m.disco([(r * 0.3, -0.002), (r * 0.5, -0.002), (r * 0.45, r * 0.7), (r * 0.95, r * 1.1),
                     (r, r * 1.5), (r * 0.8, r * 1.8), (r * 0.3, r * 1.9)], x, y, z0 + alto * 0.55,
                    METAL, True, 16)
    if fora > 0.001:
        # Caixa da gaveta, aberta em cima.
        a, b, e = x0 + 0.014, x1 - 0.014, 0.012
        y0, y1 = y + 0.018, y + p - 0.03
        base, topo = z0 + 0.012, z0 + max(alto * 0.72, alto - 0.05)
        m.caixa((a, y0, base), (a + e, y1, topo), MADEIRA_Y, 0.001)
        m.caixa((b - e, y0, base), (b, y1, topo), MADEIRA_Y, 0.001)
        m.caixa((a + e * 0.9, y1 - e, base), (b - e * 0.9, y1, topo), MADEIRA_X, 0.001)
        m.caixa((a + e * 0.5, y0, base + 0.004), (b - e * 0.5, y1 - e * 0.5, base + 0.01),
                MADEIRA_X, 0.001)


def criar_gaveteiro(m, x0, x1, p, z0, z1, linhas, colunas, puxador, abertura=0.0, nicho=0.0):
    """Caixa oca com gavetas em linhas e colunas. nicho é a altura do vão aberto embaixo.

    abertura, de 0 a 1, puxa as gavetas de cima."""
    e = ESPESSURA
    frente = -p + 0.02
    for a in (x0, x1 - e):
        m.caixa((a, frente, z0), (a + e, 0.0, z1), MADEIRA_Z, 0.002)
    m.caixa((x0 + e * 0.9, frente, z0), (x1 - e * 0.9, 0.0, z0 + e), MADEIRA_X, 0.002)
    m.caixa((x0 + e * 0.9, frente, z1 - e), (x1 - e * 0.9, 0.0, z1), MADEIRA_X, 0.002)
    m.caixa((x0 + e * 0.5, -0.012, z0 + e * 0.5), (x1 - e * 0.5, -0.004, z1 - e * 0.5), MADEIRA_X,
            0.001)
    base = z0
    if nicho:
        base = z0 + nicho
        m.caixa((x0 + e * 0.9, frente, base - e / 2), (x1 - e * 0.9, -0.005, base + e / 2),
                MADEIRA_X, 0.002)
    w, h = (x1 - x0) / colunas, (z1 - base) / linhas
    for j in range(1, colunas):
        x = x0 + w * j
        m.caixa((x - e / 2, frente + 0.001, base + 0.001), (x + e / 2, -0.005, z1 - 0.001),
                MADEIRA_Z, 0.002)
    for i in range(linhas):
        z = base + h * i
        if i and puxador == 'CAVA':
            m.caixa((x0 + e * 0.9, frente + 0.002, z - 0.04),
                    (x1 - e * 0.9, frente + 0.014, z + 0.02), MADEIRA_X, 0.002)
        for j in range(colunas):
            fora = abertura * p * 0.6 if i == linhas - 1 else 0.0
            criar_gaveta(m, x0 + w * j, x0 + w * (j + 1), p, z, z + h, puxador, fora)


class MovelDeGavetas(ObjetoDeMadeira):
    """Base dos móveis de madeira com gavetas."""
    veios = 'XYZXX'

    puxador: EnumProperty(name="Puxador", items=(
        ('BARRA', "Barra", ""), ('REDONDO', "Redondo", ""),
        ('CAVA', "Cava", "Sem puxador, com um vão para os dedos")))
    abertura: FloatProperty(name="Gaveta aberta", description="Puxa as gavetas de cima",
                            default=0.0, min=0.0, max=1.0, subtype='FACTOR')
    frentes: EnumProperty(name="Frentes", items=(
        ('COR', "Pintadas", "Gavetas com a cor escolhida"),
        ('MADEIRA', "Madeira", "Gavetas iguais à caixa")))
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_frentes: prop_cor((0.74, 0.72, 0.68, 1.0), "Cor das gavetas")
    cor_metal: prop_cor((0.03, 0.03, 0.032, 1.0), "Cor dos puxadores")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        return (*super().acabamento, "frentes",
                *(("cor_frentes",) if self.frentes == 'COR' else ()),
                *(("cor_metal",) if self.puxador != 'CAVA' else ()))

    def materiais(self):
        madeiras = self.materiais_de_madeira()
        return [
            *madeiras,
            madeiras[MADEIRA_X] if self.frentes == 'MADEIRA'
            else criar_material("Gavetas", self.cor_frentes, rugosidade=0.4),
            criar_material("Puxador", self.cor_metal, metalico=0.6, rugosidade=0.35),
        ]
