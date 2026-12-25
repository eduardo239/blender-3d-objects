# SPDX-License-Identifier: GPL-3.0-or-later
"""Funções de geometria usadas pelos talheres.

Todo talher é uma chapa: uma grade de pontos deitada, com o cabo começando em
y = 0 e a ponta em y = comprimento, que depois ganha espessura.
"""

from .geometria import dar_espessura

ACO = (0.75, 0.76, 0.78, 1.0)


def intervalo(inicio, fim, passos):
    """Valores igualmente espaçados de inicio até fim, sem incluir fim."""
    return [inicio + (fim - inicio) * i / passos for i in range(passos)]


def arredondar_pontas(y, u, comprimento, arco_cabo, arco_ponta):
    """Recua os cantos (u = -1 e 1) para que as duas pontas fiquem redondas."""
    inicio = max(0.0, 1 - y / (3 * arco_cabo)) ** 2
    fim = max(0.0, 1 - (comprimento - y) / (3 * arco_ponta)) ** 2
    return y + (arco_cabo * inicio - arco_ponta * fim) * u * u


def montar(pontos, espessuras, faces):
    """Dá espessura à chapa, centraliza em Y e apoia o talher em Z = 0."""
    verts, solido = dar_espessura(pontos, espessuras, faces)
    piso = min(p[2] for p in verts)
    meio = (min(p[1] for p in verts) + max(p[1] for p in verts)) / 2
    return [(x, y - meio, z - piso) for x, y, z in verts], solido
