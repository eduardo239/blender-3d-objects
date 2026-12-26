# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida
from ..eletro import Montagem
from ..pecas import corda, pano, regua
from ..rotacao import girar_anel
from .toalheiro import criar_metal

METAL, PAPEL, TUBETE = range(3)
LARGURA = 0.1


def rolo(m, x, y, z, raio, deitado=True):
    """Rolo de papel com o eixo ao longo de X, ou em pé."""
    miolo, w, b = 0.021, LARGURA / 2, 0.003
    papel = [(miolo + 0.001, -w), (raio - b, -w), (raio, -w + b), (raio, w - b), (raio - b, w),
             (miolo + 0.001, w)]
    tubete = [(miolo - 0.0005, -w), (miolo + 0.0012, -w), (miolo + 0.0012, w), (miolo - 0.0005, w)]
    for contorno, material in ((papel, PAPEL), (tubete, TUBETE)):
        verts, faces = girar_anel(contorno, 40)
        if deitado:
            verts = [(x + c, y + a, z + b) for a, b, c in verts]
        else:
            verts = [(x + a, y + b, z + c) for a, b, c in verts]
        m.partes.append((verts, faces, material))


def folha_solta(m, x, y, z, raio, sobra):
    """Ponta do papel, que sai de cima do rolo e cai na frente."""
    r = raio + 0.0008
    caminho = [(y - r, z - sobra * t) for t in (1.0, 0.98, 0.7, 0.35)]
    caminho += [(y - r * cos(a), z + r * sin(a)) for a in (pi * k / 12 for k in range(6))]
    w = LARGURA / 2 - 0.001
    pano(m, x - w, x + w, caminho, 0.0, PAPEL, 0.0008)


def criar_geometria(tipo, centro, raio, sobra, cobertura, reserva):
    m = Montagem()
    w = LARGURA / 2
    if tipo == 'PAREDE':
        y = -raio - 0.018
        x = w + 0.018
        m.disco([(0.01, 0.0), (0.025, 0.0), (0.026, 0.002), (0.026, 0.006), (0.023, 0.009),
                 (0.009, 0.01)], x, 0.0, centro, METAL, True, 28)
        corda(m, [(x, -0.006, centro), (x, y * 0.4, centro), (x, y + 0.022, centro),
                  (x - 0.006, y + 0.0065, centro), (x - 0.021, y, centro), (0.0, y, centro),
                  (-w - 0.012, y, centro)], 0.0075, METAL, 12)
        corda(m, [(-w - 0.01, y, centro - 0.002), (-w - 0.01, y, centro + 0.008),
                  (-w - 0.01, y, centro + 0.016)], 0.0075, METAL, 12)
        # O rolo fica pendurado: o tubete encosta por cima na haste.
        z = centro - 0.012
        rolo(m, 0.0, y, z, raio)
        if sobra:
            folha_solta(m, 0.0, y, z, raio, sobra)
        if cobertura:
            topo = z + raio + 0.012
            regua(m, (-0.004, topo + 0.003), (y - raio * 0.75, topo), 0.002, -w - 0.006, w + 0.03,
                  METAL, 0.0006)
            regua(m, (y - raio * 0.74, topo + 0.0005), (y - raio - 0.012, z + raio * 0.62), 0.002,
                  -w - 0.006, w + 0.03, METAL, 0.0006)
        return m.terminar()

    # De pé: base, haste com gancho e rolos de reserva empilhados.
    b = raio + 0.022
    m.disco([(b * 0.4, 0.0), (b * 0.98, 0.0), (b, 0.003), (b, 0.011), (b * 0.97, 0.014),
             (b * 0.4, 0.014)], 0.0, 0.0, 0.0, METAL, lados=48)
    alto = max(0.42, 0.014 + reserva * (LARGURA + 0.001) + raio * 2 + 0.06)
    corda(m, [(0.0, 0.0, 0.008), (0.0, 0.0, alto * 0.5), (0.0, 0.0, alto - 0.03),
              (0.0, 0.0, alto - 0.01),
              (0.006, 0.0, alto - 0.002), (0.018, 0.0, alto), (0.09, 0.0, alto),
              (0.02 + LARGURA + 0.022, 0.0, alto)], 0.007, METAL, 12)
    corda(m, [(0.14, 0.0, alto - 0.001), (0.14, 0.0, alto + 0.008), (0.14, 0.0, alto + 0.015)],
          0.007, METAL, 12)
    z = alto - 0.012
    x = 0.022 + w
    rolo(m, x, 0.0, z, raio)
    if sobra:
        folha_solta(m, x, 0.0, z, raio, sobra)
    for i in range(reserva):
        rolo(m, 0.0, 0.0, 0.0145 + w + i * (LARGURA + 0.001), raio, False)
    return m.terminar()


class MESH_OT_objetos_papel_higienico(ObjetoBase, bpy.types.Operator):
    """Adiciona um papel higiênico com suporte, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_papel_higienico"
    bl_label = "Papel higiênico"

    icone = 'MESH_CYLINDER'
    acabamento = ("metal_preto", "suavizacao")

    tipo: EnumProperty(name="Suporte", items=(
        ('PAREDE', "De parede", ""), ('PE', "De pé", "Com rolos de reserva na haste")))
    centro: medida("Altura até o chão", 0.68, 0.3, 1.2)
    raio: medida("Raio do rolo", 0.055, 0.032, 0.07)
    sobra: medida("Ponta solta", 0.08, 0, 0.2)
    cobertura: BoolProperty(name="Cobertura", description="Chapa em cima do rolo", default=False)
    reserva: IntProperty(name="Rolos de reserva", default=2, min=0, max=4)
    metal_preto: BoolProperty(name="Metal preto", default=False)
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        parede = ("centro", "cobertura") if self.tipo == 'PAREDE' else ("reserva",)
        return (("Papel higiênico", ("tipo", *parede, "raio", "sobra")),)

    def gerar(self):
        return criar_geometria(self.tipo, self.centro, self.raio, self.sobra, self.cobertura,
                               self.reserva)

    def materiais(self):
        return [criar_metal(self.metal_preto),
                criar_material("Papel", (0.85, 0.84, 0.82, 1.0), rugosidade=0.95),
                criar_material("Tubete", (0.36, 0.24, 0.13, 1.0), rugosidade=0.9)]
