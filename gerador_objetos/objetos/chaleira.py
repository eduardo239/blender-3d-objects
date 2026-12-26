# SPDX-License-Identifier: GPL-3.0-or-later
from math import atan2, exp

import bpy
from bpy.props import BoolProperty, EnumProperty

from ..base import criar_material, medida, prop_cor
from ..cozinha import EIXO_Y, barra, rosca
from ..eletro import CORPO, LUZ, METAL, PRETO, Eletrodomestico, Montagem
from ..geometria import curva
from ..rotacao import girar

MADEIRA = 5


def criar_eletrica(altura, diametro):
    m = Montagem()
    h, r = altura, min(diametro / 2, altura * 0.6)
    # Base de ligar na tomada.
    zb = h * 0.075
    m.disco([(r * 0.4, 0.0), (r * 1.03, 0.0), (r * 1.06, zb * 0.15), (r * 1.06, zb * 0.55),
             (r * 1.0, zb * 0.8), (r * 0.4, zb * 0.82)], 0.0, 0.0, 0.0, PRETO, lados=48)
    m.disco([(r * 0.4, zb * 0.7), (r * 0.95, zb * 0.7), (r * 0.98, zb * 0.95), (r * 0.98, zb * 1.5),
             (r * 0.4, zb * 1.5)], 0.0, 0.0, 0.0, PRETO, lados=48)
    z0, alto = zb * 1.4, h * 0.9 - zb * 1.4

    def raio(t):
        return r * curva(((0, 1.0), (0.3, 0.97), (1, 0.7)), t)

    perfil = [(r * 0.4, z0), (r * 0.96, z0), (r, z0 + alto * 0.015)]
    perfil += [(raio(t), z0 + alto * t) for t in (0.08, 0.2, 0.35, 0.5, 0.65, 0.76, 0.84, 0.91,
                                                  0.97)]
    perfil += [(raio(1), z0 + alto), (raio(1) * 0.96, z0 + alto * 1.004),
               (raio(1) * 0.5, z0 + alto)]
    verts, faces = girar(perfil, 48)
    # O bico é a própria parede puxada para fora no lado -X.
    soltos = []
    for x, y, z in verts:
        t = (z - z0) / alto
        if t > 0.6 and x < 0:
            k = 1 + 0.42 * min(1.0, (t - 0.6) / 0.4) ** 2 * exp(-(atan2(y, -x) / 0.36) ** 2)
            x, y = x * k, y * k
        soltos.append((x, y, z))
    m.partes.append((soltos, faces, CORPO))
    # Tampa, com o pegador, e a alça do lado oposto ao bico.
    topo = z0 + alto
    q = raio(1)
    m.disco([(q * 0.4, topo - h * 0.005), (q * 0.9, topo - h * 0.005), (q * 0.92, topo + h * 0.012),
             (q * 0.8, topo + h * 0.028), (q * 0.4, topo + h * 0.036)], 0.0, 0.0, 0.0, PRETO,
            lados=40)
    m.disco([(q * 0.1, topo + h * 0.03), (q * 0.2, topo + h * 0.03), (q * 0.17, topo + h * 0.05),
             (q * 0.26, topo + h * 0.065), (q * 0.24, topo + h * 0.08),
             (q * 0.1, topo + h * 0.083)],
            0.0, 0.0, 0.0, METAL, lados=24)
    sai, g = r * 0.62, r * 0.24
    a, b = z0 + alto * 0.93, z0 + alto * 0.2
    barra(m, [(raio(0.93) - r * 0.03, 0.0, a), (raio(0.93) + sai * 0.75, 0.0, a + h * 0.015),
              (r + sai * 0.95, 0.0, a - alto * 0.12), (r + sai * 0.95, 0.0, (a + b) / 2),
              (r + sai * 0.6, 0.0, b + alto * 0.03), (raio(0.2) - r * 0.03, 0.0, b)], EIXO_Y,
              g * 1.1,
          g * 0.72, PRETO, 5)
    # Visor do nível da água e luz da base.
    t0, t1 = 0.22, 0.66
    for largo, salto, material in ((0.1, 0.02, PRETO), (0.045, 0.032, LUZ)):
        aneis = []
        for t in (t0, t0 + 0.02, 0.36, 0.5, t1 - 0.02, t1):
            y, z = -raio(t), z0 + alto * t
            w = r * largo * (0.6 if t in (t0, t1) else 1.0)
            aneis.append([(w, y + r * 0.06, z), (-w, y + r * 0.06, z),
                          (-w, y - r * salto, z), (w, y - r * salto, z)])
        m.aneis(aneis, material)
    m.disco([(g * 0.06, -r * 0.02), (g * 0.14, -r * 0.02), (g * 0.14, r * 0.008),
             (g * 0.06, r * 0.01)],
            0.0, -r * 1.055, zb * 0.35, LUZ, True, 16)
    return m.terminar()


def criar_de_fogao(altura, diametro):
    m = Montagem()
    r = min(diametro / 2, altura * 0.7)
    h = altura * 0.56  # altura do corpo, sem a alça
    perfil = [(r * 0.4, 0.0), (r * 0.86, 0.0), (r * 0.93, h * 0.03)]
    perfil += [(r * k, h * t) for t, k in ((0.12, 0.985), (0.26, 1.0), (0.45, 0.955), (0.63, 0.83),
                                          (0.78, 0.65), (0.88, 0.5), (0.92, 0.46))]
    perfil += [(r * 0.45, h * 0.95), (r * 0.43, h * 0.955), (r * 0.2, h * 0.955)]
    m.disco(perfil, 0.0, 0.0, 0.0, CORPO, lados=48)
    m.disco([(r * 0.2, h * 0.94), (r * 0.42, h * 0.94), (r * 0.42, h * 0.97), (r * 0.3, h * 1.03),
             (r * 0.12, h * 1.06)], 0.0, 0.0, 0.0, CORPO, lados=40)
    rosca(m, r * 0.44, r * 0.016, 0.0, 0.0, h * 0.95, METAL)
    m.disco([(r * 0.03, h * 1.04), (r * 0.06, h * 1.04), (r * 0.05, h * 1.1), (r * 0.12, h * 1.16),
             (r * 0.12, h * 1.22), (r * 0.05, h * 1.26)], 0.0, 0.0, 0.0, MADEIRA, lados=20)
    # Bico, com a ponta escura.
    ponta = (-r * 1.52, 0.0, h * 0.98)
    barra(m, [(-r * 0.75, 0.0, h * 0.36), (-r * 1.1, 0.0, h * 0.52), (-r * 1.34, 0.0, h * 0.78),
              ponta],
          EIXO_Y, ((0, r * 0.5), (0.5, r * 0.3), (1, r * 0.2)),
          ((0, r * 0.42), (0.5, r * 0.26), (1, r * 0.2)), CORPO, 5, 16)
    barra(m, [ponta, (ponta[0] - r * 0.007, 0.0, ponta[2] + h * 0.008),
              (ponta[0] - r * 0.014, 0.0, ponta[2] + h * 0.016)], EIXO_Y, r * 0.17, r * 0.17, PRETO,
              1, 16)
    # Alça em arco por cima, com pegador de madeira.
    topo = altura
    xa, za = r * 0.72, h * 0.72
    arco = [(-xa, 0.0, za), (-xa * 1.12, 0.0, za + (topo - za) * 0.5),
            (-xa * 0.72, 0.0, topo * 0.965),
            (0.0, 0.0, topo * 0.985), (xa * 0.72, 0.0, topo * 0.965),
            (xa * 1.12, 0.0, za + (topo - za) * 0.5), (xa, 0.0, za)]
    barra(m, arco, EIXO_Y, r * 0.13, r * 0.045, METAL, 5)
    barra(m, [(-xa * 0.66, 0.0, topo * 0.967), (-xa * 0.35, 0.0, topo * 0.981),
              (0.0, 0.0, topo * 0.985),
              (xa * 0.35, 0.0, topo * 0.981), (xa * 0.66, 0.0, topo * 0.967)], EIXO_Y,
          ((0, r * 0.15), (0.12, r * 0.2), (0.88, r * 0.2), (1, r * 0.15)),
          ((0, r * 0.09), (0.12, r * 0.14), (0.88, r * 0.14), (1, r * 0.09)), MADEIRA, 4)
    return m.terminar()


class MESH_OT_objetos_chaleira(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma chaleira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_chaleira"
    bl_label = "Chaleira"

    icone = 'MOD_FLUIDSIM'
    grupos = (("Chaleira", ("tipo", "altura", "diametro", "inox")),)

    tipo: EnumProperty(name="Tipo", items=(
        ('ELETRICA', "Elétrica", "Com base e visor de água"),
        ('FOGAO', "De fogão", "Com alça em arco")))
    altura: medida("Altura", 0.24, 0.14, 0.36)
    diametro: medida("Diâmetro", 0.16, 0.1, 0.28, "Do corpo, sem o bico e a alça")
    inox: BoolProperty(name="Acabamento metálico", default=True,
                       description="Desligado, fica com pintura esmaltada")
    cor: prop_cor((0.55, 0.56, 0.57, 1.0))

    def gerar(self):
        criar = criar_eletrica if self.tipo == 'ELETRICA' else criar_de_fogao
        return criar(self.altura, self.diametro)

    def materiais(self):
        return [*super().materiais(),
                criar_material("Cabo de madeira", (0.3, 0.13, 0.05, 1.0), rugosidade=0.45)]
