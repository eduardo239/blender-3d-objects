# SPDX-License-Identifier: GPL-3.0-or-later
"""Mesa e cadeira de jardim, de ripas de madeira com estrutura de metal."""

from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, criar_tecido_fino, medida, prop_cor
from ..cozinha import rosca
from ..eletro import Montagem
from ..geometria import virar
from ..pecas import corda, prisma, quinas, regua

MADEIRA_X, MADEIRA_Y, METAL, LONA = range(4)


def criar_cadeira(m, bracos):
    """Cadeira de frente para -Y, com o assento centrado na origem."""
    w = 0.23
    f = 0.0115
    for s in (-1, 1):
        x = s * w
        # Pé da frente; pé de trás, que continua como encosto.
        corda(m, [(x, -0.235, 0.0), (x, -0.225, 0.2), (x, -0.215, 0.425)], f, METAL, 10)
        corda(m, [(x, 0.29, 0.0), (x, 0.25, 0.2), (x, 0.215, 0.4), (x, 0.225, 0.5), (x, 0.27, 0.7),
                  (x, 0.32, 0.88)], f, METAL, 10)
        corda(m, [(x, -0.218, 0.415), (x, 0.0, 0.41), (x, 0.218, 0.4)], f, METAL, 10)
        if bracos:
            corda(m, [(x, -0.217, 0.41), (x * 1.04, -0.23, 0.52), (x * 1.09, -0.235, 0.62)], f,
                  METAL, 10)
            regua(m, (-0.27, 0.632), (0.245, 0.64), 0.018, min(x * 1.09 - 0.026, x * 1.09 + 0.026),
                  max(x * 1.09 - 0.026, x * 1.09 + 0.026), MADEIRA_Y, 0.005)
    corda(m, [(-w, 0.25, 0.2), (0.0, 0.25, 0.2), (w, 0.25, 0.2)], f * 0.8, METAL, 10)
    corda(m, [(-w, -0.225, 0.2), (0.0, -0.225, 0.2), (w, -0.225, 0.2)], f * 0.8, METAL, 10)
    n = 6
    for i in range(n):
        y = -0.235 + 0.074 * i
        z = 0.428 - 0.017 * i / (n - 1)
        regua(m, (y, z + 0.004), (y + 0.062, z + 0.002), 0.017, -w - 0.018, w + 0.018, MADEIRA_X,
              0.004)
    for i in range(4):
        # As ripas do encosto ficam na frente dos tubos.
        z = 0.52 + 0.092 * i
        y = 0.234 + (z - 0.52) * 0.235
        regua(m, (y - 0.026, z), (y - 0.026 + 0.0175, z + 0.074), 0.016, -w - 0.018, w + 0.018,
              MADEIRA_X, 0.004)


def criar_guarda_sol(m, altura, raio):
    """Haste com a cobertura de oito gomos."""
    corda(m, [(0.0, 0.0, 0.0), (0.0, 0.0, altura * 0.5), (0.0, 0.0, altura + 0.04)], 0.019, METAL,
          14)
    m.disco([(0.06, 0.0), (0.2, 0.0), (0.21, 0.01), (0.2, 0.04), (0.06, 0.06), (0.028, 0.065),
             (0.026, 0.2), (0.01, 0.2)], 0.0, 0.0, 0.0, METAL, lados=36)
    gomos, partes = 8, 6
    lados = gomos * partes
    aneis = []
    cai = raio * 0.36
    niveis = (0.03, 0.12, 0.3, 0.5, 0.7, 0.88, 1.0)
    for dentro in (True, False):
        for t in (reversed(niveis) if dentro else niveis):
            anel = []
            for i in range(lados):
                a = 2 * pi * i / lados
                # Entre uma vareta e outra a lona afunda e a beira fica reta.
                u = (i % partes) / partes
                solto = sin(pi * u)
                r = raio * t * (1 - 0.055 * solto * t)
                z = altura - cai * t ** 1.25 - 0.02 * raio * solto * t - (0.003 if dentro else 0.0)
                anel.append((r * cos(a), r * sin(a), z))
            aneis.append(anel)
    # De baixo no meio, para a beira, e de volta por cima.
    m.aneis(aneis[len(niveis) - 1::-1] + aneis[:len(niveis) - 1:-1], LONA)
    for i in range(gomos):
        a = 2 * pi * i / gomos
        pontos = [(raio * t * cos(a), raio * t * sin(a), altura - cai * t ** 1.25 - 0.009)
                  for t in (0.03, 0.3, 0.6, 0.98)]
        corda(m, pontos, 0.005, METAL, 8)
        meio = pontos[2]
        corda(m, [(0.02 * cos(a), 0.02 * sin(a), altura - cai * 1.35),
                  (meio[0] / 2, meio[1] / 2, (altura - cai * 1.35 + meio[2]) / 2), meio], 0.004,
                  METAL, 8)
    m.disco([(0.012, altura - cai * 1.42), (0.03, altura - cai * 1.42), (0.03, altura - cai * 1.3),
             (0.012, altura - cai * 1.3)], 0.0, 0.0, 0.0, METAL, lados=20)
    m.disco([(0.01, altura + 0.0), (0.03, altura + 0.0), (0.026, altura + 0.02),
             (0.014, altura + 0.05), (0.006, altura + 0.07)], 0.0, 0.0, 0.0, METAL, lados=20)


def criar_mesa(m, formato, comprimento, largura, altura, vazada):
    h, e = altura, 0.022
    ripa, vao = 0.085, 0.008
    furo = 0.03 if vazada else 0.0
    if formato == 'REDONDA':
        r = largura / 2
        ri = r - 0.012
        n = max(3, round((2 * ri + vao) / (ripa + vao)))
        passo = (2 * ri + vao) / n
        for i in range(n):
            y0 = -ri + passo * i
            y1 = y0 + passo - vao
            cantos = []
            # A ponta de cada ripa segue o círculo.
            for s in (1, -1):
                ys = [y0 + (y1 - y0) * k / 4 for k in range(5)]
                lado = [(s * max(0.03, ri * ri - y * y) ** 0.5 if abs(y) < ri else s * 0.12,
                         y) for y in ys]
                cantos += lado if s > 0 else lado[::-1]
            if furo and y0 < furo and y1 > -furo:
                # A ripa do meio é cortada em duas para a haste passar.
                for s in (1, -1):
                    metade = [p for p in cantos if p[0] * s > 0]
                    if s > 0:
                        metade += [(furo, y1), (furo, y0)]
                    else:
                        metade += [(-furo, y0), (-furo, y1)]
                    prisma(m, metade, h - e, h, 0.003, MADEIRA_X)
            else:
                prisma(m, cantos, h - e, h, 0.003, MADEIRA_X)
        rosca(m, r - 0.006, 0.011, 0.0, 0.0, h - e / 2, METAL, 56)
        pes = [(cos(a), sin(a)) for a in (pi / 4 + pi / 2 * i for i in range(4))]
        alcance, abre = r * 0.72, r * 0.78
        travessas = [(-r * 0.55, r * 0.8), (r * 0.55, r * 0.8)]
    else:
        mx, my = comprimento / 2, largura / 2
        n = max(3, round((2 * my + vao) / (ripa + vao)))
        passo = (2 * my + vao) / n
        for i in range(n):
            y0 = -my + passo * i
            y1 = y0 + passo - vao
            pedacos = [(-mx, mx)]
            if furo and y0 < furo and y1 > -furo:
                pedacos = [(-mx, -furo), (furo, mx)]
            for a, b in pedacos:
                prisma(m, quinas([(a, y0), (b, y0), (b, y1), (a, y1)], 0.006), h - e, h, 0.003,
                       MADEIRA_X)
        pes = [(sx * mx * 0.86, sy * my * 0.84) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        alcance, abre = 1.0, 1.0
        travessas = [(-mx * 0.86, my * 0.95), (mx * 0.86, my * 0.95)]
    zt = h - e - 0.013
    for x, b in travessas:
        corda(m, [(x, -b, zt), (x, 0.0, zt), (x, b, zt)], 0.0145, METAL, 10)
    if formato == 'REDONDA':
        # Pés cruzados, com um aro que os trava.
        rosca(m, alcance * 0.5, 0.009, 0.0, 0.0, h * 0.42, METAL, 40)
        rosca(m, alcance, 0.0135, 0.0, 0.0, zt, METAL, 48)
        for c, s in pes:
            corda(m, [(c * abre, s * abre, 0.0), (c * alcance * 0.56, s * alcance * 0.56, h * 0.25),
                      (c * alcance * 0.5, s * alcance * 0.5, h * 0.42),
                      (c * alcance * 0.62, s * alcance * 0.62, h * 0.68),
                      (c * alcance, s * alcance, zt)],
                  0.0145, METAL, 10)
        return
    for x, y in pes:
        corda(m, [(x * 1.05, y * 1.05, 0.0), (x * 1.02, y * 1.02, h * 0.5), (x, y, zt)], 0.017,
              METAL, 10)
    for x, y in (pes[0], pes[1]):
        corda(m, [(x * 1.03, y * 1.03, h * 0.28), (x * 1.03, 0.0, h * 0.28),
                  (x * 1.03, -y * 1.03, h * 0.28)],
              0.011, METAL, 10)
    x = pes[0][0] * 1.03
    corda(m, [(-x, 0.0, h * 0.28), (0.0, 0.0, h * 0.28), (x, 0.0, h * 0.28)], 0.011, METAL, 10)


class DeJardim(ObjetoDeMadeira):
    """O que a mesa e a cadeira têm em comum."""
    veios = 'XYXX'
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_metal: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor do metal")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        return (*super().acabamento, "cor_metal")

    def materiais(self):
        madeiras = self.materiais_de_madeira()
        return [madeiras[0], madeiras[1],
                criar_material("Metal", self.cor_metal, metalico=0.5, rugosidade=0.4)]


class MESH_OT_objetos_mesa_jardim(DeJardim, bpy.types.Operator):
    """Adiciona uma mesa de jardim com cadeiras na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa_jardim"
    bl_label = "Mesa de jardim"

    icone = 'MESH_CIRCLE'

    formato: EnumProperty(name="Formato", items=(
        ('REDONDA', "Redonda", ""), ('RETANGULAR', "Retangular", "")))
    comprimento: medida("Comprimento", 1.5, 1.0, 2.4)
    largura: medida("Largura", 0.9, 0.6, 1.3, "Na mesa redonda, é o diâmetro")
    altura: medida("Altura", 0.73, 0.5, 0.8)
    cadeiras: IntProperty(name="Cadeiras", default=4, min=0, max=8)
    guarda_sol: BoolProperty(name="Guarda-sol", default=False)
    sol_diam: medida("Diâmetro do guarda-sol", 2.4, 1.5, 3.5)
    cor_lona: prop_cor((0.7, 0.66, 0.56, 1.0), "Cor da lona")

    @property
    def grupos(self):
        comprimento = ("comprimento",) if self.formato == 'RETANGULAR' else ()
        sol = ("guarda_sol", *(("sol_diam",) if self.guarda_sol else ()))
        return (("Mesa", ("formato", *comprimento, "largura", "altura")),
                ("Conjunto", ("cadeiras", *sol)))

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_lona",) if self.guarda_sol else ()))

    def lugares(self):
        """Posição (x, y) e direção de cada cadeira."""
        n = self.cadeiras
        if self.formato == 'REDONDA':
            # A volta cresce quando há muitas cadeiras.
            r = max(self.largura / 2 + 0.2, n * 0.62 / (2 * pi))
            return [(r * cos(a), r * sin(a), a - pi / 2)
                    for a in (pi / 4 + 2 * pi * i / max(1, n) for i in range(n))]
        frente = self.largura / 2 + 0.2
        cabeceira = max(self.comprimento, self.largura) / 2 + 0.22
        por_lado = max(1, int(max(self.comprimento, self.largura) / 0.62))
        lugares = []
        for i in range(n):
            if i < 2 * por_lado:
                no_lado = min(por_lado, (n - i % 2 + 1) // 2)
                x = max(self.comprimento, self.largura) * ((i // 2 + 0.5) / no_lado - 0.5) * 0.92
                s = 1 if i % 2 else -1
                lugares.append((x, s * frente, 0.0 if s > 0 else pi))
            elif i < 2 * por_lado + 2:
                s = 1 if i % 2 else -1
                lugares.append((s * cabeceira, 0.0, -s * pi / 2))
        return lugares

    def gerar(self):
        m = Montagem()
        criar_mesa(m, self.formato, max(self.comprimento, self.largura), self.largura, self.altura,
                   self.guarda_sol)
        for x, y, giro in self.lugares():
            c = Montagem()
            criar_cadeira(c, True)
            m.partes += [(virar(v, giro, x, y), f, mat) for v, f, mat in c.partes]
        if self.guarda_sol:
            criar_guarda_sol(m, 2.35, self.sol_diam / 2)
        return m.terminar()

    def materiais(self):
        return [*super().materiais(), criar_tecido_fino("Lona", self.cor_lona, 0.3)]


class MESH_OT_objetos_cadeira_jardim(DeJardim, bpy.types.Operator):
    """Adiciona uma cadeira de jardim na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cadeira_jardim"
    bl_label = "Cadeira de jardim"

    icone = 'SNAP_FACE'
    grupos = (("Cadeira", ("bracos",)),)

    bracos: BoolProperty(name="Braços", default=True)

    def gerar(self):
        m = Montagem()
        criar_cadeira(m, self.bracos)
        return m.terminar()
