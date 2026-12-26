# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular, curva
from ..pecas import corda
from .toalheiro import criar_metal

LOUCA, METAL, AGUA = range(3)


def criar_geometria(tipo, comprimento, largura, altura, agua, torneira):
    m = Montagem()
    mx, my, h = comprimento / 2, min(largura, comprimento * 0.8) / 2, altura
    solta = tipo == 'SOLTA'
    recuo = 0.16 if solta and torneira else 0.0  # espaço para a torneira de chão
    yc = -my - recuo
    borda = 0.03 if solta else min(0.075, my * 0.22)
    fundo = h * 0.2

    def anel(a, b, raio, z):
        return anel_retangular(0.0, yc, a, b, raio, z)

    def fora(t):
        if not solta:
            return mx, my, 0.02
        k = curva(((0, 0.78), (0.35, 0.84), (0.75, 0.94), (1, 1.0)), t)
        return mx * (0.35 + 0.65 * k), my * k, my * k * 0.9

    def dentro(z):
        """Medidas do vão em cada altura."""
        t = (z - fundo) / (h - fundo)
        k = curva(((0, 0.8), (0.4, 0.9), (1, 1.0)), t)
        a, b = mx - borda, my - borda
        if solta:
            q = curva(((0, 0.76), (0.35, 0.85), (0.75, 0.95), (1, 1.0)), z / h)
            return a * (0.35 + 0.65 * q) - 0.012, b * q - 0.012, b * q * 0.88
        return a * (0.3 + 0.7 * k), b * k, b * 0.6

    a, b, r = fora(0.0)
    aneis = [anel(a * 0.7, b * 0.5, b * 0.4, 0.0),
             anel(a - 0.012, b - 0.012, max(r - 0.012, 0.01), 0.0), anel(a, b, r, 0.012)]
    for t in (0.15, 0.35, 0.55, 0.75, 0.9):
        a, b, r = fora(t)
        aneis.append(anel(a, b, r, h * t))
    a, b, r = fora(1.0)
    g = 0.012
    aneis += [anel(a, b, r, h - g), anel(a - g * 0.3, b - g * 0.3, r, h - g * 0.3),
              anel(a - g, b - g, r, h)]
    a, b, r = dentro(h)
    aneis += [anel(a + g * 0.8, b + g * 0.8, r, h), anel(a + g * 0.2, b + g * 0.2, r, h - g * 0.35)]
    vao = h - fundo
    for t in (0.94, 0.75, 0.55, 0.35, 0.2):
        aneis.append(anel(*dentro(fundo + vao * t), fundo + vao * t))
    a, b, r = dentro(fundo)
    aneis += [anel(a * 0.985, b * 0.97, r, fundo + vao * 0.1), anel(a * 0.93, b * 0.88, r * 0.9,
                                                                   fundo + vao * 0.025),
              anel(a * 0.82, b * 0.72, r * 0.7, fundo), anel(a * 0.5, b * 0.4, r * 0.35, fundo)]
    m.aneis(aneis, LOUCA)
    # Ralo e ladrão.
    m.disco([(0.012, fundo - 0.002), (0.03, fundo - 0.002), (0.031, fundo + 0.002),
             (0.012, fundo + 0.003)], a * 0.45, yc, 0.0, METAL, lados=28)
    if agua > 0:
        z = fundo + vao * (0.25 + 0.6 * agua)
        e = 0.002
        liquido = [anel(a * 0.5, b * 0.4, r * 0.35, fundo - e),
                   anel(a * 0.82 + e, b * 0.72 + e, r * 0.7, fundo - e),
                   anel(a * 0.93 + e, b * 0.88 + e, r * 0.9, fundo + vao * 0.025 - e),
                   anel(a * 0.985 + e, b * 0.97 + e, r, fundo + vao * 0.1)]
        for t in (0.2, 0.35, 0.55, 0.75):
            if fundo + vao * t < z - 0.01:
                p, q, s = dentro(fundo + vao * t)
                liquido.append(anel(p + e, q + e, s, fundo + vao * t))
        p, q, s = dentro(z)
        liquido += [anel(p + e, q + e, s, z), anel(p * 0.97, q * 0.95, s * 0.95, z),
                    anel(p * 0.5, q * 0.4, s * 0.35, z)]
        m.aneis(liquido, AGUA)
    if torneira:
        criar_torneira(m, solta, h, recuo, borda, my)
    return m.terminar()


def criar_torneira(m, solta, h, recuo, borda, my):
    if solta:
        # De chão, atrás da banheira.
        y, topo = -recuo * 0.45, h + 0.34
        ponta = -recuo - borda - my * 0.3
        m.disco([(0.02, 0.0), (0.045, 0.0), (0.045, 0.006), (0.02, 0.01)], 0.0, y, 0.0, METAL,
                lados=32)
        corda(m, [(0.0, y, 0.005), (0.0, y, h * 0.6), (0.0, y, topo - 0.09),
                  (0.0, y - 0.012, topo - 0.035),
                  (0.0, y - 0.045, topo - 0.006), (0.0, y - 0.1, topo),
                  (0.0, (y + ponta) / 2 - 0.05, topo),
                  (0.0, ponta + 0.035, topo - 0.003), (0.0, ponta + 0.008, topo - 0.018),
                  (0.0, ponta, topo - 0.05), (0.0, ponta, topo - 0.075)], 0.014, METAL, 16)
        z = h + 0.1
        corda(m, [(-0.07, y, z), (0.0, y, z), (0.07, y, z)], 0.02, METAL, 16)
        # Ducha de mão, com a mangueira.
        x = 0.085
        corda(m, [(0.06, y, z), (x, y, z), (x + 0.015, y - 0.01, z)], 0.01, METAL, 12)
        corda(m, [(x + 0.01, y - 0.02, z - 0.06), (x + 0.01, y - 0.02, z + 0.08),
                  (x + 0.01, y - 0.026, z + 0.13), (x + 0.01, y - 0.05, z + 0.16)],
              [0.009, 0.011, 0.014, 0.024], METAL, 14)
        corda(m, [(x + 0.01, y - 0.02, z - 0.055), (x + 0.012, y - 0.02, z - 0.16),
                  (x - 0.005, y - 0.015, z - 0.27), (x - 0.045, y - 0.008, z - 0.3),
                  (0.018, y, z - 0.24), (0.0, y, z - 0.13), (0.0, y, z - 0.05)], 0.006, METAL, 10)
        return
    y = -borda * 0.55
    for x in (-0.1, 0.1):
        m.disco([(0.01, h - 0.002), (0.023, h - 0.002), (0.022, h + 0.006), (0.013, h + 0.012),
                 (0.014, h + 0.04), (0.02, h + 0.046), (0.02, h + 0.06), (0.008, h + 0.064)], x, y,
                 0.0,
                METAL, lados=24)
    m.disco([(0.01, h - 0.002), (0.025, h - 0.002), (0.024, h + 0.008), (0.01, h + 0.012)], 0.0, y,
            0.0, METAL, lados=28)
    corda(m, [(0.0, y, h), (0.0, y, h + 0.08), (0.0, y - 0.01, h + 0.12),
              (0.0, y - 0.04, h + 0.145),
              (0.0, y - 0.1, h + 0.14), (0.0, y - 0.14, h + 0.115), (0.0, y - 0.15, h + 0.09)],
              0.013,
          METAL, 16)


class MESH_OT_objetos_banheira(ObjetoBase, bpy.types.Operator):
    """Adiciona uma banheira na posição do cursor 3D, com as costas para a parede"""
    bl_idname = "mesh.objetos_banheira"
    bl_label = "Banheira"

    icone = 'MOD_FLUID'
    grupos = (("Banheira", ("tipo", "comprimento", "largura", "altura")),
              ("Partes", ("torneira", "agua")))
    acabamento = ("cor", "metal_preto", "suavizacao")

    tipo: EnumProperty(name="Tipo", items=(
        ('SOLTA', "Solta", "Oval, com torneira de chão"),
        ('EMBUTIDA', "Retangular", "Encostada na parede")))
    comprimento: medida("Comprimento", 1.7, 1.2, 2.2)
    largura: medida("Largura", 0.78, 0.6, 1.2)
    altura: medida("Altura", 0.58, 0.4, 0.75)
    torneira: BoolProperty(name="Torneira", default=True)
    agua: FloatProperty(name="Água", description="Quanto está cheia (0 deixa vazia)", default=0.0,
                        min=0, max=1, subtype='FACTOR')
    metal_preto: BoolProperty(name="Metal preto", default=False)
    cor: prop_cor((0.82, 0.82, 0.8, 1.0))

    def gerar(self):
        return criar_geometria(self.tipo, self.comprimento, self.largura, self.altura, self.agua,
                               self.torneira)

    def materiais(self):
        return [criar_material("Louça", self.cor, rugosidade=0.12), criar_metal(self.metal_preto),
                criar_material("Água", (0.72, 0.9, 0.95, 1.0), rugosidade=0.0, transmissao=1.0,
                               ior=1.33)]
