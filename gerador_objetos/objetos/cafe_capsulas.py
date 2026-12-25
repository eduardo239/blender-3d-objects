# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import criar_material, medida, prop_cor
from ..eletro import CORPO, LUZ, METAL, PRETO, Eletrodomestico, Montagem
from ..geometria import anel_retangular

RESERVATORIO, CAPSULA = 5, 6
LADO_X = (1.0, 0.0, 0.0)


def fatia(y, meio, z0, z1, raio):
    """Contorno em pé, na profundidade y, para ligar um corpo de trás para a frente."""
    return [(x, y, z) for x, z, _ in
            anel_retangular(0.0, (z0 + z1) / 2, meio, (z1 - z0) / 2, raio, 0.0)]


def criar_geometria(largura, altura, profundidade, capsulas):
    meio, menor = largura / 2, min(largura, altura, profundidade)
    pe = min(0.008, altura * 0.04)
    alto = altura - pe
    p = profundidade
    raio = min(largura, alto) * 0.22

    m = Montagem()
    # Corpo: uma coluna que avança em uma cabeça por cima da xícara. (y, largura, baixo, cima)
    cabeca = 0.6
    corpo = ((0.262, 0.5, 0.2, 0.8), (0.262, 0.93, 0.02, 0.955), (0.27, 0.97, 0.004, 0.975),
             (0.29, 0.98, 0.0, 0.985), (0.4, 1.0, 0.0, 1.0), (0.5, 1.0, 0.0, 1.0),
             (0.56, 1.0, 0.0, 0.995), (0.575, 1.0, 0.02, 0.993), (0.585, 1.0, cabeca - 0.03, 0.992),
             (0.61, 1.0, cabeca, 0.99), (0.7, 0.99, cabeca, 0.965), (0.8, 0.96, cabeca, 0.925),
             (0.86, 0.92, cabeca + 0.004, 0.89), (0.885, 0.86, cabeca + 0.02, 0.86),
             (0.895, 0.74, cabeca + 0.05, 0.82), (0.897, 0.4, cabeca + 0.09, 0.77))
    # Os anéis vão de trás para a frente, ou seja, na direção -Y.
    m.aneis([fatia(-p * y, meio * w, pe + alto * a, pe + alto * b, raio * w)
             for y, w, a, b in corpo], CORPO)

    # Reservatório de água atrás, com tampa.
    z0, z1 = pe + alto * 0.03, pe + alto * 0.86
    yr, prof = -p * 0.13, p * 0.125
    c = menor * 0.02

    def anel(z, folga=0.0):
        return anel_retangular(0.0, yr, meio * 0.9 - folga, prof - folga, raio, z)

    fundo = min(meio, prof)
    m.aneis([anel(z0, fundo * 0.5), anel(z0, c), anel(z0 + c, c * 0.1),
             *(anel(z0 + (z1 - z0) * t) for t in (0.2, 0.5, 0.8)), anel(z1 - c * 0.5),
             anel(z1), anel(z1, fundo * 0.5)], RESERVATORIO)
    z2 = z1 + alto * 0.045
    m.aneis([anel(z1 - 0.0005, fundo * 0.5), anel(z1 - 0.0005, -c * 0.1),
             anel(z1 + c * 0.2, -c * 0.2), anel(z2 - c * 0.4, -c * 0.2), anel(z2, c * 0.4),
             anel(z2, fundo * 0.5)], PRETO)

    # Base com a bandeja da xícara.
    zb = pe + alto * 0.09

    def anel_base(z, folga=0.0):
        return anel_retangular(0.0, -p * 0.77, meio * 0.94 - folga, p * 0.23 - folga,
                               meio * 0.5, z)

    m.aneis([anel_base(pe, meio * 0.4), anel_base(pe, c), anel_base(pe + c * 0.6),
             anel_base(zb - c * 0.6), anel_base(zb, c), anel_base(zb, meio * 0.4)], PRETO)
    grade = min(meio * 0.7, p * 0.16)
    yx = -p * 0.76
    m.disco([(grade * 0.3, 0.0), (grade, 0.0), (grade, alto * 0.012), (grade * 0.94, alto * 0.016),
             (grade * 0.3, alto * 0.016)], 0.0, yx, zb - alto * 0.004, METAL, lados=40)
    for i in range(-3, 4):
        x = grade * 0.23 * i
        y = ((grade * 0.82) ** 2 - x * x) ** 0.5
        m.caixa((x - grade * 0.04, yx - y, zb + alto * 0.008),
                (x + grade * 0.04, yx + y, zb + alto * 0.0135), PRETO, 0.0004)
    for sx in (-1, 1):
        for y in (-p * 0.34, -p * 0.52, -p * 0.88):
            r = meio * 0.14
            m.disco([(r * 0.5, 0.0), (r, 0.0), (r, pe * 1.3), (r * 0.5, pe * 1.3)],
                    sx * meio * 0.55, y, 0.0, PRETO, lados=12)

    # Bico de saída do café.
    r = min(meio * 0.42, p * 0.06)
    zc = pe + alto * cabeca
    m.disco([(r * 0.3, -alto * 0.09), (r * 0.5, -alto * 0.09), (r * 0.56, -alto * 0.05),
             (r, -alto * 0.035), (r, 0.0), (r, alto * 0.01), (r * 0.4, alto * 0.01)],
            0.0, yx, zc, PRETO, lados=24)

    # Alavanca de metal, deitada sobre a cabeça.
    esp = alto * 0.03
    m.haste([(0.0, -p * 0.47, pe + alto * 0.99), (0.0, -p * 0.55, pe + alto * 1.02),
             (0.0, -p * 0.7, pe + alto * 1.0), (0.0, -p * 0.84, pe + alto * 0.945),
             (0.0, -p * 0.93, pe + alto * 0.9)], LADO_X, meio * 1.05, esp, METAL, 4)
    # Botões de café curto e longo.
    r = min(meio * 0.13, p * 0.03)
    for s in (-1, 1):
        m.disco([(r * 0.5, -0.003), (r, -0.003), (r, 0.001), (r * 0.5, 0.0014)],
                s * meio * 0.3, -p * 0.39, altura, LUZ, lados=16)

    # Cápsulas em pé, ao lado da máquina.
    for i in range(capsulas):
        r = 0.0185
        m.disco([(r * 0.5, 0.0), (r * 0.95, 0.0), (r, 0.0004), (r, 0.001), (r * 0.82, 0.0014),
                 (r * 0.8, 0.003), (r * 0.66, 0.02), (r * 0.6, 0.0225), (r * 0.42, 0.027),
                 (r * 0.2, 0.0285)],
                meio + 0.035 + 0.042 * (i // 3), -p * 0.9 + 0.045 * (i % 3) + 0.02 * (i // 3 % 2),
                0.0, CAPSULA, lados=24)
    return m.terminar()


class MESH_OT_objetos_cafe_capsulas(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma cafeteira de cápsulas na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cafe_capsulas"
    bl_label = "Cafeteira de cápsulas"

    icone = 'MOD_FLUIDSIM'
    grupos = (
        ("Cafeteira", ("largura", "altura", "profundidade", "inox")),
        ("Cápsulas", ("capsulas", "cor_capsula")),
    )

    largura: medida("Largura", 0.13, 0.08, 0.3)
    altura: medida("Altura", 0.25, 0.15, 0.4)
    profundidade: medida("Profundidade", 0.36, 0.2, 0.5)
    capsulas: IntProperty(
        name="Quantidade", description="Cápsulas ao lado da máquina (0 deixa sem)",
        default=3, min=0, max=12)
    cor_capsula: prop_cor((0.45, 0.16, 0.05, 1.0), "Cor das cápsulas")
    inox: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=False)
    cor: prop_cor((0.5, 0.02, 0.02, 1.0))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.capsulas)

    def materiais(self):
        return [
            *super().materiais(),
            criar_material("Reservatório", (0.75, 0.85, 0.9, 1.0), rugosidade=0.03,
                           transmissao=1.0, ior=1.2),
            criar_material("Cápsula", self.cor_capsula, metalico=1.0, rugosidade=0.3),
        ]
