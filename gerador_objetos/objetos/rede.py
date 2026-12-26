# SPDX-License-Identifier: GPL-3.0-or-later
from math import pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_madeira, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..geometria import curva, dar_espessura, faces_da_grade
from ..pecas import corda, rosca_de_frente

PANO, LISTRA, LISTRA_2, CORDAO, APOIO, METAL = range(6)


def criar_geometria(apoio, distancia, gancho, folga, largura, varanda):
    m = Montagem()
    d = distancia / 2
    folga = min(folga, gancho - 0.25)
    fim = 0.74  # parte da distância que o pano ocupa

    def desce(x):
        """Altura do meio da rede em cada ponto."""
        t = x / d
        return gancho - folga * (1 - abs(t) ** 2.1)

    # O pano é largo e fundo no meio e se junta em pregas nas pontas.
    colunas, linhas = 45, 37
    aberta = largura * 0.34

    def lugar(t, u):
        """Ponto do pano: t de -1 a 1 no comprimento e u de -1 a 1 na largura."""
        x = d * fim * t
        k = abs(t)
        meia = curva(((0, aberta), (0.5, aberta * 0.86), (0.85, aberta * 0.4), (1, 0.13)), k)
        fundo = curva(((0, 0.24), (0.5, 0.2), (0.85, 0.09), (1, 0.025)), k) * largura / 1.4
        prega = curva(((0, 0.0), (0.45, 0.003), (0.8, 0.013), (1, 0.02)), k) * min(1.0,
                                                                                   largura / 1.3)
        z = desce(x) + fundo * (abs(u) ** 2.2 - 0.15) + prega * sin(pi * 9 * u)
        # A beira da ponta é curva: o meio fica um pouco mais para dentro.
        x -= d * 0.05 * t * k ** 3 * (1 - u * u)
        return x, meia * u, z

    pontos = [lugar(2 * i / (linhas - 1) - 1, 2 * j / (colunas - 1) - 1) for i in range(linhas)
              for j in range(colunas)]
    verts, faces = dar_espessura(pontos, [0.0045] * len(pontos), faces_da_grade(linhas, colunas))
    desenho = (PANO, PANO, PANO, LISTRA, LISTRA, PANO, LISTRA_2, PANO, LISTRA, PANO, PANO)
    cores = [desenho[j % len(desenho)] for _ in range(linhas - 1) for j in range(colunas - 1)] * 2
    m.partes.append((verts, faces, cores + [PANO] * (len(faces) - len(cores))))

    if varanda:
        # Babado de renda pendurado nas duas beiras, com franjas.
        n = 61
        alturas = (0.0, 0.015, 0.06, 0.11, 0.155, 0.17)
        for s in (-1, 1):
            linha = []
            for h in alturas:
                for i in range(n):
                    t = (2 * i / (n - 1) - 1) * 0.9
                    x, y, z = lugar(t, s)
                    solto = 0.012 * sin(i * 0.9) * h / 0.17
                    bico = 0.018 * abs(sin(pi * i / 5)) if h > 0.16 else 0.0
                    linha.append((x, y + s * (0.004 + solto + 0.02 * (h / 0.17) ** 0.5),
                                  z - h - bico + 0.002))
            verts, faces = dar_espessura(linha, [0.002] * len(linha),
                                         faces_da_grade(len(alturas), n))
            m.partes.append((verts, faces, PANO))
            for i in range(0, n, 2):
                x, y, z = linha[(len(alturas) - 1) * n + i]
                corda(m, [(x, y, z + 0.004), (x, y, z - 0.03), (x, y, z - 0.06)],
                      [0.0022, 0.004, 0.0028], LISTRA, 6)

    # Punhos: os cordões que juntam cada ponta em uma argola.
    for s in (-1, 1):
        ax = s * (d - 0.05)
        az = gancho - 0.035
        for i in range(11):
            u = -0.94 + 1.88 * i / 10
            x, y, z = lugar(s, u)
            corda(m, [(x - s * 0.012, y, z), (x + (ax - x) * 0.35, y * 0.72, z + (az - z) * 0.38),
                      (x + (ax - x) * 0.72, y * 0.3, z + (az - z) * 0.75), (ax, y * 0.06, az)],
                      0.0032, CORDAO,
                  6)
        corda(m, [(ax - s * 0.05, 0.0, az - 0.018), (ax - s * 0.01, 0.0, az - 0.002),
                  (ax + s * 0.012, 0.0,
                                                                                     az + 0.004)],
                                                                                     0.014,
              CORDAO, 12)
        rosca_de_frente(m, 0.024, 0.0045, ax + s * 0.03, 0.0, gancho - 0.028, METAL, 24)
        # Gancho preso no apoio.
        corda(m, [(s * (d - 0.02), 0.0, gancho - 0.012), (s * (d + 0.0), 0.0, gancho - 0.006),
                  (s * (d + 0.03), 0.0, gancho), (s * (d + 0.07), 0.0, gancho)], 0.006, METAL, 10)
    if apoio == 'POSTES':
        for s in (-1, 1):
            x = s * (d + 0.105)
            m.disco([(0.02, 0.0), (0.056, 0.0), (0.056, 0.03), (0.05, gancho * 0.5),
                     (0.048, gancho + 0.26), (0.042, gancho + 0.3), (0.018, gancho + 0.305)], x,
                     0.0, 0.0,
                    APOIO, lados=28)
    elif apoio == 'SUPORTE':
        # Arco no chão, com dois pés atravessados.
        r = 0.035
        x1 = d + 0.085
        pontos = [(-x1, 0.0, gancho + 0.05), (-x1 * 0.97, 0.0, gancho * 0.75),
                  (-x1 * 0.86, 0.0, gancho * 0.38),
                  (-x1 * 0.66, 0.0, 0.17), (-x1 * 0.38, 0.0, 0.085), (0.0, 0.0, 0.075)]
        corda(m, pontos + [(-x, y, z) for x, y, z in reversed(pontos[:-1])], r, APOIO, 16)
        for s in (-1, 1):
            x = s * x1 * 0.42
            corda(m, [(x, -0.55, 0.03), (x, 0.0, 0.045), (x, 0.55, 0.03)], 0.03, APOIO, 14)
            m.disco([(0.02, 0.0), (0.045, 0.0), (0.045, 0.02), (0.02, 0.03)], x, -0.5, 0.0, METAL,
                    lados=20)
            m.disco([(0.02, 0.0), (0.045, 0.0), (0.045, 0.02), (0.02, 0.03)], x, 0.5, 0.0, METAL,
                    lados=20)
    else:
        for s in (-1, 1):
            m.partes.append(placa_de_parede(s, d + 0.07, gancho))
    return m.terminar()


def placa_de_parede(s, x, z):
    """Chapinha redonda por onde o gancho entra na parede."""
    p = Montagem()
    p.disco([(0.012, 0.0), (0.03, 0.0), (0.031, 0.003), (0.028, 0.007), (0.01, 0.008)], 0.0, 0.0,
            0.0, METAL, lados=24)
    verts, faces, material = p.partes[0]
    # O disco fica de pé, com as costas para fora.
    if s > 0:
        return [(x - h, b, z + a) for a, b, h in verts], faces, material
    return [(-x + h, a, z + b) for a, b, h in verts], faces, material


class MESH_OT_objetos_rede(ObjetoBase, bpy.types.Operator):
    """Adiciona uma rede de descanso na posição do cursor 3D, que marca o chão"""
    bl_idname = "mesh.objetos_rede"
    bl_label = "Rede"

    icone = 'MOD_CLOTH'
    grupos = (("Rede", ("apoio", "distancia", "gancho", "folga", "largura", "varanda")),)

    apoio: EnumProperty(name="Apoio", items=(
        ('SUPORTE', "Suporte de chão", ""), ('POSTES', "Dois postes", ""),
        ('GANCHOS', "Só os ganchos", "Para prender em paredes")))
    distancia: medida("Distância entre ganchos", 3.0, 2.2, 4)
    gancho: medida("Altura dos ganchos", 1.45, 1.0, 2.2)
    folga: medida("Quanto ela desce", 0.95, 0.4, 1.4)
    largura: medida("Largura do pano", 1.4, 0.8, 1.8)
    varanda: BoolProperty(name="Varanda", description="Babado de renda nas beiras", default=True)
    cor: prop_cor((0.72, 0.67, 0.55, 1.0))
    cor_listra: prop_cor((0.5, 0.13, 0.06, 1.0), "Cor da listra")
    cor_listra_2: prop_cor((0.07, 0.2, 0.26, 1.0), "Cor da outra listra")
    cor_apoio: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor do apoio")
    acabamento = ("cor", "cor_listra", "cor_listra_2", "cor_apoio", "suavizacao")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.apoio, self.distancia, self.gancho, self.folga, self.largura,
                               self.varanda)

    def materiais(self):
        veio = 'Z' if self.apoio == 'POSTES' else 'X'
        return [criar_tecido("Rede", self.cor, 400.0),
                criar_tecido("Listra", self.cor_listra, 400.0),
                criar_tecido("Outra listra", self.cor_listra_2, 400.0),
                criar_tecido("Cordão", self.cor, 900.0),
                criar_madeira("Madeira", self.cor_apoio, veio),
                criar_material("Metal", (0.5, 0.5, 0.5, 1.0), metalico=1.0, rugosidade=0.3)]
