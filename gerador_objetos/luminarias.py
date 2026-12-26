# SPDX-License-Identifier: GPL-3.0-or-later
"""O que o abajur e a luminária de chão têm em comum: cúpula de tecido, lâmpada e luz."""

from math import cos, pi, sin

import bpy

from .base import prender
from .rotacao import girar_anel

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, BASE, METAL, CUPULA, LAMPADA = range(7)

CUPULAS = (
    ('CONICA', "Cônica", ""), ('CILINDRICA', "Cilíndrica", ""),
    ('IMPERIO', "Império", "Bem fechada em cima, com curva"))


def medidas_da_cupula(altura, cupula_alt):
    """Alturas da boca de baixo e do topo da cúpula."""
    alta = min(cupula_alt, altura * 0.6)
    return altura - alta - 0.012, altura - 0.012


def criar_cupula(m, corpo, z0, z1, r, cupula):
    """Cúpula de raio r entre z0 e z1. corpo é a altura em que a haste da base termina."""
    # Bocal, lâmpada e a haste que segura a cúpula por cima.
    alto = z1 - corpo
    m.disco([(0.007, corpo - 0.004), (0.016, corpo - 0.004), (0.017, corpo), (0.017, corpo + 0.035),
             (0.007, corpo + 0.035)], 0.0, 0.0, 0.0, METAL, lados=20)
    bulbo = min(0.028, alto * 0.16, r * 0.3)
    zb = corpo + 0.03 + bulbo * 1.3
    m.disco([(bulbo * 0.2, corpo + 0.03), (bulbo * 0.5, corpo + 0.03),
             *((bulbo * cos(a), zb + bulbo * sin(a)) for a in (-0.8, -0.4, 0.0, 0.4, 0.8, 1.2)),
             (bulbo * 0.12, zb + bulbo * 0.995)], 0.0, 0.0, 0.0, LAMPADA, lados=20)

    boca = {'CONICA': 0.68, 'CILINDRICA': 1.0, 'IMPERIO': 0.45}[cupula]
    g = 0.0015

    def raio(z):
        t = (z - z0) / (z1 - z0)
        fecha = t if cupula != 'IMPERIO' else 1 - (1 - t) ** 1.7
        return r * (1 - (1 - boca) * fecha)

    zs = [z0 + (z1 - z0) * t for t in (0.0, 0.02, 0.25, 0.5, 0.75, 0.98, 1.0)]
    contorno = [(raio(z) + g, z) for z in zs] + [(raio(z) - g, z) for z in reversed(zs)]
    m.partes.append((*girar_anel(contorno, 48), CUPULA))
    # Arames: um arco em volta da lâmpada e três raios até a cúpula.
    za = z1 - (z1 - z0) * 0.06
    lado = max(bulbo * 1.5, 0.022)
    m.haste([(0.014, 0.0, corpo + 0.01), (lado, 0.0, corpo + 0.03), (lado, 0.0, zb),
             (lado * 0.6, 0.0, zb + (za - zb) * 0.75), (0.0, 0.0, za),
             (-lado * 0.6, 0.0, zb + (za - zb) * 0.75),
             (-lado, 0.0, zb), (-lado, 0.0, corpo + 0.03), (-0.014, 0.0, corpo + 0.01)],
            (0.0, 1.0, 0.0), 0.003, 0.003, METAL, 3)
    for i in range(3):
        a = pi / 6 + 2 * pi * i / 3
        c, s = cos(a), sin(a)
        fim = raio(za) - g * 0.5
        m.haste([(0.0, 0.0, za), (fim / 2 * c, fim / 2 * s, za), (fim * c, fim * s, za)],
                (0.0, 0.0, 1.0), 0.003, 0.003, METAL, 1)
    m.disco([(0.002, za - 0.003), (0.007, za - 0.003), (0.007, za + 0.004), (0.004, za + 0.009),
             (0.007, za + 0.014), (0.002, za + 0.02)], 0.0, 0.0, 0.0, METAL, lados=16)


def criar_lampada(objeto, nome, potencia, cor, local):
    """Cria uma luz de verdade, presa ao objeto."""
    dados = bpy.data.lights.new(nome, 'POINT')
    dados.energy = potencia
    dados.color = cor[:3]
    dados.shadow_soft_size = 0.012
    prender(objeto, bpy.data.objects.new(nome, dados), local)
