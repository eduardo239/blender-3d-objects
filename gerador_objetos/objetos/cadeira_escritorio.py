# SPDX-License-Identifier: GPL-3.0-or-later
from bisect import bisect_left
from math import cos, dist, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_tecido, criar_tecido_fino, medida, prop_cor
from ..eletro import Montagem
from ..geometria import curva, inclinar, ligar_aneis, virar

ESTOFADO, DETALHE, TELA, PLASTICO, METAL = range(5)
LADO = (1.0, 0.0, 0.0)
OVAL = 4.6  # quanto a moldura da tela é quadrada (2 seria uma elipse)


def painel(alto, meia_largura, grossura, frente, nx=14, nz=16, faixa=None, oval=False):
    """Placa estofada em pé, de frente para -Y e com as bordas redondas.

    meia_largura(t) dá metade da largura em cada altura (t de 0 a 1), e frente(u, t) dá
    quanto o ponto avança. faixa é a partir de que u os lados mudam de material, e
    oval encaixa a placa no contorno da moldura."""
    verts, numero, faces, materiais = [], {}, [], []

    def v(i, j, lado):
        chave = (i, j, 0 if i in (0, nx) or j in (0, nz) else lado)
        if chave not in numero:
            u, w = sin(pi / 2 * (2 * i / nx - 1)), sin(pi / 2 * (2 * j / nz - 1))
            if oval and (u or w):
                k = max(abs(u), abs(w)) / (abs(u) ** OVAL + abs(w) ** OVAL) ** (1 / OVAL)
                u, w = u * k, w * k
            t = (w + 1) / 2
            cheio = ((1 - u ** 8) * (1 - w ** 8)) ** 0.5
            # As quinas são arredondadas puxando os cantos para dentro.
            canto = 0 if oval else 1
            x = meia_largura(t) * u * (1 - 0.07 * canto * w ** 8)
            z = alto * (t - 0.035 * canto * w * u ** 8)
            numero[chave] = len(verts)
            verts.append((x, (grossura / 2 * cheio if chave[2] else 0.0) * lado - frente(u, t), z))
        return numero[chave]

    for i in range(nx):
        for j in range(nz):
            u = abs(sin(pi / 2 * (2 * (i + 0.5) / nx - 1)))
            material = DETALHE if faixa and u > faixa else ESTOFADO
            quina = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            faces.append(tuple(v(a, b, -1) for a, b in quina))
            faces.append(tuple(v(a, b, 1) for a, b in reversed(quina)))
            materiais += [material, material]
    return verts, faces, materiais


def aro(pontos, raio_x, raio_y, lados=8):
    """Moldura fechada que passa por pontos quase em pé, no plano XZ."""
    n = len(pontos)
    aneis = []
    for i, p in enumerate(pontos):
        a, b = pontos[i - 1], pontos[(i + 1) % n]
        tx, tz = b[0] - a[0], b[2] - a[2]
        tam = (tx * tx + tz * tz) ** 0.5
        nx, nz = tz / tam, -tx / tam
        aneis.append([(p[0] + nx * raio_x * cos(g), p[1] + raio_y * sin(g),
                       p[2] + nz * raio_x * cos(g))
                      for g in (2 * pi * k / lados for k in range(lados))])
    return ligar_aneis(aneis, True)


def criar_base(m, raio, pes, z):
    """Estrela com rodinhas. z é a altura do topo da estrela."""
    roda = 0.027
    m.disco([(0.012, z - 0.05), (0.03, z - 0.05), (0.034, z - 0.045), (0.036, z - 0.004),
             (0.03, z + 0.004), (0.012, z + 0.004)], 0.0, 0.0, 0.0, PLASTICO, lados=24)
    for i in range(pes):
        braco = Montagem()
        fim = raio - 0.005
        ze = roda * 2 + 0.022
        braco.haste([(0.02, 0.0, z - 0.022), (fim * 0.4, 0.0, z - 0.024),
                     (fim * 0.75, 0.0, (z + ze) / 2 - 0.012), (fim, 0.0, ze)], (0.0, 1.0, 0.0),
                    [0.05, 0.046, 0.043, 0.04, 0.037, 0.034, 0.032, 0.03, 0.028, 0.026],
                    [0.04, 0.038, 0.035, 0.032, 0.029, 0.026, 0.024, 0.022, 0.02, 0.018], PLASTICO,
                    3)
        # Pino, garfo e as duas rodas.
        braco.disco([(0.003, roda), (0.007, roda), (0.007, ze), (0.003, ze)], fim - 0.01, 0.0, 0.0,
                    METAL, lados=12)
        braco.caixa((fim - 0.03, -0.007, roda * 0.9), (fim + 0.012, 0.007, roda * 2 + 0.006),
                    PLASTICO, 0.004)
        for s in (-1, 1):
            braco.disco([(roda * 0.3, 0.0), (roda * 0.9, 0.0), (roda, 0.003), (roda, 0.015),
                         (roda * 0.88, 0.019), (roda * 0.3, 0.019)], fim - 0.012,
                        -0.006 if s < 0 else 0.025, roda, PLASTICO, True, 20)
        for verts, faces, material in braco.partes:
            m.partes.append((virar(verts, 2 * pi * i / pes + pi / 2), faces, material))


def criar_geometria(tipo, largura, altura, encosto_alt, reclinar, giro, bracos, cabeca):
    base = Montagem()
    criar_base(base, min(0.34, largura * 0.62), 5, 0.115)
    # Pistão.
    baixo = altura - 0.12
    zc = 0.1 + (baixo - 0.1) * 0.5
    base.disco([(0.01, 0.1), (0.026, 0.1), (0.026, zc), (0.022, zc + 0.003), (0.01, zc + 0.003)],
               0.0, 0.0, 0.0, PLASTICO, lados=24)
    base.disco([(0.006, 0.12), (0.014, 0.12), (0.014, baixo + 0.02), (0.006, baixo + 0.02)], 0.0,
               0.0, 0.0, METAL, lados=20)

    m = Montagem()
    gamer = tipo == 'GAMER'
    meio = largura / 2
    p = 0.25  # metade da profundidade do assento
    # Mecanismo embaixo do assento, com a alavanca.
    m.caixa((-0.09, -0.11, baixo), (0.09, 0.13, baixo + 0.045), PLASTICO, 0.008)
    m.haste([(0.08, -0.03, baixo + 0.022), (0.16, -0.03, baixo + 0.022),
             (0.2, -0.03, baixo + 0.018), (0.25, -0.03, baixo + 0.014)], (0.0, 1.0, 0.0), 0.014,
            0.011, PLASTICO, 2)
    m.caixa((-meio * 0.8, -p * 0.82, baixo + 0.038), (meio * 0.8, p * 0.86, baixo + 0.054),
            PLASTICO, 0.006)

    # Assento: um painel deitado, com a frente caída.
    grosso = 0.1 if gamer else 0.08

    def sobe(u, t):
        lado = 0.035 * abs(u) ** 5 if gamer else 0.012 * u * u
        return lado - 0.03 * max(0.0, 1 - t / 0.3) ** 2 + 0.012 * max(0.0, (t - 0.8) / 0.2) ** 2

    def larg(t):
        return meio * (0.94 + 0.06 * sin(pi * min(1.0, t * 1.1)))

    verts, faces, mats = painel(2 * p, larg, grosso, sobe, faixa=0.72 if gamer else None)
    zs = altura - grosso / 2
    m.partes.append(([(x, z - p, zs - y) for x, y, z in verts], faces, mats))

    # Encosto, que reclina em torno da parte de trás do assento.
    e = Montagem()
    yb, zb = p - 0.02, altura
    alto = encosto_alt
    if gamer:
        perfil = ((0.0, 0.78), (0.18, 0.86), (0.35, 0.8), (0.66, 1.06), (0.8, 0.98), (0.9, 0.62),
                  (1.0, 0.54))
    else:
        perfil = ((0.0, 0.76), (0.3, 0.92), (0.65, 0.96), (1.0, 0.8))

    def meia(t):
        return meio * 0.98 * curva(perfil, t)

    def avanca(u, t):
        lombar = 0.03 * sin(pi * min(1.0, t / 0.6)) - 0.03 * max(0.0, t - 0.55) ** 2 / 0.2
        lados = (0.05 * abs(u) ** 4 * sin(pi * min(1.0, 0.1 + t * 0.95)) if gamer
                 else 0.045 * u * u)
        return lombar + lados

    ze = altura + (0.0 if gamer else 0.06)
    fundo = yb + (0.03 if gamer else 0.05)
    if tipo == 'TELA':
        # Moldura de plástico com a tela esticada dentro dela.
        fino = []
        for k in range(720):
            c, sn = cos(pi * k / 360), sin(pi * k / 360)
            q = (abs(c) ** OVAL + abs(sn) ** OVAL) ** (-1 / OVAL)
            u, t = c * q, 0.5 + 0.5 * sn * q
            fino.append((meia(t) * u, fundo - avanca(u, t), ze + alto * t))
        passos = [0.0]
        for a, b in zip(fino, fino[1:]):
            passos.append(passos[-1] + dist(a, b))
        n = 48
        volta = [fino[bisect_left(passos, passos[-1] * k / n)] for k in range(n)]
        verts, faces = aro(volta, 0.011, 0.011)
        e.partes.append((verts, faces, PLASTICO))
        verts, faces, _ = painel(alto - 0.008, lambda t: meia(t) - 0.004, 0.003, avanca,
                                 oval=True)
        e.partes.append(([(x, y + fundo, z + ze + 0.004) for x, y, z in verts], faces, TELA))
        # Apoio lombar atrás da tela.
        zl = ze + alto * 0.28
        e.haste([(-meia(0.28) + 0.004, fundo - avanca(1.0, 0.28), zl),
                 (-meio * 0.45, fundo - avanca(0.45, 0.28) + 0.012, zl),
                 (0.0, fundo - avanca(0.0, 0.28) + 0.014, zl),
                 (meio * 0.45, fundo - avanca(0.45, 0.28) + 0.012, zl),
                 (meia(0.28) - 0.004, fundo - avanca(1.0, 0.28), zl)], (0.0, 0.0, 1.0), 0.05, 0.012,
                PLASTICO, 3)
    else:
        grosso_e = 0.1 if gamer else 0.065
        verts, faces, mats = painel(alto, meia, grosso_e, avanca, faixa=0.72 if gamer else None)
        e.partes.append(([(x, y + fundo, z + ze) for x, y, z in verts], faces, mats))
        if gamer:
            # Almofadas de lombar e de pescoço.
            for zc, w, h, t in ((ze + alto * 0.2, meio * 0.62, 0.17, 0.2),
                                (ze + alto * 0.84, meio * 0.42, 0.12, 0.84)):
                y = fundo - avanca(0.0, t) - 0.05
                e.almofada((-w, y - 0.055, zc - h / 2), (w, y + 0.03, zc + h / 2), 0.035, DETALHE,
                           0.012, 1)
        else:
            e.caixa((-meio * 0.5, fundo + 0.02, ze + alto * 0.12), (meio * 0.5, fundo + 0.05,
                                                                  ze + alto * 0.55), PLASTICO, 0.01)
    if cabeca and not gamer:
        y = fundo - avanca(0.0, 1.0)
        topo = ze + alto
        e.haste([(0.0, y + 0.004, topo - 0.03), (0.0, y + 0.024, topo + 0.03),
                 (0.0, y + 0.018, topo + 0.09)], LADO, 0.035, 0.012, PLASTICO, 3)
        verts, faces, mats = painel(0.13, lambda t: 0.135, 0.045, lambda u, t: 0.03 * u * u, 10, 8)
        e.partes.append(([(x, b + y - 0.006, z + topo + 0.03) for x, b, z in verts], faces, mats))
    # Coluna que liga o mecanismo ao encosto.
    ya = fundo - avanca(0.0, 0.3) + (0.03 if tipo != 'TELA' else 0.018)
    e.haste([(0.0, ya + 0.022, ze + alto * 0.36), (0.0, ya + 0.03, ze + alto * 0.18),
             (0.0, ya + 0.034, altura - 0.01), (0.0, ya + 0.012, baixo + 0.03),
             (0.0, 0.1, baixo + 0.02)], LADO, 0.07, 0.02, PLASTICO, 4)
    m.partes += [(inclinar(v, reclinar, yb, zb - 0.07), f, mat) for v, f, mat in e.partes]

    if bracos:
        for s in (-1, 1):
            x = s * (meio + 0.035)
            zt = altura + 0.2
            m.haste([(s * meio * 0.6, 0.03, baixo + 0.046),
                     (s * (meio - 0.02), 0.03, baixo + 0.046),
                     (x, 0.03, baixo + 0.07), (x, 0.03, altura + 0.06), (x, 0.03, zt - 0.012)],
                    (0.0, 1.0, 0.0), 0.05, 0.018, PLASTICO, 4)
            m.almofada((x - 0.042, -0.12, zt - 0.02), (x + 0.042, 0.14, zt + 0.012), 0.014,
                       PLASTICO)
    base.partes += [(virar(v, giro), f, mat) for v, f, mat in m.partes]
    return base.terminar()


class MESH_OT_objetos_cadeira_escritorio(ObjetoBase, bpy.types.Operator):
    """Adiciona uma cadeira de escritório com rodinhas na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cadeira_escritorio"
    bl_label = "Cadeira de escritório"

    icone = 'ARMATURE_DATA'

    tipo: EnumProperty(name="Encosto", items=(
        ('TELA', "Tela", "Tela esticada em uma moldura"),
        ('ESTOFADO', "Estofado", ""),
        ('GAMER', "Gamer", "Alto, com abas e almofadas de apoio")))
    largura: medida("Largura do assento", 0.5, 0.42, 0.6)
    altura: medida("Altura do assento", 0.47, 0.4, 0.6)
    encosto_alt: medida("Altura do encosto", 0.56, 0.35, 0.85)
    reclinar: FloatProperty(name="Reclinar", default=radians(6), min=0.0, max=radians(40),
                            subtype='ANGLE')
    giro: FloatProperty(name="Girar o assento", description="A base de rodinhas fica parada",
                        default=0.0, min=-pi, max=pi, subtype='ANGLE')
    bracos: BoolProperty(name="Braços", default=True)
    cabeca: BoolProperty(name="Apoio de cabeça", default=False)
    cor: prop_cor((0.035, 0.037, 0.042, 1.0), "Cor do estofado")
    cor_detalhe: prop_cor((0.45, 0.03, 0.03, 1.0), "Cor dos detalhes")
    cor_plastico: prop_cor((0.025, 0.025, 0.028, 1.0), "Cor do plástico")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        cabeca = ("cabeca",) if self.tipo != 'GAMER' else ()
        return (("Cadeira", ("tipo", "largura", "altura", "encosto_alt")),
                ("Partes", ("bracos", *cabeca)), ("Posição da cadeira", ("reclinar", "giro")))

    @property
    def acabamento(self):
        return ("cor", *(("cor_detalhe",) if self.tipo == 'GAMER' else ()), "cor_plastico",
                "suavizacao")

    def gerar(self):
        # A gamer tem o encosto mais alto, que apoia também a cabeça.
        encosto = self.encosto_alt * (1.4 if self.tipo == 'GAMER' else 1.0)
        return criar_geometria(self.tipo, self.largura, self.altura, encosto, self.reclinar,
                               self.giro, self.bracos, self.cabeca)

    def materiais(self):
        gamer = self.tipo == 'GAMER'
        couro = (criar_material("Couro sintético", self.cor, rugosidade=0.42) if gamer
                 else criar_tecido("Estofado", self.cor))
        return [
            couro,
            criar_material("Detalhes", self.cor_detalhe, rugosidade=0.42),
            criar_tecido_fino("Tela", self.cor, 0.15, 0.3),
            criar_material("Plástico", self.cor_plastico, rugosidade=0.4),
            criar_material("Metal", (0.6, 0.6, 0.6, 1.0), metalico=1.0, rugosidade=0.2),
        ]
