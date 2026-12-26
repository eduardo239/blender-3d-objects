# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import EIXO_Z, barra, vasilha
from ..eletro import Montagem, criar_inox
from ..geometria import anel_retangular, juntar, ligar_aneis

FORA, DENTRO = range(2)


def criar_tigelas(diametro, altura, parede, quantidade, arranjo):
    m = Montagem()
    r, h = diametro / 2, min(altura, diametro * 0.9)
    parede = min(parede, r * 0.08, h * 0.08)
    canto = min(r * 0.2, h * 0.2)

    def contorno(z):
        return r * (0.5 + 0.5 * (1 - (1 - min(1.0, z / h)) ** 2.2) ** 0.75)

    # Cada tigela é um pouco menor que a anterior.
    menor, x, z = 0.82, 0.0, 0.0
    for i in range(quantidade):
        s = menor ** i
        vasilha(m, lambda a, s=s: contorno(a / s) * s, h * s, parede * s, parede * s * 1.3,
                canto * s, z, FORA, DENTRO, 48, x)
        if arranjo == 'LADO':
            x += r * s + r * s * menor + r * 0.12
            continue
        # Sobe a próxima até ela caber dentro desta.
        s2 = s * menor
        sobe = parede * s * 1.3
        while any(contorno(a / s2) * s2 > contorno((a + sobe) / s) * s - parede * s * 1.25
                  for a in (h * s2 * k / 40 for k in range(41)) if a + sobe < h * s):
            sobe += h * 0.004
        z += sobe
    if arranjo == 'LADO':
        # Centraliza a fila no cursor.
        ponta = x - r * menor ** quantidade - r * 0.12
        meio = (ponta - r) / 2
        m.partes = [([(a - meio, b, c) for a, b, c in v], f, mat) for v, f, mat in m.partes]
    return m.terminar()


def criar_travessa(formato, comprimento, largura, altura, parede, alcas):
    mx, my = comprimento / 2, min(largura, comprimento) / 2
    h = min(altura, my * 0.9)
    parede = min(parede, my * 0.08, h * 0.1)
    canto = min(h * 0.3, my * 0.2)
    abre = min(h * 0.35, my * 0.18)  # quanto a boca é maior que o fundo
    borda = min(0.012, my * 0.1)

    def anel(recuo, z):
        a, b = mx - recuo, my - recuo
        if formato == 'OVAL':
            return [(a * cos(g), b * sin(g), z) for g in (2 * pi * k / 48 for k in range(48))]
        return anel_retangular(0.0, 0.0, a, b, max(b * 0.1, my * 0.35 - recuo * 0.6), z)

    def parede_em(z):
        return borda + abre * (1 - z / h)

    fora = [anel(my * 0.75, 0.0), anel(parede_em(0) + canto * 1.5, 0.0)]
    fora += [anel(parede_em(canto * k) + canto * q, canto * k)
             for k, q in ((0.04, 0.8), (0.35, 0.22), (1.0, 0.0))]
    fora += [anel(parede_em(h * t), h * t) for t in (0.5, 0.75)]
    fora += [anel(parede_em(h - parede * 2.2), h - parede * 2.2),
             anel(borda * 0.25, h - parede * 1.2),
             anel(0.0, h - parede * 0.7), anel(0.0, h - parede * 0.2)]
    dentro = [anel(borda * 0.3, h), anel(parede_em(h) + parede, h - parede * 0.6)]
    dentro += [anel(parede_em(h * t) + parede, h * t) for t in (0.75, 0.5)]
    piso = parede * 1.2
    dentro += [anel(parede_em(piso + canto * k) + parede + canto * q, piso + canto * k)
               for k, q in ((1.0, 0.0), (0.35, 0.22), (0.04, 0.8))]
    dentro += [anel(parede_em(0) + parede + canto * 1.6, piso), anel(my * 0.76, piso)]
    aneis = fora + dentro
    n = len(aneis[0])
    verts, faces = ligar_aneis(aneis)
    indices = [FORA if i < len(fora) else DENTRO for i in range(len(aneis) - 1) for _ in range(n)]
    m = Montagem()
    m.partes.append((verts, faces, indices + [FORA, DENTRO]))
    if alcas:
        w, sai = my * 0.42, min(0.03, mx * 0.15)
        z = h - parede * 0.7
        x = mx - borda * 0.8
        if formato == 'OVAL':
            x = mx * (1 - (w / my) ** 2) ** 0.5 - borda * 0.8
        g = min(0.012, h * 0.2)
        for s in (-1, 1):
            barra(m, [(s * x, -s * w, z), (s * (mx + sai * 0.6), -s * w * 0.95, z),
                      (s * (mx + sai), -s * w * 0.5, z), (s * (mx + sai), s * w * 0.5, z),
                      (s * (mx + sai * 0.6), s * w * 0.95, z), (s * x, s * w, z)], EIXO_Z,
                  g * 0.7, g, FORA, 4)
    return juntar(m.partes)


class Louca(ObjetoBase):
    """O que tigelas e travessas têm em comum."""
    material: EnumProperty(name="Material", items=(
        ('CERAMICA', "Cerâmica", ""), ('VIDRO', "Vidro", ""), ('INOX', "Inox", "")))
    cor_dentro: prop_cor((0.78, 0.75, 0.68, 1.0), "Cor por dentro")

    @property
    def acabamento(self):
        cores = {'CERAMICA': ("cor", "cor_dentro"), 'VIDRO': (), 'INOX': ()}
        return ("material", *cores[self.material], "suavizacao")

    def materiais(self):
        if self.material == 'CERAMICA':
            return [criar_material("Cerâmica", self.cor, rugosidade=0.18),
                    criar_material("Cerâmica por dentro", self.cor_dentro, rugosidade=0.15)]
        if self.material == 'VIDRO':
            return [criar_material("Vidro", (1.0, 1.0, 1.0, 1.0), rugosidade=0.0,
                                   transmissao=1.0)] * 2
        return [criar_inox("Inox", (0.62, 0.62, 0.62, 1.0))] * 2


class MESH_OT_objetos_tigelas(Louca, bpy.types.Operator):
    """Adiciona um jogo de tigelas na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tigelas"
    bl_label = "Tigelas"

    icone = 'SPHERECURVE'
    grupos = (("Tigelas", ("quantidade", "arranjo", "diametro", "altura", "parede")),)

    quantidade: IntProperty(name="Quantidade", default=3, min=1, max=5)
    arranjo: EnumProperty(name="Arranjo", items=(
        ('DENTRO', "Uma dentro da outra", ""), ('LADO', "Lado a lado", "")))
    diametro: medida("Diâmetro da maior", 0.24, 0.08, 0.4)
    altura: medida("Altura da maior", 0.11, 0.03, 0.2)
    parede: medida("Espessura", 0.004, 0.001, 0.01)
    cor: prop_cor((0.09, 0.24, 0.25, 1.0))

    def gerar(self):
        return criar_tigelas(self.diametro, self.altura, self.parede, self.quantidade, self.arranjo)


class MESH_OT_objetos_travessa(Louca, bpy.types.Operator):
    """Adiciona uma travessa na posição do cursor 3D"""
    bl_idname = "mesh.objetos_travessa"
    bl_label = "Travessa"

    icone = 'META_PLANE'
    grupos = (("Travessa", ("formato", "comprimento", "largura", "altura", "parede", "alcas")),)

    formato: EnumProperty(name="Formato", items=(
        ('RETANGULAR', "Retangular", ""), ('OVAL', "Oval", "")))
    comprimento: medida("Comprimento", 0.34, 0.12, 0.6)
    largura: medida("Largura", 0.22, 0.08, 0.4)
    altura: medida("Altura", 0.06, 0.02, 0.12)
    parede: medida("Espessura", 0.005, 0.002, 0.01)
    alcas: BoolProperty(name="Alças", default=True)
    cor: prop_cor((0.42, 0.1, 0.05, 1.0))

    def gerar(self):
        return criar_travessa(self.formato, self.comprimento, self.largura, self.altura,
                              self.parede, self.alcas)
