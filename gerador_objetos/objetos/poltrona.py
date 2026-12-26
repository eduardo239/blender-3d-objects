# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..geometria import almofada, curva, inclinar, travesseiro
from ..moveis import pe_palito

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, TECIDO, ENFEITE = range(5)


def caminho_em_u(rx, ry, frente, folga, passos=12):
    """Contorno em U aberto para a frente: (x, y, nx, ny, t), da direita para a esquerda.

    A parte de trás é meia elipse que encosta em y = 0. folga encolhe o contorno."""
    pontos = [(rx - folga, frente + (-ry - frente) * k, 1.0, 0.0, 0.2 * k)
              for k in (0.0, 0.35, 0.7)]
    for i in range(passos + 1):
        a = pi * i / passos
        nx, ny = cos(a) * ry, sin(a) * rx
        tam = (nx * nx + ny * ny) ** 0.5
        nx, ny = nx / tam, ny / tam
        pontos.append((rx * cos(a) - folga * nx, -ry + ry * sin(a) - folga * ny, nx, ny,
                       0.2 + 0.6 * i / passos))
    pontos += [(-rx + folga, frente + (-ry - frente) * k, -1.0, 0.0, 1 - 0.2 * k)
               for k in (0.7, 0.35, 0.0)]
    return pontos


def criar_concha(m, largura, profundidade, altura, assento):
    """Poltrona de encosto curvo, que vira braço dos dois lados."""
    pe = assento * 0.42
    grosso = min(0.1, largura * 0.14)
    rx, ry = largura / 2, min(largura / 2, profundidade * 0.6)
    p = profundidade
    braco = min(assento + 0.2, altura - 0.05)
    alturas = ((0.0, braco - 0.02), (0.18, braco), (0.38, altura - 0.02), (0.5, altura),
               (0.62, altura - 0.02), (0.82, braco), (1.0, braco - 0.02))
    z0 = pe
    caminho = caminho_em_u(rx, ry, -p + 0.05, grosso / 2)
    aneis = []
    ultimo = len(caminho) - 1
    secao = [(cos(a), sin(a)) for a in (2 * pi * (k + 0.5) / 16 for k in range(16))]

    def anel(ponto, escala, avanco):
        x, y, nx, ny, t = ponto
        topo = curva(alturas, t)
        meia, alta = grosso / 2 * escala, (topo - z0) / 2 - grosso / 2 * (1 - escala)
        saida = []
        for c, s in secao:
            # Retângulo de cantos bem redondos: parte reta mais um arco.
            u = c * meia
            v = s * meia * 0.95 + (alta - meia * 0.95) * (1 if s > 0 else -1)
            # A concha abre um pouco para fora na parte de cima.
            abre = 0.035 * ((v + alta) / (2 * alta)) ** 1.5
            saida.append((x + nx * (u + abre) + avanco[0], y + ny * (u + abre) + avanco[1],
                          (topo + z0) / 2 + v))
        return saida

    r = grosso / 2
    for q in (0.35, 0.8):
        aneis.append(anel(caminho[0], q, (0.0, -r * (1 - q * q) ** 0.5)))
    aneis += [anel(ponto, 1.0, (0.0, 0.0)) for ponto in caminho]
    for q in (0.8, 0.35):
        aneis.append(anel(caminho[ultimo], q, (0.0, -r * (1 - q * q) ** 0.5)))
    # Cada anel gira de fora para dentro ao contrário do caminho.
    m.aneis([list(reversed(a)) for a in aneis], TECIDO)

    def assentar(camadas):
        """Bloco com o contorno de dentro da concha: (folga, z)."""
        blocos = []
        for folga, z in camadas:
            linha = [(x, y, z)
                     for x, y, *_ in caminho_em_u(rx, ry, -p + folga, grosso * 0.8 + folga)]
            x0, yf = linha[0][0], linha[0][1]
            linha += [(-x0 * (1 - 2 * k / 6), yf, z) for k in range(1, 6)]
            blocos.append(linha)
        m.aneis(blocos, TECIDO)

    meio = pe + (assento - pe) * 0.42
    assentar([(0.12, pe), (0.02, pe), (0.004, pe + 0.012), (0.0, pe + 0.03), (0.0, meio - 0.02),
              (0.012, meio), (0.12, meio)])
    assentar([(0.12, meio - 0.002), (0.02, meio - 0.002), (0.002, meio + 0.012),
              (-0.006, meio + 0.035), (-0.006, assento - 0.035), (0.004, assento - 0.012),
              (0.03, assento), (0.12, assento + 0.012), (0.2, assento + 0.014)])
    for s in (-1, 1):
        for y, sy in ((-p + 0.12, -1), (-0.14, 1)):
            pe_palito(m, s * (rx - 0.13 if sy < 0 else rx * 0.62), y, 0.0, pe + 0.012, 0.02,
                      s * 0.05, sy * 0.045)


def criar_de_madeira(m, largura, profundidade, altura, assento):
    """Poltrona com estrutura de madeira aparente e almofadas soltas."""
    meio, p = largura / 2, profundidade
    t = 0.035
    braco = min(assento + 0.2, altura - 0.08)
    base = assento - 0.14
    for s in (-1, 1):
        x0, x1 = sorted((s * meio, s * (meio - t)))
        m.caixa((x0, -p + 0.03, 0.0), (x1, -p + 0.03 + t * 1.2, braco - 0.015), MADEIRA_Z, 0.008)
        m.caixa((x0, -0.16, 0.0), (x1, -0.16 + t * 1.2, braco - 0.015), MADEIRA_Z, 0.008)
        a, b = sorted((s * (meio + 0.012), s * (meio - 0.058)))
        m.caixa((a, -p, braco - 0.018), (b, -0.05, braco + 0.01), MADEIRA_Y, 0.009)
        m.caixa((x0 + 0.004, -p + 0.05, base - 0.055), (x1 - 0.004, -0.14, base), MADEIRA_Y, 0.006)
    dentro = meio - t * 0.8
    for y in (-p + 0.045, -0.15):
        m.caixa((-dentro, y, base - 0.05), (dentro, y + 0.024, base - 0.005), MADEIRA_X, 0.005)
    for i in range(5):  # ripas embaixo do assento
        y = -p + 0.1 + (p - 0.32) * i / 4
        m.caixa((-dentro, y, base - 0.02), (dentro, y + 0.05, base - 0.004), MADEIRA_X, 0.003)

    # Encosto deitado: dois montantes, travessas e a almofada.
    deita = radians(14)
    yb, zb = -0.17, base
    livre = meio - t - 0.012
    encosto = Montagem()
    for s in (-1, 1):
        a, b = sorted((s * livre, s * (livre - 0.028)))
        encosto.caixa((a, yb, zb - 0.03), (b, yb + 0.026, altura), MADEIRA_Z, 0.006)
    n = 4
    for i in range(n):
        z = zb + 0.12 + (altura - 0.05 - zb - 0.12) * i / (n - 1)
        encosto.caixa((-livre + 0.02, yb + 0.004, z), (livre - 0.02, yb + 0.02, z + 0.045),
                      MADEIRA_X, 0.004)
    alto = altura + 0.03 - assento
    encosto.partes.append((*almofada((-livre + 0.004, yb - 0.135, assento + 0.004),
                                     (livre - 0.004, yb - 0.001, assento + alto), 0.05, 0.02, 1),
                           TECIDO))
    m.partes += [(inclinar(v, deita, yb, zb), f, mat) for v, f, mat in encosto.partes]
    m.almofada((-livre + 0.002, -p + 0.012, base - 0.003), (livre - 0.002, -0.17, assento), 0.05,
               TECIDO, 0.018)


def criar_geometria(tipo, largura, profundidade, altura, assento, solta, puff):
    m = Montagem()
    altura = max(altura, assento + 0.3)
    if tipo == 'CONCHA':
        criar_concha(m, largura, profundidade, altura, assento)
        # O encosto abre para trás; o recuo mantém a poltrona antes da parede.
        m.partes = [([(x, y - 0.025, z) for x, y, z in v], f, mat) for v, f, mat in m.partes]
        recuo = min(0.1, largura * 0.14) + 0.12
    else:
        criar_de_madeira(m, largura, profundidade, altura, assento)
        recuo = 0.36
    if solta:
        w = min(0.46, largura * 0.52)
        verts, faces = travesseiro(w, min(0.32, altura - assento), 0.14)
        verts = inclinar([(x, y - recuo, z + assento + 0.012) for x, y, z in verts], radians(20),
                         -recuo, assento)
        m.partes.append((verts, faces, ENFEITE))
    if puff:
        r, y = min(0.27, largura * 0.34), -profundidade - 0.42
        topo, pe = assento - 0.03, assento * 0.36
        m.disco([(r * 0.4, pe), (r * 0.93, pe), (r * 0.98, pe + 0.012), (r, pe + 0.04),
                 (r, topo - 0.05), (r * 0.985, topo - 0.02), (r * 0.9, topo - 0.003),
                 (r * 0.6, topo + 0.008), (r * 0.2, topo + 0.01)], 0.0, y, 0.0, TECIDO, lados=40)
        for i in range(4):
            c, s = cos(pi / 4 + pi / 2 * i), sin(pi / 4 + pi / 2 * i)
            pe_palito(m, r * 0.66 * c, y + r * 0.66 * s, 0.0, pe + 0.01, 0.018, 0.035 * c,
                      0.035 * s)
    return m.terminar()


class MESH_OT_objetos_poltrona(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma poltrona na posição do cursor 3D"""
    bl_idname = "mesh.objetos_poltrona"
    bl_label = "Poltrona"

    icone = 'MOD_CURVE'
    veios = 'XYZXX'
    grupos = (
        ("Poltrona", ("tipo", "largura", "profundidade", "altura", "assento")),
        ("Extras", ("solta", "puff")),
    )

    tipo: EnumProperty(name="Tipo", items=(
        ('CONCHA', "Concha", "Encosto curvo que vira braço"),
        ('MADEIRA', "Braços de madeira", "Estrutura aparente com almofadas")))
    largura: medida("Largura", 0.78, 0.6, 1.1)
    profundidade: medida("Profundidade", 0.8, 0.65, 1.1)
    altura: medida("Altura", 0.84, 0.65, 1.2)
    assento: medida("Altura do assento", 0.43, 0.34, 0.55)
    solta: BoolProperty(name="Almofada solta", default=True)
    puff: BoolProperty(name="Puff para os pés", default=False)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_tecido: prop_cor((0.12, 0.22, 0.2, 1.0), "Cor do tecido")
    cor_enfeite: prop_cor((0.6, 0.42, 0.22, 1.0), "Cor da almofada solta")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=2, min=0, max=3)

    @property
    def acabamento(self):
        return ("cor_tecido", *(("cor_enfeite",) if self.solta else ()), *super().acabamento)

    def gerar(self):
        return criar_geometria(self.tipo, self.largura, self.profundidade, self.altura,
                               self.assento, self.solta, self.puff)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_tecido("Tecido da poltrona", self.cor_tecido),
            criar_tecido("Tecido da almofada", self.cor_enfeite, 700.0),
        ]
