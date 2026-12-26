# SPDX-License-Identifier: GPL-3.0-or-later
"""Vassoura, rodo e balde."""

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_madeira, criar_material, medida, prop_cor
from ..cozinha import liquido, rosca, vasilha
from ..eletro import Montagem
from ..geometria import tubo
from ..pecas import corda

CABO, CORPO, CERDAS, METAL = range(4)
AGUA = 2


def criar_cabo(m, z0, altura):
    """Cabo redondo em pé, com ponteira em cima, e a luva que o prende."""
    r = 0.0115
    m.disco([(r * 0.4, z0), (r, z0), (r, z0 + 0.02), (r, altura * 0.35), (r, altura * 0.65),
             (r, altura - 0.05), (r * 0.4, altura - 0.05)], 0.0, 0.0, 0.0, CABO, lados=16)
    m.disco([(r * 0.4, altura - 0.055), (r * 1.18, altura - 0.055), (r * 1.18, altura - 0.012),
             (r * 0.9, altura - 0.003), (r * 0.4, altura)], 0.0, 0.0, 0.0, CORPO, lados=16)
    m.disco([(r * 0.5, z0 - 0.02), (r * 1.9, z0 - 0.02), (r * 1.7, z0 + 0.02), (r * 1.4, z0 + 0.06),
             (r * 1.35, z0 + 0.064), (r * 0.5, z0 + 0.064)], 0.0, 0.0, 0.0, CORPO, lados=20)


def criar_vassoura(altura, largura):
    m = Montagem()
    w, d = largura / 2, 0.026
    z0, z1 = 0.085, 0.118
    m.almofada((-w, -d, z0), (w, d, z1), 0.012, CORPO)
    criar_cabo(m, z1 + 0.012, altura)
    # Tufos de cerdas, que abrem para as pontas.
    colunas = max(6, min(30, round(largura / 0.019)))
    for i in range(colunas):
        u = (i + 0.5) / colunas * 2 - 1
        for j in range(4):
            v = (j + 0.5) / 4 * 2 - 1
            x, y = u * (w - 0.008), v * (d - 0.004)
            sai = 0.002 * ((i * 5 + j * 3) % 4 - 1.5)
            fora = (x + u * 0.022 + sai, y + v * 0.014 - sai)
            baixo = 0.002 * ((i * 3 + j) % 3)
            m.partes.append((*tubo([(*fora, baixo),
                                    (x + (fora[0] - x) * 0.93, y + (fora[1] - y) * 0.93,
                                                    baixo + 0.008),
                                    (x + (fora[0] - x) * 0.4, y + (fora[1] - y) * 0.4, 0.045),
                                    (x, y, z0 + 0.006)], [0.0068, 0.0072, 0.006, 0.0042], 7),
                                    CERDAS))
    return m.terminar()


def criar_rodo(altura, largura):
    m = Montagem()
    w = largura / 2
    m.almofada((-w, -0.016, 0.036), (w, 0.016, 0.066), 0.007, CORPO)
    # Duas lâminas de borracha.
    for y in (-0.006, 0.006):
        m.caixa((-w + 0.004, y - 0.002, 0.0), (w - 0.004, y + 0.002, 0.042), CERDAS, 0.0008)
    criar_cabo(m, 0.078, altura)
    for s in (-1, 1):
        corda(m, [(s * w * 0.45, 0.0, 0.06), (s * w * 0.25, 0.0, 0.1), (s * 0.01, 0.0, 0.135)],
              0.005, CORPO, 10)
    return m.terminar()


def criar_balde(altura, diametro, agua, alca):
    m = Montagem()
    r, h = diametro / 2, altura
    parede = 0.003

    def raio(z):
        return r * (0.76 + 0.24 * z / h)

    canto = r * 0.08
    vasilha(m, raio, h, parede, parede * 1.4, canto, 0.0, CORPO, CORPO, 48)
    rosca(m, r, 0.0045, 0.0, 0.0, h - 0.003, CORPO, 48)
    rosca(m, raio(h * 0.84) + 0.0005, 0.0022, 0.0, 0.0, h * 0.84, CORPO, 48)
    z = h - 0.022
    for s in (-1, 1):
        x = s * raio(z)
        m.almofada((min(x - s * 0.004, x + s * 0.012), -0.02, z - 0.02),
                   (max(x - s * 0.004, x + s * 0.012), 0.02, z + 0.016), 0.005, CORPO)
    # A alça fica em pé ou caída para a frente.
    p = r + 0.0085
    if alca == 'EM_PE':
        def lugar(a, b):
            return a, 0.0, z + b
    else:
        def lugar(a, b):
            return a, -b * 0.985, z + 0.012 - b * 0.03 + 0.03 * min(1.0, b / (p * 0.4))
    sobe = p * 1.02
    pontos = [(p, 0.0), (p * 0.985, sobe * 0.2), (p * 0.87, sobe * 0.5), (p * 0.62, sobe * 0.8),
              (p * 0.3, sobe * 0.97), (0.0, sobe), (-p * 0.3, sobe * 0.97), (-p * 0.62, sobe * 0.8),
              (-p * 0.87, sobe * 0.5), (-p * 0.985, sobe * 0.2), (-p, 0.0)]
    corda(m, [lugar(a, b) for a, b in pontos], 0.0026, METAL, 8)
    corda(m, [lugar(a, b) for a, b in ((-0.05, sobe * 0.99), (-0.02, sobe), (0.02, sobe),
                                       (0.05, sobe * 0.99))], 0.0085, CORPO, 14)
    if agua:
        liquido(m, raio, parede, parede * 1.4, canto, h * 0.68, 0.0, AGUA, 48)
    return m.terminar()


class ComCabo(ObjetoBase):
    """O que vassoura e rodo têm em comum."""
    altura: medida("Altura", 1.35, 0.8, 1.6)
    cabo: EnumProperty(name="Cabo", items=(('MADEIRA', "Madeira", ""), ('METAL', "Metal", "")))
    cor: prop_cor((0.5, 0.04, 0.03, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def criar_cabo(self):
        if self.cabo == 'MADEIRA':
            return criar_madeira("Cabo", (0.55, 0.34, 0.17, 1.0), 'Z')
        return criar_material("Cabo de metal", (0.7, 0.7, 0.7, 1.0), metalico=0.8, rugosidade=0.3)


class MESH_OT_objetos_vassoura(ComCabo, bpy.types.Operator):
    """Adiciona uma vassoura em pé na posição do cursor 3D"""
    bl_idname = "mesh.objetos_vassoura"
    bl_label = "Vassoura"

    icone = 'BRUSH_DATA'
    grupos = (("Vassoura", ("altura", "largura", "cabo")),)
    acabamento = ("cor", "cor_cerdas", "suavizacao")

    largura: medida("Largura", 0.28, 0.18, 0.6)
    cor_cerdas: prop_cor((0.5, 0.33, 0.12, 1.0), "Cor das cerdas")

    def gerar(self):
        return criar_vassoura(self.altura, self.largura)

    def materiais(self):
        return [self.criar_cabo(), criar_material("Plástico", self.cor, rugosidade=0.35),
                criar_material("Cerdas", self.cor_cerdas, rugosidade=0.75)]


class MESH_OT_objetos_rodo(ComCabo, bpy.types.Operator):
    """Adiciona um rodo em pé na posição do cursor 3D"""
    bl_idname = "mesh.objetos_rodo"
    bl_label = "Rodo"

    icone = 'MOD_SIMPLIFY'
    grupos = (("Rodo", ("altura", "largura", "cabo")),)

    largura: medida("Largura", 0.4, 0.25, 0.8)
    cor: prop_cor((0.04, 0.16, 0.42, 1.0))

    def gerar(self):
        return criar_rodo(self.altura, self.largura)

    def materiais(self):
        return [self.criar_cabo(), criar_material("Plástico", self.cor, rugosidade=0.35),
                criar_material("Borracha", (0.02, 0.02, 0.02, 1.0), rugosidade=0.7)]


class MESH_OT_objetos_balde(ObjetoBase, bpy.types.Operator):
    """Adiciona um balde na posição do cursor 3D"""
    bl_idname = "mesh.objetos_balde"
    bl_label = "Balde"

    icone = 'MESH_CYLINDER'
    grupos = (("Balde", ("altura", "diametro", "alca", "agua")),)

    altura: medida("Altura", 0.27, 0.15, 0.4)
    diametro: medida("Diâmetro", 0.29, 0.18, 0.4)
    alca: EnumProperty(name="Alça", items=(('CAIDA', "Caída", ""), ('EM_PE', "Em pé", "")))
    agua: BoolProperty(name="Água", default=False)
    cor: prop_cor((0.04, 0.2, 0.45, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_balde(self.altura, self.diametro, self.agua, self.alca)

    def materiais(self):
        plastico = criar_material("Plástico", self.cor, rugosidade=0.35)
        return [plastico, plastico,
                criar_material("Água", (0.8, 0.92, 0.97, 1.0), rugosidade=0.0, transmissao=1.0,
                               ior=1.33),
                criar_material("Arame", (0.65, 0.65, 0.65, 1.0), metalico=1.0, rugosidade=0.25)]
