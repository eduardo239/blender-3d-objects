# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, FloatProperty

from ..base import criar_material, medida, prop_cor
from ..eletro import CORPO, LUZ, METAL, PRETO, VIDRO, Eletrodomestico, Montagem
from ..geometria import anel_retangular, curva
from ..rotacao import girar, perfil_recipiente

JARRA, CAFE = 5, 6


def cinta(x, y, z0, z1, dentro, fora, material, lados=48):
    """Anel achatado em volta da jarra."""
    canto = min(z1 - z0, fora - dentro) * 0.25
    contorno = ((dentro, z0), (fora - canto, z0), (fora, z0 + canto), (fora, z1 - canto),
                (fora - canto, z1), (dentro, z1))
    n = len(contorno)
    verts = [(x + r * cos(2 * pi * j / lados), y + r * sin(2 * pi * j / lados), z)
             for j in range(lados) for r, z in contorno]
    faces = [(j * n + k, (j + 1) % lados * n + k, (j + 1) % lados * n + (k + 1) % n,
              j * n + (k + 1) % n) for j in range(lados) for k in range(n)]
    return verts, faces, material


def criar_jarra(m, x, y, z, raio, altura, cafe):
    """Jarra de vidro com café, cinta de metal, tampa e alça."""
    parede = min(0.0025, raio * 0.05)
    fundo, canto = parede * 1.6, raio * 0.16
    contorno = ((0, raio * 0.86), (altura * 0.32, raio), (altura * 0.8, raio * 0.72),
                (altura, raio * 0.7))

    def raio_em(h):
        return curva(contorno, h)

    def por(perfil, material, lados=48):
        verts, faces = girar(perfil, lados)
        m.partes.append(([(x + a, y + b, z + h) for a, b, h in verts], faces, material))

    por(perfil_recipiente(raio_em, altura, parede, fundo, canto,
                          [altura * t for t in (0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.8, 0.9)]),
        JARRA)
    if cafe > 0:
        # O café entra um pouco no vidro, para não sobrar um vão de ar entre os dois.
        entra = parede * 0.3
        piso = fundo + canto
        nivel = piso + (altura * 0.74 - piso) * cafe
        dentro = parede - entra
        linhas = [(raio * 0.35, fundo - entra), (raio_em(fundo) - dentro - canto, fundo - entra),
                  (raio_em(piso) - dentro - canto * 0.3, fundo - entra + canto * 0.3),
                  (raio_em(piso) - dentro, piso - entra * 0.5)]
        linhas += [(raio_em(h) - dentro, h) for h in
                   (piso + (nivel - piso) * i / 6 for i in range(1, 7))]
        borda = raio_em(nivel) - dentro
        por([*linhas, (borda * 0.97, nivel), (borda * 0.5, nivel)], CAFE)

    # Cinta e tampa.
    h0, h1 = altura * 0.84, altura * 0.93
    r = raio * 0.73
    m.partes.append(cinta(x, y, z + h0, z + h1, raio * 0.705, r, METAL))
    por([(r * 0.4, altura * 0.97), (r * 0.9, altura * 0.97), (r * 1.02, altura * 0.985),
         (r * 1.03, altura * 1.02), (r * 0.95, altura * 1.05), (r * 0.4, altura * 1.06)], PRETO)

    # Alça, virada para a frente e para a direita.
    a = -pi * 0.3
    dx, dy = cos(a), sin(a)
    sai = raio * 0.62
    pontos = [(x + dx * q, y + dy * q, z + altura * h) for q, h in
              ((r * 0.97, 0.89), (r + sai * 0.6, 0.92), (r + sai * 1.02, 0.8),
               (r + sai * 1.12, 0.55), (r + sai * 1.02, 0.3), (r + sai * 0.92, 0.2))]
    m.haste(pontos, (-dy, dx, 0.0), raio * 0.3, min(raio * 0.17, altura * 0.08), PRETO, 4)


def criar_geometria(largura, altura, profundidade, cafe):
    meio, menor = largura / 2, min(largura, altura, profundidade)
    pe = min(0.008, altura * 0.03)
    alto = altura - pe
    p = profundidade
    canto_vertical = min(largura, p) * 0.22
    c = menor * 0.025
    base, cabeca = pe + alto * 0.14, pe + alto * 0.68

    m = Montagem()

    def bloco(z0, z1, y0, y1, meio_x, raio, material, saia=0.0):
        """Bloco em pé com os cantos bem redondos; saia estreita a parte de baixo."""
        centro, meio_y = (y0 + y1) / 2, (y1 - y0) / 2
        c = min(menor * 0.025, (z1 - z0) * 0.2)

        def anel(z, folga=0.0):
            return anel_retangular(0.0, centro, meio_x - folga, meio_y - folga, raio, z)

        fechar = min(meio_x, meio_y) * 0.5
        m.aneis([anel(z0, fechar), anel(z0, saia + c), anel(z0 + c * 0.4, saia + c * 0.3),
                 anel(z0 + c, saia), *(anel(z0 + (z1 - z0) * t, saia * (1 - t) ** 2)
                                       for t in (0.35, 0.65)),
                 anel(z1 - c), anel(z1 - c * 0.4, c * 0.3), anel(z1, c), anel(z1, fechar)],
                material)

    bloco(pe, base, -p, 0.0, meio, canto_vertical, CORPO)
    bloco(base - c * 1.5, cabeca + c * 1.5, -p * 0.34, -p * 0.008, meio * 0.94,
          canto_vertical * 0.6, CORPO)
    bloco(cabeca, altura, -p * 0.97, 0.0, meio, canto_vertical, CORPO)
    for sx in (-1, 1):
        for y in (-p * 0.2, -p * 0.8):
            r = menor * 0.06
            m.disco([(r * 0.5, 0.0), (r, 0.0), (r, pe * 1.4), (r * 0.5, pe * 1.4)],
                    sx * meio * 0.6, y, 0.0, PRETO, lados=12)

    # Chapa que mantém a jarra quente.
    yj = -p * 0.655
    chapa = min(meio * 0.78, p * 0.29)
    m.disco([(chapa * 0.4, -0.002), (chapa * 1.04, -0.002), (chapa * 1.04, c * 0.25),
             (chapa, c * 0.45), (chapa * 0.4, c * 0.45)], 0.0, yj, base, PRETO, lados=48)
    m.disco([(chapa * 0.4, 0.0), (chapa * 0.85, 0.0), (chapa * 0.85, c * 0.2),
             (chapa * 0.4, c * 0.2)], 0.0, yj, base + c * 0.35, METAL, lados=40)

    # Porta-filtro, embaixo da cabeça, e a jarra logo abaixo dele.
    r = chapa * 0.8
    desce = alto * 0.05
    m.disco([(r * 0.4, -desce), (r * 0.8, -desce), (r * 0.88, -desce * 0.8), (r, 0.0),
             (r, desce * 0.2), (r * 0.4, desce * 0.2)], 0.0, yj, cabeca, PRETO, lados=40)
    zj = base + c * 0.56
    criar_jarra(m, 0.0, yj, zj, chapa * 0.97, (cabeca - desce - zj) * 0.92, cafe)

    # Tampa do reservatório, friso e visor.
    bloco(altura - 0.001, altura + alto * 0.018, -p * 0.9, -p * 0.07, meio * 0.88,
          canto_vertical * 0.8, PRETO)
    frente = -p * 0.97
    zp = (cabeca + altura) / 2
    larg, a = meio * 0.42, alto * 0.05
    m.caixa((-larg, frente - 0.0025, zp - a), (larg, frente + c, zp + a), VIDRO, 0.002)
    m.caixa((-larg * 0.55, frente - 0.0032, zp - a * 0.5), (larg * 0.55, frente, zp + a * 0.5),
            LUZ, 0.0006)
    # Botão de ligar, na base.
    r = min(alto * 0.035, meio * 0.12)
    m.botao(0.0, -p, (pe + base) / 2, r, c * 0.5)
    m.disco([(r * 0.2, -0.001), (r * 0.36, -0.001), (r * 0.36, 0.0005), (r * 0.2, 0.0005)],
            0.0, -p - c * 0.5, (pe + base) / 2, LUZ, de_frente=True, lados=12)
    return m.terminar()


class MESH_OT_objetos_cafeteira_eletrica(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma cafeteira elétrica com jarra de vidro na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cafeteira_eletrica"
    bl_label = "Cafeteira elétrica"

    icone = 'MOD_FLUIDSIM'
    grupos = (
        ("Cafeteira", ("largura", "altura", "profundidade", "cafe", "inox")),
    )

    largura: medida("Largura", 0.2, 0.12, 0.4)
    altura: medida("Altura", 0.33, 0.2, 0.5)
    profundidade: medida("Profundidade", 0.25, 0.15, 0.4)
    cafe: FloatProperty(
        name="Café", description="Quanto a jarra está cheia (0 deixa vazia)",
        default=0.7, min=0, max=1, subtype='FACTOR')
    inox: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=False)
    cor: prop_cor((0.03, 0.031, 0.034, 1.0))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.cafe)

    def materiais(self):
        return [
            *super().materiais(),
            criar_material("Vidro da jarra", (1.0, 1.0, 1.0, 1.0), rugosidade=0.0,
                           transmissao=1.0),
            criar_material("Café", (0.02, 0.007, 0.003, 1.0), rugosidade=0.05),
        ]
