# SPDX-License-Identifier: GPL-3.0-or-later
"""Funções de geometria usadas por vários objetos."""

from bisect import bisect_right
from math import cos, pi, sin


def curva(pontos, x):
    """Curva suave que passa por todos os pontos (x, valor), sem ultrapassá-los."""
    xs = [p[0] for p in pontos]
    ys = [p[1] for p in pontos]
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]

    def inclinacao(i):
        if i == 0 or i == len(xs) - 1:
            return 0.0
        a = (ys[i] - ys[i - 1]) / (xs[i] - xs[i - 1])
        b = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i])
        return 2 * a * b / (a + b) if a * b > 0 else 0.0

    i = bisect_right(xs, x) - 1
    h = xs[i + 1] - xs[i]
    t = (x - xs[i]) / h
    return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h * inclinacao(i)
            + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h * inclinacao(i + 1))


def faces_da_grade(linhas, colunas, pular=lambda i, j: False):
    return [(i * colunas + j, i * colunas + j + 1,
             (i + 1) * colunas + j + 1, (i + 1) * colunas + j)
            for i in range(linhas - 1) for j in range(colunas - 1) if not pular(i, j)]


def dar_espessura(pontos, espessuras, faces):
    """Transforma uma chapa, feita de faces de 4 lados, em um sólido fechado."""
    normais = [[0.0, 0.0, 0.0] for _ in pontos]
    for face in faces:
        a, b, c, d = (pontos[i] for i in face)
        p = [c[k] - a[k] for k in range(3)]
        q = [d[k] - b[k] for k in range(3)]
        n = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
        for i in face:
            for k in range(3):
                normais[i][k] += n[k]

    cima, baixo = [], []
    for ponto, normal, espessura in zip(pontos, normais, espessuras):
        tam = sum(k * k for k in normal) ** 0.5
        desloc = [k / tam * espessura / 2 for k in normal]
        cima.append(tuple(p + d for p, d in zip(ponto, desloc)))
        baixo.append(tuple(p - d for p, d in zip(ponto, desloc)))
    verts = cima + baixo

    total = len(pontos)
    solido = list(faces)
    solido += [tuple(i + total for i in reversed(face)) for face in faces]
    arestas = {(face[k], face[(k + 1) % 4]) for face in faces for k in range(4)}
    solido += [(b, a, a + total, b + total)
               for a, b in sorted(arestas) if (b, a) not in arestas]

    return verts, solido


def tubo(centros, raios, lados=8):
    """Tubo fechado que sobe pelos pontos dados, com anéis na horizontal."""
    verts = [(x + r * cos(2 * pi * k / lados), y + r * sin(2 * pi * k / lados), z)
             for (x, y, z), r in zip(centros, raios) for k in range(lados)]
    faces = [(i * lados + k, i * lados + (k + 1) % lados,
              (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k)
             for i in range(len(centros) - 1) for k in range(lados)]
    fim = (len(centros) - 1) * lados
    faces.append(tuple(reversed(range(lados))))
    faces.append(tuple(range(fim, fim + lados)))
    return verts, faces


def caixa(minimo, maximo, canto, cortes=()):
    """Caixa fechada com linhas perto das quinas, que a suavização arredonda.

    cortes são alturas (z) extras, para depois poder curvar a caixa."""
    eixos = []
    for a, b in zip(minimo, maximo):
        c = min(canto, (b - a) * 0.3)
        eixos.append([a, a + c, b - c, b])
    c0, c1 = eixos[2][1], eixos[2][2]
    eixos[2] = sorted(eixos[2] + [z for z in cortes if c0 < z < c1])

    verts, numero, faces = [], {}, []

    def v(indice):
        if indice not in numero:
            numero[indice] = len(verts)
            verts.append(tuple(eixos[k][indice[k]] for k in range(3)))
        return numero[indice]

    for k in range(3):
        p, q = (k + 1) % 3, (k + 2) % 3
        for lado in (0, len(eixos[k]) - 1):
            for i in range(len(eixos[p]) - 1):
                for j in range(len(eixos[q]) - 1):
                    face = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        indice = [0, 0, 0]
                        indice[k], indice[p], indice[q] = lado, i + di, j + dj
                        face.append(v(tuple(indice)))
                    faces.append(tuple(face) if lado else tuple(reversed(face)))
    return verts, faces


def juntar(partes):
    """Une partes (vértices, faces, material) em uma malha só. O material é um índice
    para a parte toda ou uma lista com o índice de cada face.

    Devolve (vértices, faces, índice do material de cada face)."""
    verts, faces, indices = [], [], []
    for v, f, material in partes:
        inicio = len(verts)
        verts += v
        faces += [tuple(i + inicio for i in face) for face in f]
        indices += material if isinstance(material, list) else [material] * len(f)
    return verts, faces, indices
