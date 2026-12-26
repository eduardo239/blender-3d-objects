# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty

from ..base import medida, prop_cor
from ..cozinha import EIXO_Z, barra, vasilha
from ..eletro import CORPO, METAL, PRETO, Eletrodomestico, Montagem
from ..geometria import anel_retangular, curva, inclinar, virar


def criar_geometria(altura, largura, profundidade, batedor, levantar):
    h, p = altura, profundidade
    w = min(largura, p * 0.7) / 2
    m = Montagem()

    # Pé em forma de placa e coluna atrás; a frente fica em y = -p.
    def placa(recuo, z):
        return anel_retangular(0.0, -p / 2, w - recuo, p / 2 - recuo, w * 0.7 - recuo, z)

    e = h * 0.1
    m.aneis([placa(w * 0.6, 0.0), placa(w * 0.08, 0.0), placa(0.0, e * 0.15), placa(0.0, e * 0.55),
             placa(w * 0.07, e * 0.88), placa(w * 0.2, e), placa(w * 0.6, e)], CORPO)
    ombro = h * 0.66
    aneis = []
    for t, k in ((-0.03, 1.0), (0.0, 1.0), (0.08, 0.9), (0.25, 0.78), (0.5, 0.72), (0.75, 0.74),
                 (0.95, 0.8), (1.0, 0.8), (1.03, 0.6)):
        fundura = p * 0.17 * (0.85 + 0.15 * k)
        aneis.append(anel_retangular(0.0, -fundura - p * 0.02, w * 0.62 * k, fundura * k,
                                     w * 0.32 * k, e * 0.9 + (ombro - e * 0.9) * t))
    m.aneis(aneis, CORPO)

    # Tigela, no meio da parte da frente.
    yt = -p * 0.67
    rt = min(w * 0.88, p * 0.3)
    ht = h * 0.36
    zt = e * 0.98
    m.disco([(rt * 0.3, zt - e * 0.1), (rt * 0.62, zt - e * 0.1), (rt * 0.6, zt + h * 0.012),
             (rt * 0.3, zt + h * 0.012)], 0.0, yt, 0.0, METAL, lados=32)
    zt += h * 0.01

    def raio(z):
        return rt * curva(((0, 0.62), (0.18, 0.8), (0.5, 0.95), (1, 1.0)), z / ht)

    vasilha(m, raio, ht, rt * 0.022, rt * 0.03, rt * 0.12, zt, METAL, METAL, 48, 0.0, yt)
    if batedor != 'SEM':
        a, b = zt + ht * 0.86, zt + ht * 0.36
        ra, rb = raio(ht * 0.86) - rt * 0.01, raio(ht * 0.36) - rt * 0.01
        barra(m, [(ra, yt, a), (ra + rt * 0.3, yt, a),
                  (ra + rt * 0.36, yt, (a + b) / 2 + ht * 0.08),
                  (rb + rt * 0.26, yt, b), (rb, yt, b)], (0.0, 1.0, 0.0), rt * 0.16, rt * 0.06,
                  METAL, 4)

    # Cabeça: gomos ao longo de Y, do fundo para a frente.
    c = Montagem()
    zc = h * 0.82
    aneis = []
    for t, k in ((0.0, 0.35), (0.015, 0.62), (0.06, 0.85), (0.16, 0.98), (0.4, 1.0), (0.7, 0.93),
                 (0.9, 0.84), (0.97, 0.76), (0.995, 0.6), (1.0, 0.35)):
        y = -p * 0.02 - p * 0.93 * t
        lados = 24
        aneis.append([(w * 0.66 * k * cos(g) * (1 + 0.08 * sin(2 * g) ** 2), y,
                       zc + h * 0.165 * k * sin(g) * (1 + 0.08 * sin(2 * g) ** 2))
                      for g in (2 * pi * i / lados for i in range(lados))])
    c.aneis(aneis, CORPO)
    # Frente: tampinha de metal; dos lados: friso e botão de velocidade.
    c.disco([(w * 0.1, -p * 0.02), (w * 0.24, -p * 0.02), (w * 0.24, p * 0.012),
             (w * 0.2, p * 0.018), (w * 0.1, p * 0.018)], 0.0, -p * 0.95, zc, METAL, True, 28)
    for s in (-1, 1):
        x = s * w * 0.655
        c.caixa((min(x, x + s * w * 0.02), -p * 0.74, zc - h * 0.012),
                (max(x, x + s * w * 0.02), -p * 0.16, zc + h * 0.012), METAL, h * 0.002)
    q = w * 0.13
    botao = Montagem()
    botao.disco([(q * 0.5, -w * 0.12), (q * 1.1, -w * 0.12), (q * 1.1, w * 0.02), (q, w * 0.04),
                 (q * 0.92, w * 0.14), (q * 0.5, w * 0.15)], 0.0, 0.0, 0.0, PRETO, lados=24)
    verts, faces, material = botao.partes[0]
    c.partes.append(([(w * 0.62 + z, -p * 0.3 + x, zc - h * 0.055 + y) for x, y, z in verts], faces,
                     material))
    # Eixo e batedor, que entram na tigela.
    alto = zc - h * 0.12
    c.disco([(w * 0.1, alto - h * 0.07), (w * 0.3, alto - h * 0.07), (w * 0.34, alto - h * 0.05),
             (w * 0.36, alto + h * 0.02), (w * 0.1, alto + h * 0.02)], 0.0, yt, 0.0, METAL,
             lados=32)
    if batedor != 'SEM':
        criar_batedor(c, batedor, yt, zt + ht * 0.13, alto - h * 0.06, rt * 0.62, w * 0.07)
    m.partes += [(inclinar(v, levantar, -p * 0.16, h * 0.68), f, mat) for v, f, mat in c.partes]
    return m.terminar()


def criar_batedor(m, tipo, y, z0, z1, raio, eixo):
    alto = z1 - z0
    m.disco([(eixo * 0.4, z0 + alto * 0.62), (eixo * 0.8, z0 + alto * 0.62),
             (eixo, z0 + alto * 0.7), (eixo, z1), (eixo * 0.4, z1)], 0.0, y, 0.0, METAL, lados=20)
    m.disco([(eixo * 0.8, z0 + alto * 0.62), (eixo * 1.9, z0 + alto * 0.62),
             (eixo * 1.9, z0 + alto * 0.68), (eixo * 0.8, z0 + alto * 0.7)], 0.0, y, 0.0, METAL,
            lados=24)
    fio = eixo * 0.2
    topo = z0 + alto * 0.66
    if tipo == 'GLOBO':
        for i in range(5):
            a = pi * i / 5
            x = eixo * 1.4
            volta = Montagem()
            barra(volta, [(-x, 0.0, topo), (-raio * 0.72, 0.0, z0 + alto * 0.4),
                          (-raio * 0.78, 0.0, z0 + alto * 0.2),
                          (-raio * 0.4, 0.0, z0 + alto * 0.03),
                          (0.0, 0.0, z0), (raio * 0.4, 0.0, z0 + alto * 0.03),
                          (raio * 0.78, 0.0, z0 + alto * 0.2), (raio * 0.72, 0.0, z0 + alto * 0.4),
                          (x, 0.0, topo)], (0.0, 1.0, 0.0), fio * 2, fio * 2, METAL, 4, 8)
            verts, faces, material = volta.partes[0]
            m.partes.append((virar(verts, a, 0.0, y), faces, material))
        return
    # Raquete: uma moldura chata com uma travessa no meio.
    barra(m, [(-fio * 2.4, y, topo), (-raio * 0.45, y, z0 + alto * 0.56),
              (-raio * 0.75, y, z0 + alto * 0.32),
              (-raio * 0.5, y, z0 + alto * 0.06), (0.0, y, z0), (raio * 0.5, y, z0 + alto * 0.06),
              (raio * 0.75, y, z0 + alto * 0.32), (raio * 0.45, y, z0 + alto * 0.56),
              (fio * 2.4, y, topo)],
          (0.0, 1.0, 0.0), fio * 3, fio * 3.4, METAL, 5)
    barra(m, [(-raio * 0.74, y, z0 + alto * 0.3), (0.0, y, z0 + alto * 0.3),
              (raio * 0.74, y, z0 + alto * 0.3)], EIXO_Z, fio * 3, fio * 2.4, METAL, 4)


class MESH_OT_objetos_batedeira(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma batedeira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_batedeira"
    bl_label = "Batedeira"

    icone = 'MOD_SCREW'
    grupos = (("Batedeira", ("altura", "largura", "profundidade", "batedor", "levantar", "inox")),)

    altura: medida("Altura", 0.35, 0.22, 0.5)
    largura: medida("Largura", 0.22, 0.14, 0.32)
    profundidade: medida("Profundidade", 0.36, 0.24, 0.5)
    batedor: EnumProperty(name="Batedor", items=(
        ('GLOBO', "Globo", "De arame, para claras e cremes"), ('RAQUETE', "Raquete", ""),
        ('SEM', "Sem batedor", "")))
    levantar: FloatProperty(name="Levantar a cabeça", default=0.0, min=0.0, max=radians(50),
                            subtype='ANGLE')
    inox: BoolProperty(name="Acabamento metálico", default=False,
                       description="Desligado, fica com pintura esmaltada")
    cor: prop_cor((0.42, 0.62, 0.56, 1.0))

    def gerar(self):
        return criar_geometria(self.altura, self.largura, self.profundidade, self.batedor,
                               self.levantar)
