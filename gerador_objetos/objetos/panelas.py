# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty

from ..base import ObjetoBase, criar_material, criar_vidro_plano, medida, prop_cor
from ..cozinha import alca_lateral, cabo_longo, tampa, vasilha
from ..eletro import Montagem, criar_inox

FORA, DENTRO, CABO, METAL, VIDRO, CLARA, GEMA = range(7)


def criar_panela(tipo, diametro, altura, tampa_tipo, cabo):
    m = Montagem()
    r = diametro / 2
    h = min(altura, diametro * 2)
    parede = min(0.003, r * 0.05, h * 0.05)
    canto = min(r * 0.18, h * 0.25)
    vasilha(m, lambda z: r * (0.975 + 0.025 * z / h), h, parede, parede * 1.4, canto, 0.0, FORA,
            DENTRO, 48)
    g = min(0.013, h * 0.13)
    if tipo == 'CACAROLA':
        for s in (-1, 1):
            alca_lateral(m, r, h * 0.8, min(0.1, r), min(0.036, r * 0.36), g, CABO, s)
    else:
        cabo_longo(m, r, h * 0.8, cabo, CABO, METAL, 0.05 if tipo == 'PRESSAO' else 0.14)
    if tipo == 'PRESSAO':
        alca_lateral(m, r, h * 0.8, r * 0.7, min(0.034, r * 0.3), g * 1.2, CABO, -1)
        # Tampa travada, com o cabo de cima, o pino e a válvula.
        z, a = h * 0.985, r * 0.06
        m.disco([(r * 0.4, z), (r * 1.02, z), (r * 1.055, z + a * 0.4), (r * 1.05, z + a * 1.6),
                 (r * 0.98, z + a * 2.3), (r * 0.8, z + a * 3.1), (r * 0.5, z + a * 3.7),
                 (r * 0.2, z + a * 3.9)], 0.0, 0.0, 0.0, FORA, lados=48)
        cabo_longo(m, r * 1.02, z + a * 1.4, cabo * 0.96, CABO, METAL, 0.05)
        m.caixa((r * 0.62, -r * 0.13, z + a * 2.2), (r * 1.12, r * 0.13, z + a * 4.4), CABO,
                r * 0.03)
        topo = z + a * 3.8
        p = r * 0.1
        m.disco([(p * 0.2, topo - a * 0.4), (p * 0.45, topo - a * 0.4), (p * 0.45, topo + p * 0.5),
                 (p, topo + p * 0.55), (p * 1.05, topo + p * 1.4), (p * 0.75, topo + p * 2),
                 (p * 0.3, topo + p * 2.05)], 0.0, 0.0, 0.0, METAL, lados=24)
        m.disco([(p * 0.2, topo - a * 0.8), (p * 0.55, topo - a * 0.8), (p * 0.5, topo + p * 0.3),
                 (p * 0.2, topo + p * 0.35)], -r * 0.4, 0.0, 0.0, CABO, lados=16)
    elif tampa_tipo != 'SEM':
        tampa(m, r * 0.995, h, r * 0.2, VIDRO if tampa_tipo == 'VIDRO' else FORA, METAL, CABO)
    return m.terminar()


def criar_frigideira(diametro, altura, cabo, com_tampa, ovo):
    m = Montagem()
    r = diametro / 2
    h = min(altura, r)
    parede = min(0.003, r * 0.04, h * 0.1)
    canto = min(r * 0.12, h * 0.3)
    vasilha(m, lambda z: r * (0.8 + 0.2 * (z / h) ** 0.85), h, parede, parede * 1.3, canto, 0.0,
            FORA, DENTRO, 48)
    cabo_longo(m, r * 0.965, h * 0.78, cabo, CABO, METAL, 0.2)
    if com_tampa:
        tampa(m, r * 0.995, h, r * 0.18, VIDRO, METAL, CABO)
    if ovo:
        e = min(0.055, r * 0.46)
        z = parede * 1.3 - 0.0004
        ovos = Montagem()
        ovos.disco([(e * 0.3, z), (e * 0.96, z), (e, z + e * 0.03), (e * 0.93, z + e * 0.065),
                    (e * 0.6, z + e * 0.09), (e * 0.3, z + e * 0.13)], 0.0, 0.0, 0.0, CLARA,
                    lados=40)
        verts, faces, material = ovos.partes[0]
        soltos = []
        for i, (x, y, alto) in enumerate(verts):
            a = 2 * pi * (i % 40) / 40
            k = 1 + 0.13 * sin(3 * a + 0.6) + 0.07 * cos(5 * a)
            soltos.append((x * k - r * 0.1, y * k + r * 0.08, alto))
        m.partes.append((soltos, faces, material))
        q = e * 0.36
        m.disco([(q * 0.4, z + e * 0.06), (q, z + e * 0.08), (q * 0.97, z + e * 0.2),
                 (q * 0.75, z + e * 0.32), (q * 0.35, z + e * 0.38)], -r * 0.1, r * 0.08, 0.0, GEMA,
                lados=28)
    return m.terminar()


class Panela(ObjetoBase):
    """O que panela e frigideira têm em comum."""
    material: EnumProperty(name="Material", items=(
        ('INOX', "Inox", "Aço escovado"),
        ('ANTIADERENTE', "Antiaderente", "Pintada por fora e preta por dentro"),
        ('ESMALTADA', "Esmaltada", "Colorida por fora e clara por dentro"),
        ('FERRO', "Ferro", "Preta e fosca")))
    cor_cabo: prop_cor((0.02, 0.02, 0.022, 1.0), "Cor do cabo")

    @property
    def acabamento(self):
        pintada = self.material in {'ANTIADERENTE', 'ESMALTADA'}
        return ("material", *(("cor",) if pintada else ()), "cor_cabo", "suavizacao")

    def materiais(self):
        preto = (0.022, 0.022, 0.024, 1.0)
        if self.material == 'INOX':
            fora = dentro = criar_inox("Inox", (0.6, 0.6, 0.6, 1.0))
        elif self.material == 'FERRO':
            fora = dentro = criar_material("Ferro fundido", preto, metalico=0.3, rugosidade=0.55)
        elif self.material == 'ANTIADERENTE':
            fora = criar_material("Pintura", self.cor, rugosidade=0.28)
            dentro = criar_material("Antiaderente", preto, rugosidade=0.42)
        else:
            fora = criar_material("Esmalte", self.cor, rugosidade=0.12)
            dentro = criar_material("Esmalte claro", (0.78, 0.74, 0.66, 1.0), rugosidade=0.15)
        return [
            fora, dentro,
            criar_material("Cabo", self.cor_cabo, rugosidade=0.4),
            criar_material("Metal", (0.62, 0.62, 0.62, 1.0), metalico=1.0, rugosidade=0.22),
            criar_vidro_plano("Vidro da tampa"),
            criar_material("Clara", (0.85, 0.83, 0.78, 1.0), rugosidade=0.3),
            criar_material("Gema", (0.9, 0.36, 0.02, 1.0), rugosidade=0.2),
        ]


class MESH_OT_objetos_panela(Panela, bpy.types.Operator):
    """Adiciona uma panela na posição do cursor 3D"""
    bl_idname = "mesh.objetos_panela"
    bl_label = "Panela"

    icone = 'MESH_CYLINDER'

    tipo: EnumProperty(name="Tipo", items=(
        ('CACAROLA', "Caçarola", "Com duas alças"),
        ('CABO', "Com cabo", "Um cabo longo"),
        ('PRESSAO', "De pressão", "")))
    diametro: medida("Diâmetro", 0.22, 0.1, 0.4)
    altura: medida("Altura", 0.12, 0.05, 0.3)
    cabo: medida("Comprimento do cabo", 0.18, 0.1, 0.25)
    tampa: EnumProperty(name="Tampa", items=(
        ('VIDRO', "Vidro", ""), ('METAL', "Igual à panela", ""), ('SEM', "Sem tampa", "")))
    cor: prop_cor((0.5, 0.035, 0.02, 1.0))

    @property
    def grupos(self):
        cabo = ("cabo",) if self.tipo != 'CACAROLA' else ()
        com_tampa = ("tampa",) if self.tipo != 'PRESSAO' else ()
        return (("Panela", ("tipo", "diametro", "altura", *cabo, *com_tampa)),)

    def gerar(self):
        return criar_panela(self.tipo, self.diametro, self.altura, self.tampa, self.cabo)


class MESH_OT_objetos_frigideira(Panela, bpy.types.Operator):
    """Adiciona uma frigideira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_frigideira"
    bl_label = "Frigideira"

    icone = 'PROP_CON'
    grupos = (("Frigideira", ("diametro", "altura", "cabo", "tampa", "ovo")),)

    material: EnumProperty(name="Material", default='ANTIADERENTE', items=(
        ('INOX', "Inox", "Aço escovado"),
        ('ANTIADERENTE', "Antiaderente", "Pintada por fora e preta por dentro"),
        ('ESMALTADA', "Esmaltada", "Colorida por fora e clara por dentro"),
        ('FERRO', "Ferro", "Preta e fosca")))
    diametro: medida("Diâmetro", 0.26, 0.12, 0.4)
    altura: medida("Altura", 0.048, 0.025, 0.1)
    cabo: medida("Comprimento do cabo", 0.19, 0.1, 0.28)
    tampa: BoolProperty(name="Tampa de vidro", default=False)
    ovo: BoolProperty(name="Ovo frito", default=False)
    cor: prop_cor((0.05, 0.05, 0.055, 1.0))

    def gerar(self):
        return criar_frigideira(self.diametro, self.altura, self.cabo, self.tampa, self.ovo)
