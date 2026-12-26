# SPDX-License-Identifier: GPL-3.0-or-later
"""Peças comuns aos utensílios de cozinha: vasilhas, cabos, tampas e arames."""

from math import cos, pi, sin

from .geometria import curva, haste, ligar_aneis, suavizar_caminho
from .rotacao import girar, girar_anel, perfil_recipiente

EIXO_Y, EIXO_Z = (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def barra(m, pontos, lado, largura, grossura, material, passos=5, lados=12):
    """Como Montagem.haste(), mas largura e grossura podem ser tabelas ((t, valor), ...),
    com t de 0 a 1 ao longo do caminho."""
    caminho = suavizar_caminho(pontos, passos)
    ultimo = len(caminho) - 1

    def lista(medida):
        if isinstance(medida, (int, float)):
            return medida
        return [curva(medida, i / ultimo) for i in range(ultimo + 1)]

    m.partes.append((*haste(caminho, lado, lista(largura), lista(grossura), lados), material))


def aro_deitado(m, pontos, raio, material, lados=8):
    """Arame fechado que passa por pontos dados no sentido anti-horário, em um plano deitado."""
    aneis = []
    n = len(pontos)
    for i, (x, y, z) in enumerate(pontos):
        a, b = pontos[i - 1], pontos[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        tam = (tx * tx + ty * ty) ** 0.5
        aneis.append([(x - ty / tam * raio * cos(g), y + tx / tam * raio * cos(g),
                       z + raio * sin(g))
                      for g in (2 * pi * k / lados for k in range(lados))])
    m.partes.append((*ligar_aneis(aneis, True), material))


def rosca(m, raio, grossura, x, y, z, material, lados=40):
    """Aro redondo deitado."""
    contorno = [(raio + grossura * cos(a), z + grossura * sin(a))
                for a in (2 * pi * k / 8 for k in range(8))]
    verts, faces = girar_anel(contorno, lados)
    m.partes.append(([(x + a, y + b, h) for a, b, h in verts], faces, material))


def vasilha(m, raio, altura, parede, fundo, canto, z, fora, dentro, lados=40, x=0.0, y=0.0):
    """Recipiente redondo e oco, com um material por fora e outro por dentro.

    raio(z) dá o raio externo em cada altura, contada a partir do fundo."""
    alturas = [canto + (altura - parede - canto) * t for t in (0.12, 0.28, 0.45, 0.62, 0.78, 0.92)]
    perfil = perfil_recipiente(raio, altura, parede, fundo, canto, alturas)
    verts, faces = girar(perfil, lados)
    externas = 6 + len(alturas)
    indices = [fora if i < externas else dentro for i in range(len(perfil) - 1)
               for _ in range(lados)] + [fora, dentro]
    m.partes.append(([(x + a, y + b, z + h) for a, b, h in verts], faces, indices))


def liquido(m, raio, parede, fundo, canto, nivel, z, material, lados=40):
    """Líquido dentro de uma vasilha(), até a altura nivel. Ele entra um pouco na parede,
    para não sobrar um vão de ar no vidro."""
    entra = parede * 0.3
    dentro = parede - entra
    z0 = fundo - entra
    linhas = [(raio(fundo) * 0.4, z0), (raio(fundo) - dentro - canto, z0),
              (raio(fundo + canto * 0.3) - dentro - canto * 0.3, z0 + canto * 0.3),
              (raio(fundo + canto) - dentro, fundo + canto - entra * 0.5)]
    for i in range(1, 9):
        h = fundo + canto + (nivel - fundo - canto) * i / 8
        linhas.append((raio(h) - dentro, h))
    linhas += [((raio(nivel) - dentro) * 0.97, nivel), ((raio(nivel) - dentro) * 0.5, nivel)]
    m.disco(linhas, 0.0, 0.0, z, material, lados=lados)


def tampa(m, raio, z, bojo, material, metal, pegador):
    """Tampa abaulada, apoiada em z, com aro de metal e pegador redondo."""
    grossa = max(0.0015, raio * 0.016)
    passos = (0.15, 0.4, 0.65, 0.85, 0.97)

    def sobe(k):
        return z + grossa * 0.6 + bojo * (1 - k * k)

    m.disco([*((raio * k, sobe(k)) for k in passos),
             *((raio * k, sobe(k) + grossa) for k in reversed(passos))],
            0.0, 0.0, 0.0, material, lados=40)
    rosca(m, raio * 0.985, grossa * 1.3, 0.0, 0.0, z + grossa * 1.3, metal)
    p = raio * 0.17
    topo = sobe(0.1) + grossa
    m.disco([(p * 0.3, topo - grossa * 0.5), (p * 0.62, topo - grossa * 0.5),
             (p * 0.5, topo + p * 0.35), (p * 0.55, topo + p * 0.6), (p, topo + p * 0.85),
             (p * 1.02, topo + p * 1.1), (p * 0.85, topo + p * 1.3), (p * 0.3, topo + p * 1.36)],
            0.0, 0.0, 0.0, pegador, lados=24)


def cabo_longo(m, raio, z, comprimento, material, metal, sobe=0.12, lado=1):
    """Cabo reto de panela, para o lado +X (lado = 1) ou -X, preso por uma peça de metal."""
    c, s = comprimento, lado
    w = min(0.026, raio * 0.3)
    barra(m, [(s * (raio - 0.002), 0.0, z), (s * (raio + c * 0.12), 0.0, z + c * sobe * 0.2),
              (s * (raio + c * 0.25), 0.0, z + c * sobe * 0.4)], EIXO_Y, w * 0.8, w * 0.3, metal, 3)
    barra(m, [(s * (raio + c * 0.18), 0.0, z + c * sobe * 0.3),
              (s * (raio + c * 0.45), 0.0, z + c * sobe * 0.66),
              (s * (raio + c * 0.75), 0.0, z + c * sobe * 0.93),
              (s * (raio + c), 0.0, z + c * sobe)], EIXO_Y,
          ((0, w * 0.85), (0.3, w * 0.85), (0.8, w * 1.1), (0.95, w), (1, w * 0.6)),
          ((0, w * 0.6), (0.7, w * 0.62), (0.95, w * 0.5), (1, w * 0.3)), material, 4)


def alca_lateral(m, raio, z, largura, sai, grossura, material, lado=1):
    """Alça curta deitada, presa na lateral redonda de uma panela."""
    w = min(largura / 2, raio * 0.6)
    x = (raio * raio - w * w) ** 0.5 - 0.0025
    ponta = raio + sai
    barra(m, [(lado * x, -lado * w, z), (lado * (x + (ponta - x) * 0.65), -lado * w * 0.97, z),
              (lado * ponta, -lado * w * 0.55, z), (lado * ponta, lado * w * 0.55, z),
              (lado * (x + (ponta - x) * 0.65), lado * w * 0.97, z), (lado * x, lado * w, z)],
          EIXO_Z, grossura * 0.8, grossura, material, 4)


def torneira(m, x, y, z, tamanho, corpo, alavanca):
    """Torneirinha de filtro, saindo da face y para a frente."""
    t = tamanho
    m.disco([(t * 0.12, -t * 0.05), (t * 0.3, -t * 0.05), (t * 0.3, t * 0.08), (t * 0.17, t * 0.12),
             (t * 0.17, t * 0.7), (t * 0.12, t * 0.76)], x, y, z, corpo, True, 20)
    yb = y - t * 0.55
    m.disco([(t * 0.08, -t * 0.55), (t * 0.13, -t * 0.55), (t * 0.17, -t * 0.1),
             (t * 0.2, t * 0.05), (t * 0.2, t * 0.28), (t * 0.1, t * 0.32)], x, yb, z, corpo,
            lados=20)
    m.disco([(t * 0.05, t * 0.25), (t * 0.09, t * 0.25), (t * 0.09, t * 0.5), (t * 0.05, t * 0.5)],
            x, yb, z, alavanca, lados=12)
    m.almofada((x - t * 0.1, yb - t * 0.42, z + t * 0.44),
               (x + t * 0.1, yb + t * 0.14, z + t * 0.58), t * 0.05, alavanca)
