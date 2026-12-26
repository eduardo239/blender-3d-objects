# SPDX-License-Identifier: GPL-3.0-or-later
"""Peças usadas por objetos da casa toda: tubos em qualquer direção, panos e molduras."""

from math import cos, pi, sin

from .cozinha import rosca
from .geometria import caixa, dar_espessura, faces_da_grade, ligar_aneis


def corda(m, pontos, raio, material, lados=8):
    """Tubo que segue pontos em qualquer direção do espaço.

    raio é um número ou uma lista, um por ponto."""
    raios = raio if isinstance(raio, list) else [raio] * len(pontos)
    secoes = list(zip(pontos, raios))
    # Anéis extras junto às pontas, que a suavização encurtaria.
    for i, j in ((0, 1), (-1, -2)):
        p, q = secoes[i], secoes[j]
        perto = (tuple(a + (b - a) * 0.08 for a, b in zip(p[0], q[0])), p[1] + (q[1] - p[1]) * 0.08)
        secoes.insert(1 if i == 0 else len(secoes) - 1, perto)
    aneis, n = [], None
    for i, (centro, r) in enumerate(secoes):
        a, b = secoes[max(i - 1, 0)][0], secoes[min(i + 1, len(secoes) - 1)][0]
        t = [q - p for p, q in zip(a, b)]
        tam = sum(k * k for k in t) ** 0.5
        t = [k / tam for k in t]
        if n is None:
            menor = min(range(3), key=lambda k: abs(t[k]))
            n = [float(k == menor) for k in range(3)]
        # Cada seção aproveita a direção da anterior, para o tubo não torcer.
        d = sum(p * q for p, q in zip(n, t))
        n = [p - q * d for p, q in zip(n, t)]
        tam = sum(k * k for k in n) ** 0.5
        n = [k / tam for k in n]
        u = (t[1] * n[2] - t[2] * n[1], t[2] * n[0] - t[0] * n[2], t[0] * n[1] - t[1] * n[0])
        aneis.append([tuple(c + r * (p * cos(g) + q * sin(g)) for c, p, q in zip(centro, n, u))
                      for g in (2 * pi * k / lados for k in range(lados))])
    m.partes.append((*ligar_aneis(aneis), material))


def rosca_de_frente(m, raio, grossura, x, y, z, material, lados=40):
    """Aro redondo em pé, virado para -Y."""
    aro = type(m)()
    rosca(aro, raio, grossura, 0.0, 0.0, 0.0, material, lados)
    verts, faces, _ = aro.partes[0]
    m.partes.append(([(x + a, y - c, z + b) for a, b, c in verts], faces, material))


def regua(m, p, q, grossura, x0, x1, material, canto=0.002):
    """Tábua entre os pontos p e q, dados em (y, z), que vai de x0 a x1."""
    dy, dz = q[0] - p[0], q[1] - p[1]
    tam = (dy * dy + dz * dz) ** 0.5
    dy, dz = dy / tam, dz / tam
    verts, faces = caixa((x0, 0.0, -grossura / 2), (x1, tam, grossura / 2), canto)
    m.partes.append(([(x, p[0] + u * dy - w * dz, p[1] + u * dz + w * dy) for x, u, w in verts],
                     faces, material))


def prisma(m, contorno, z0, z1, borda, material):
    """Peça chata com o contorno (x, y) dado no sentido anti-horário, com as beiras quebradas."""
    cx = sum(p[0] for p in contorno) / len(contorno)
    cy = sum(p[1] for p in contorno) / len(contorno)
    menor = min(((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 for x, y in contorno)
    k = 1 - min(0.3, borda / menor)
    b = min(borda, (z1 - z0) * 0.3)
    aneis = [[(cx + (x - cx) * s, cy + (y - cy) * s, z) for x, y in contorno]
             for s, z in ((0.5, z0), (k, z0), (1.0, z0 + b), (1.0, z1 - b), (k, z1), (0.5, z1))]
    m.partes.append((*ligar_aneis(aneis), material))


def quinas(cantos, corte):
    """Troca cada canto de um polígono por dois pontos próximos, que seguram a suavização."""
    pontos = []
    for i, p in enumerate(cantos):
        for q in (cantos[i - 1], cantos[(i + 1) % len(cantos)]):
            d = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** 0.5
            t = min(corte / d, 0.4)
            pontos.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return pontos


def moldura(m, fora, dentro, y0, y1, material):
    """Moldura em pé entre dois contornos (x, z) com o mesmo número de pontos.

    Os dois são dados no sentido anti-horário."""
    aneis = []
    for p, q in zip(fora, dentro):
        largura = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** 0.5
        b = min(largura, y1 - y0) * 0.2
        k = b / largura
        aneis.append([(p[0] + (q[0] - p[0]) * t, y, p[1] + (q[1] - p[1]) * t) for t, y in (
            (0.0, y1 - b), (k, y1), (1 - k, y1), (1.0, y1 - b), (1.0, y0 + b), (1 - k, y0), (k, y0),
            (0.0, y0 + b))])
    m.partes.append((*ligar_aneis(aneis, True), material))


def chapa_em_pe(m, contorno, y0, y1, material):
    """Chapa em pé com o contorno (x, z) dado no sentido anti-horário."""
    cx = sum(p[0] for p in contorno) / len(contorno)
    cz = sum(p[1] for p in contorno) / len(contorno)
    aneis = [[(cx + (x - cx) * s, y, cz + (z - cz) * s) for x, z in contorno]
             for s, y in ((0.6, y1), (0.995, y1), (1.0, y1 + (y0 - y1) * 0.3),
                          (1.0, y1 + (y0 - y1) * 0.7), (0.995, y0), (0.6, y0))]
    m.partes.append((*ligar_aneis(aneis), material))


def sobre_barra(y, z, raio, frente, tras):
    """Caminho (y, z) de um pano dobrado sobre uma barra, da ponta da frente à de trás."""
    caminho = [(y - raio, z - frente * t) for t in (1.0, 0.985, 0.9, 0.78, 0.64, 0.5, 0.36, 0.2,
                                                    0.07)]
    caminho += [(y - raio * cos(a), z + raio * sin(a)) for a in (pi * k / 6 for k in range(7))]
    return caminho + [(y + raio, z - tras * t) for t in (0.07, 0.2, 0.36, 0.5, 0.64, 0.78, 0.9,
                                                        0.985, 1.0)]


def pano(m, x0, x1, caminho, onda, material, grossura=0.004, listra=None, faixas=(), semente=0.0):
    """Pano que segue um caminho (y, z) e vai de x0 a x1, com leves ondas.

    faixas são as linhas do caminho que usam o material listra."""
    largura = x1 - x0
    colunas = max(9, min(40, round(largura / 0.025))) + 1
    alto = max(p[1] for p in caminho)
    baixo = min(p[1] for p in caminho)
    pontos = []
    for y, z in caminho:
        cai = (alto - z) / (alto - baixo)
        for j in range(colunas):
            t = j / (colunas - 1)
            fase = 2 * pi * (t * max(1.0, largura / 0.16) + semente)
            encolhe = 1 - 0.05 * cai * (0.5 + 0.5 * sin(semente * 9))
            x = (x0 + x1) / 2 + (t - 0.5) * largura * encolhe
            pontos.append((x, y + onda * cai * sin(fase + 0.8 * cai), z))
    faces = faces_da_grade(len(caminho), colunas)
    verts, solido = dar_espessura(pontos, [grossura] * len(pontos), faces)
    cores = [listra if i in faixas else material for i in range(len(caminho) - 1)
             for _ in range(colunas - 1)] * 2
    m.partes.append((verts, solido, cores + [material] * (len(solido) - len(cores))))
