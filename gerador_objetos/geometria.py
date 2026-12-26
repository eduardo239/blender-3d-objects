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
    return caixa_dividida(eixos)


def caixa_dividida(eixos):
    """Caixa fechada, dividida nas posições dadas para cada eixo."""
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


def almofada(minimo, maximo, raio, estufa=0.0, eixo=2):
    """Bloco macio, de cantos redondos. estufa é quanto o meio cresce no eixo dado."""
    centro = [(a + b) / 2 for a, b in zip(minimo, maximo)]
    meio = [(b - a) / 2 for a, b in zip(minimo, maximo)]
    raio = min(raio, *(m * 0.95 for m in meio))
    dentro = [m - raio for m in meio]
    eixos = [[-m, -m + raio * 0.45, -d, -d * 0.4, d * 0.4, d, m - raio * 0.45, m]
             for m, d in zip(meio, dentro)]
    verts, faces = caixa_dividida(eixos)
    p, q = (eixo + 1) % 3, (eixo + 2) % 3
    novos = []
    for vert in verts:
        base = [max(-d, min(d, k)) for k, d in zip(vert, dentro)]
        sobra = [k - b for k, b in zip(vert, base)]
        tam = sum(s * s for s in sobra) ** 0.5
        ponto = [b + s / tam * raio for b, s in zip(base, sobra)]
        cresce = (1 - (ponto[p] / meio[p]) ** 2) * (1 - (ponto[q] / meio[q]) ** 2)
        ponto[eixo] += ponto[eixo] / meio[eixo] * estufa * cresce
        novos.append(tuple(c + k for c, k in zip(centro, ponto)))
    return novos, faces


def placa(retangulos, furos, z0, z1, canto):
    """Chapa única com o contorno da união dos retângulos (x0, y0, x1, y1), com furos."""
    def linhas(k):
        valores = sorted(valor + d for r in retangulos + furos for valor in (r[k], r[k + 2])
                         for d in (-canto, 0, canto))
        unicos = [valores[0]]
        for valor in valores[1:]:
            if valor - unicos[-1] > canto * 0.01:
                unicos.append(valor)
        return unicos

    def dentro(x, y, r):
        return r[0] < x < r[2] and r[1] < y < r[3]

    xs, ys = linhas(0), linhas(1)
    celulas = set()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if (any(dentro(x, y, r) for r in retangulos)
                    and not any(dentro(x, y, f) for f in furos)):
                celulas.add((i, j))

    canto_z = min(canto, (z1 - z0) * 0.3)
    zs = [z0, z0 + canto_z, z1 - canto_z, z1]
    verts, numero, faces = [], {}, []

    def v(i, j, k):
        if (i, j, k) not in numero:
            numero[i, j, k] = len(verts)
            verts.append((xs[i], ys[j], zs[k]))
        return numero[i, j, k]

    for i, j in sorted(celulas):
        quina = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        faces.append(tuple(v(a, b, 3) for a, b in quina))
        faces.append(tuple(v(a, b, 0) for a, b in reversed(quina)))
        vizinhos = [(i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j)]
        for lado, vizinho in enumerate(vizinhos):
            if vizinho not in celulas:
                a, b = quina[lado], quina[(lado + 1) % 4]
                for k in range(3):
                    faces.append((v(*a, k), v(*b, k), v(*b, k + 1), v(*a, k + 1)))
    return verts, faces


def placa_em_pe(retangulos, furos, y0, y1, canto):
    """Como placa(), mas em pé: os retângulos são (x0, z0, x1, z1), entre y0 e y1."""
    verts, faces = placa(retangulos, furos, -y1, -y0, canto)
    return [(x, -h, z) for x, z, h in verts], faces


def virar(verts, angulo, x=0.0, y=0.0):
    """Gira os pontos em torno do eixo Z e depois os desloca."""
    c, s = cos(angulo), sin(angulo)
    return [(a * c - b * s + x, a * s + b * c + y, z) for a, b, z in verts]


def inclinar(verts, angulo, y, z):
    """Gira os pontos em torno do eixo X que passa por (y, z), deitando para trás."""
    c, s = cos(angulo), sin(angulo)
    return [(a, y + (b - y) * c + (h - z) * s, z + (h - z) * c - (b - y) * s) for a, b, h in verts]


def ligar_aneis(aneis, fechado=False):
    """Fecha um sólido ligando anéis com o mesmo número de pontos.

    fechado liga o último anel ao primeiro, como em um assento, que é furado no meio."""
    n = len(aneis[0])
    verts = [p for anel in aneis for p in anel]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
             for i in range(len(aneis) - 1) for k in range(n)]
    fim = (len(aneis) - 1) * n
    if fechado:
        faces += [(fim + k, fim + (k + 1) % n, (k + 1) % n, k) for k in range(n)]
    else:
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range(fim, fim + n)))
    return verts, faces


def anel_retangular(x, y, meio_x, meio_y, raio, z):
    """Anel de 20 pontos em forma de retângulo com cantos redondos, para ligar_aneis()."""
    raio = min(raio, meio_x * 0.9, meio_y * 0.9)
    pontos = []
    for quadrante, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(5):
            a = pi / 2 * (quadrante + i / 4)
            pontos.append((x + sx * (meio_x - raio) + raio * cos(a),
                           y + sy * (meio_y - raio) + raio * sin(a), z))
    return pontos


def cano(pontos, raio, lados=10):
    """Cano que segue pontos (y, z) em um plano de x constante: ((x, y, z), ...)."""
    aneis = []
    for i, (x, y, z) in enumerate(pontos):
        _, y0, z0 = pontos[max(i - 1, 0)]
        _, y1, z1 = pontos[min(i + 1, len(pontos) - 1)]
        tam = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
        ny, nz = (z1 - z0) / tam, -(y1 - y0) / tam
        aneis.append([(x + raio * cos(a), y + ny * raio * sin(a), z + nz * raio * sin(a))
                      for a in (2 * pi * k / lados for k in range(lados))])
    return ligar_aneis(aneis)


def suavizar_caminho(pontos, passos=5):
    """Curva (Catmull-Rom) que passa por todos os pontos (x, y, z)."""
    caminho = []
    for i in range(len(pontos) - 1):
        a, b = pontos[max(i - 1, 0)], pontos[i]
        c, d = pontos[i + 1], pontos[min(i + 2, len(pontos) - 1)]
        for t in (k / passos for k in range(passos)):
            caminho.append(tuple(
                0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t
                       + (3 * q - p - 3 * r + s) * t ** 3)
                for p, q, r, s in zip(a, b, c, d)))
    return caminho + [pontos[-1]]


def haste(pontos, lado, largura, grossura, lados=12):
    """Barra de seção oval ao longo de um caminho plano, como uma alça ou um bico.

    lado é o vetor unitário perpendicular ao plano do caminho; a largura é medida
    nele. Largura e grossura podem ser um número ou uma lista, uma por ponto."""
    n = len(pontos)
    larguras = largura if isinstance(largura, list) else [largura] * n
    grossuras = grossura if isinstance(grossura, list) else [grossura] * n
    # Anéis extras junto às pontas, que a suavização encurtaria.
    secoes = list(zip(pontos, larguras, grossuras))
    for i, j in ((0, 1), (-1, -2)):
        p, q = secoes[i], secoes[j]
        perto = (tuple(a + (b - a) * 0.1 for a, b in zip(p[0], q[0])),
                 p[1] + (q[1] - p[1]) * 0.1, p[2] + (q[2] - p[2]) * 0.1)
        secoes.insert(1 if i == 0 else len(secoes) - 1, perto)

    aneis = []
    for i, (centro, larg, gros) in enumerate(secoes):
        antes, depois = secoes[max(i - 1, 0)][0], secoes[min(i + 1, len(secoes) - 1)][0]
        t = [b - a for a, b in zip(antes, depois)]
        tam = sum(k * k for k in t) ** 0.5
        t = [k / tam for k in t]
        u = (lado[1] * t[2] - lado[2] * t[1], lado[2] * t[0] - lado[0] * t[2],
             lado[0] * t[1] - lado[1] * t[0])
        aneis.append([tuple(c + a * gros / 2 * cos(g) + b * larg / 2 * sin(g)
                            for c, a, b in zip(centro, u, lado))
                      for g in (2 * pi * k / lados for k in range(lados))])
    return ligar_aneis(aneis)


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


def travesseiro(largura, altura, grossura, divisoes=12):
    """Almofada solta em pé, de frente para -Y, com costura fina na borda e bicos nos cantos.

    Fica centrada em x e y, com a base em z = 0."""
    n = divisoes
    verts, numero = [], {}

    def v(i, j, lado):
        chave = (i, j, 0 if i in (0, n) or j in (0, n) else lado)
        if chave not in numero:
            u, w = (sin(pi / 2 * (2 * k / n - 1)) for k in (i, j))
            cheio = ((1 - u ** 4) * (1 - w ** 4)) ** 0.5
            x = largura / 2 * u * (1 - 0.07 * (1 - w * w) * u * u)
            z = altura / 2 * w * (1 - 0.07 * (1 - u * u) * w * w)
            numero[chave] = len(verts)
            verts.append((x, lado * grossura / 2 * cheio if chave[2] else 0.0, z + altura / 2))
        return numero[chave]

    faces = []
    for i in range(n):
        for j in range(n):
            quina = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            faces.append(tuple(v(a, b, -1) for a, b in quina))
            faces.append(tuple(v(a, b, 1) for a, b in reversed(quina)))
    return verts, faces
