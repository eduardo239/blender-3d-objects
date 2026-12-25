# SPDX-License-Identifier: GPL-3.0-or-later
"""Funções de geometria dos objetos redondos, feitos girando um perfil (raio, z)."""

from math import cos, pi, sin


def afastar(linha, distancia):
    """Desloca o perfil para o lado esquerdo de quem o percorre."""
    resultado = []
    for i, (r, z) in enumerate(linha):
        r0, z0 = linha[max(i - 1, 0)]
        r1, z1 = linha[min(i + 1, len(linha) - 1)]
        tam = ((r1 - r0) ** 2 + (z1 - z0) ** 2) ** 0.5
        resultado.append((r - (z1 - z0) / tam * distancia, z + (r1 - r0) / tam * distancia))
    return resultado


def girar(perfil, segmentos):
    """Gira o perfil (raio, z) em torno de Z e fecha as duas pontas. O perfil vai
    do centro de baixo, passa pela borda e termina no centro de cima."""
    verts = [(r * cos(2 * pi * j / segmentos), r * sin(2 * pi * j / segmentos), z)
             for r, z in perfil for j in range(segmentos)]

    def v(linha, coluna):
        return linha * segmentos + coluna % segmentos

    ultima = len(perfil) - 1
    faces = [(v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j))
             for i in range(ultima) for j in range(segmentos)]
    faces.append(tuple(v(0, j) for j in reversed(range(segmentos))))
    faces.append(tuple(v(ultima, j) for j in range(segmentos)))
    return verts, faces


def girar_anel(contorno, segmentos):
    """Gira um contorno fechado (raio, z), dado no sentido anti-horário, em torno de Z."""
    n = len(contorno)
    verts = [(r * cos(2 * pi * j / segmentos), r * sin(2 * pi * j / segmentos), z)
             for j in range(segmentos) for r, z in contorno]
    faces = [(j * n + k, (j + 1) % segmentos * n + k, (j + 1) % segmentos * n + (k + 1) % n,
              j * n + (k + 1) % n) for j in range(segmentos) for k in range(n)]
    return verts, faces


def perfil_recipiente(raio, altura, parede, fundo, canto, alturas):
    """Perfil de um recipiente oco. raio(z) dá o raio externo em cada altura e
    alturas lista onde ficam as linhas da parede externa."""
    arco = (0.0, pi / 6, pi / 3, pi / 2)

    fora = [(raio(0) * 0.4, 0.0)]
    for a in arco:
        z = canto - canto * cos(a)
        fora.append((raio(z) - canto + canto * sin(a), z))
    topo = altura - parede / 2
    fora += [(raio(z), z) for z in (*alturas, topo)]

    piso = fundo + canto
    # As mesmas alturas de fora, para a parede nunca se cruzar nas curvas.
    dentro = [(raio(z) - parede, z)
              for z in reversed((*alturas, topo)) if z > piso + canto * 0.3]
    for a in arco:
        z = piso - canto * sin(a)
        dentro.append((raio(z) - parede - canto + canto * cos(a), z))
    dentro.append((raio(fundo) * 0.3, fundo))
    return fora + [(raio(altura) - parede / 2, altura)] + dentro
