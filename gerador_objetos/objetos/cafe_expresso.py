# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import medida
from ..eletro import CORPO, LUZ, METAL, PRETO, VIDRO, Eletrodomestico, Montagem
from ..geometria import haste

LADO_X, LADO_Y = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)


def criar_geometria(largura, altura, profundidade):
    meio, menor = largura / 2, min(largura, altura, profundidade)
    pe = min(0.015, altura * 0.05)
    alto = altura - pe
    canto = menor * 0.015
    base = pe + alto * 0.2  # topo da base, onde fica a bandeja
    cabeca = pe + alto * 0.66  # parte de baixo da cabeça
    frente, frente_cabeca = -profundidade, -profundidade * 0.9
    coluna = -profundidade * 0.42

    m = Montagem()
    m.perfil_lateral([(frente, pe, 0.0, base), (coluna, pe, 0.0, altura),
                      (frente_cabeca, cabeca, 0.0, altura)], meio, CORPO, canto)
    for sx in (-1, 1):
        for y in (frente * 0.12, frente * 0.88):
            r = menor * 0.05
            m.disco([(r * 0.5, 0.0), (r, 0.0), (r, pe * 1.4), (r * 0.5, pe * 1.4)],
                    sx * meio * 0.78, y, 0.0, PRETO, lados=16)

    # Bandeja com grade.
    x1, y0, y1 = meio * 0.84, frente * 0.96, coluna - profundidade * 0.03
    m.caixa((-x1, y0, base - alto * 0.02), (x1, y1, base + alto * 0.006), PRETO, canto * 0.5)
    fios = 13
    for i in range(fios):
        x = -x1 * 0.92 + x1 * 1.84 * i / (fios - 1)
        fio = x1 * 0.035
        m.caixa((x - fio, y0 + menor * 0.015, base), (x + fio, y1 - menor * 0.015,
                                                     base + alto * 0.016), METAL, fio * 0.4)

    # Grupo: por onde a água sai, com o porta-filtro encaixado.
    yg = (frente_cabeca + coluna) / 2 - profundidade * 0.02
    r = min(largura * 0.13, profundidade * 0.13, alto * 0.12)
    m.disco([(r * 0.5, -alto * 0.035), (r * 1.12, -alto * 0.035), (r * 1.2, -alto * 0.028),
             (r * 1.2, 0.0), (r * 1.2, alto * 0.01), (r * 0.5, alto * 0.01)],
            0.0, yg, cabeca, METAL, lados=32)
    zf = cabeca - alto * 0.03
    funda = alto * 0.085
    m.disco([(r * 0.25, -funda), (r * 0.6, -funda), (r * 0.88, -funda * 0.8),
             (r * 0.95, -funda * 0.5), (r * 0.95, -funda * 0.25), (r * 1.04, -funda * 0.2),
             (r * 1.04, 0.0), (r * 0.5, 0.0)], 0.0, yg, zf, METAL, lados=32)
    # Cabo do porta-filtro.
    zc = zf - funda * 0.35
    fim = yg - r - min(profundidade * 0.42, r * 4)
    comeco = yg - r * 0.7
    m.haste([(0.0, comeco, zc), (0.0, comeco + (fim - comeco) * 0.3, zc - funda * 0.05)], LADO_X,
            r * 0.34, r * 0.34, METAL, 3)
    a, b = comeco + (fim - comeco) * 0.27, fim
    m.partes.append((*haste_cabo(a, b, zc - funda * 0.05, r), PRETO))
    # Dois bicos embaixo.
    zb = zf - funda
    for s in (-1, 1):
        m.haste([(0.0, yg, zb + funda * 0.15), (s * r * 0.25, yg, zb - funda * 0.12),
                 (s * r * 0.42, yg, zb - funda * 0.3), (s * r * 0.45, yg, zb - funda * 0.62)],
                LADO_Y, r * 0.24, r * 0.24, METAL, 3)

    # Vaporizador, do lado direito.
    xv, rv = meio * 0.76, min(0.005, menor * 0.018)
    z0, z1 = cabeca, base + alto * 0.1
    m.disco([(rv, -rv * 2.4), (rv * 2, -rv * 2), (rv * 2.4, 0.0), (rv * 2.4, rv), (rv, rv)],
            xv, yg, cabeca, METAL)
    caminho = [(xv, yg, z0 - rv), (xv, yg - profundidade * 0.01, z0 - alto * 0.08),
               (xv, yg - profundidade * 0.07, z0 + (z1 - z0) * 0.5),
               (xv, yg - profundidade * 0.13, z1)]
    m.haste(caminho, LADO_X, rv * 2, rv * 2, METAL, 4)
    m.haste([tuple(p + (q - p) * t for p, q in zip(caminho[2], caminho[3])) for t in (-0.1, 0.5)],
            LADO_X, rv * 3.4, rv * 3.4, PRETO, 4)

    # Frente da cabeça: manômetro, botões e registro do vapor.
    zp = (cabeca + altura) / 2
    rm = min(largura * 0.115, alto * 0.115)
    f = frente_cabeca
    m.disco([(rm * 0.5, -0.002), (rm * 1.12, -0.002), (rm * 1.15, menor * 0.02),
             (rm * 1.05, menor * 0.028), (rm * 0.98, menor * 0.02), (rm * 0.5, menor * 0.02)],
            0.0, f, zp, METAL, de_frente=True, lados=32)
    face = f - menor * 0.021
    m.disco([(rm * 0.5, -0.001), (rm * 0.97, -0.001), (rm * 0.97, menor * 0.002),
             (rm * 0.5, menor * 0.002)], 0.0, face, zp, VIDRO, de_frente=True, lados=32)
    # Ponteiro e marcas.
    q = face - menor * 0.002
    m.caixa((-rm * 0.04, q - 0.001, zp - rm * 0.1), (rm * 0.04, q + 0.0005, zp + rm * 0.72), LUZ,
            0.0003)
    for i in range(-2, 3):
        if i:
            x = rm * 0.38 * i
            z = zp + (0.82 ** 2 - (0.38 * i) ** 2) ** 0.5 * rm * 0.95
            d = rm * 0.045
            m.caixa((x - d, q - 0.0008, z - d), (x + d, q + 0.0005, z + d), LUZ, 0.0003)
    rb = min(largura * 0.045, alto * 0.05)
    for x in (-0.74, -0.44):
        m.botao(meio * x, f, zp, rb, menor * 0.025)
        m.disco([(rb * 0.12, -0.001), (rb * 0.24, -0.001), (rb * 0.24, 0.0006),
                 (rb * 0.12, 0.0006)],
                meio * x, f - menor * 0.025, zp, LUZ, de_frente=True, lados=12)
    m.botao(meio * 0.62, f, zp, rb * 1.7, menor * 0.09, PRETO)

    # Grade em cima, para esquentar as xícaras.
    g = menor * 0.012
    z0, z1 = altura + menor * 0.05, altura + menor * 0.05 + g
    xa, ya, yb = meio * 0.9, f * 0.95, -profundidade * 0.05
    for s in (-1, 1):
        m.caixa((s * xa - g / 2, ya, z0), (s * xa + g / 2, yb, z1), METAL, g * 0.3)
        y = ya if s < 0 else yb
        m.caixa((-xa, y - g / 2, z0), (xa, y + g / 2, z1), METAL, g * 0.3)
        for y in (ya, (ya + yb) / 2, yb):
            m.caixa((s * xa - g * 0.4, y - g * 0.4, altura - 0.001),
                    (s * xa + g * 0.4, y + g * 0.4, z0 + g * 0.5), METAL, g * 0.15)
    return m.terminar()


def haste_cabo(y0, y1, z, r):
    """Cabo que engrossa no meio e desce um pouco até a ponta."""
    pontos, medidas = [], []
    for t, grosso in ((0, 0.46), (0.08, 0.56), (0.3, 0.62), (0.6, 0.72), (0.85, 0.74), (0.97, 0.6),
                      (1, 0.4)):
        pontos.append((0.0, y0 + (y1 - y0) * t, z - r * 0.5 * t * t))
        medidas.append(r * grosso)
    return haste(pontos, LADO_X, medidas, medidas, 16)


class MESH_OT_objetos_cafe_expresso(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma máquina de café expresso na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cafe_expresso"
    bl_label = "Máquina de café expresso"

    icone = 'MOD_FLUIDSIM'
    grupos = (
        ("Máquina", ("largura", "altura", "profundidade", "inox")),
    )

    largura: medida("Largura", 0.3, 0.15, 0.8)
    altura: medida("Altura", 0.36, 0.2, 0.6)
    profundidade: medida("Profundidade", 0.32, 0.2, 0.6, "Sem contar o cabo do porta-filtro")

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade)
