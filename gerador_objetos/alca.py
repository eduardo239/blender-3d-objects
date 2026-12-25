# SPDX-License-Identifier: GPL-3.0-or-later
"""Corpo redondo com alça soldada, usado pela caneca e pela jarra."""

from math import asin, cos, pi, sin

PASSOS_ALCA = 14  # quantidade de trechos ao longo da curva da alça

# Contorno da seção da alça, em (largura, altura), de -1 a 1. São os 8 vértices
# em volta de um bloco de 2 x 2 faces da parede, onde a alça é soldada.
SECAO_ALCA = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]


def girar_com_alca(perfil, linha_baixo, linha_alto, alca_prof, alca_larg, alca_esp,
                   segmentos):
    """Gira o perfil (raio, z) e solda uma alça, tudo em uma malha única e fechada.

    A alça fica do lado +X e ocupa três linhas do perfil em cada ponta, a partir
    de linha_baixo e de linha_alto. As linhas de fora distam alca_esp / 2 do meio."""
    meia_esp = alca_esp / 2
    raio_baixo, z_baixo = perfil[linha_baixo + 1]
    raio_alto, z_alto = perfil[linha_alto + 1]

    # 1. Colunas. As três primeiras ficam na alça e seguem a largura dela.
    abertura = asin(alca_larg / 2 / min(raio_baixo, raio_alto))
    angulos = [-abertura, 0.0, abertura]
    resto = 2 * pi - 2 * abertura
    angulos += [abertura + resto * i / (segmentos - 2) for i in range(1, segmentos - 2)]

    verts = [(r * cos(a), r * sin(a), z) for r, z in perfil for a in angulos]

    def v(linha, coluna):
        return linha * segmentos + coluna % segmentos

    # 2. Faces do corpo, deixando dois buracos de 2 x 2 faces para a alça.
    buracos = {(linha + i, j) for linha in (linha_baixo, linha_alto)
               for i in range(2) for j in range(2)}
    faces = [(v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j))
             for i in range(len(perfil) - 1) for j in range(segmentos)
             if (i, j) not in buracos]
    faces.append(tuple(v(0, j) for j in reversed(range(segmentos))))
    faces.append(tuple(v(len(perfil) - 1, j) for j in range(segmentos)))

    # 3. Alça: um tubo que vai do buraco de cima ao de baixo.
    def ponto(t):
        # Meia superelipse: sai da parede na horizontal e volta na horizontal.
        s, c = max(sin(t), 0.0), cos(t)
        lado = abs(c) ** 0.8 * (1 if c >= 0 else -1)  # 1 em cima, -1 embaixo
        x = ((raio_alto + raio_baixo) / 2 + (raio_alto - raio_baixo) / 2 * lado
             + (alca_prof - meia_esp) * s ** 0.8)
        z = (z_alto + z_baixo) / 2 + (z_alto - z_baixo) / 2 * lado
        return x, z

    aneis = [[v(linha_alto + 1 + h, 1 + w) for w, h in SECAO_ALCA]]
    for i in range(1, PASSOS_ALCA):
        t = pi * i / PASSOS_ALCA
        x, z = ponto(t)
        x0, z0 = ponto(t - 0.01)
        x1, z1 = ponto(t + 0.01)
        dx, dz = x1 - x0, z1 - z0
        tam = (dx * dx + dz * dz) ** 0.5
        nx, nz = -dz / tam, dx / tam  # aponta para fora da curva
        inicio = len(verts)
        for w, h in SECAO_ALCA:
            canto = 0.92 if w and h else 1.0
            desloc = h * meia_esp * canto
            verts.append((x + nx * desloc, w * alca_larg / 2 * canto, z + nz * desloc))
        aneis.append(list(range(inicio, inicio + 8)))
    # Embaixo a alça chega de cabeça para baixo, por isso a altura é invertida.
    aneis.append([v(linha_baixo + 1 - h, 1 + w) for w, h in SECAO_ALCA])

    for a, b in zip(aneis, aneis[1:]):
        for k in range(8):
            m = (k + 1) % 8
            faces.append((a[k], a[m], b[m], b[k]))

    # 4. O vértice do meio de cada buraco ficou sem uso: remove e renumera.
    sobras = {v(linha_baixo + 1, 1), v(linha_alto + 1, 1)}
    usados = [i for i in range(len(verts)) if i not in sobras]
    novo = {antigo: i for i, antigo in enumerate(usados)}
    return [verts[i] for i in usados], [tuple(novo[i] for i in f) for f in faces]
