# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, radians, sin
from random import Random

import bpy
from bpy.props import EnumProperty, IntProperty

from ..base import ObjetoBase, criar_arte, criar_tecido, medida, prop_cor
from ..geometria import inclinar, juntar, travesseiro, virar
from ..rotacao import girar
from .quadros import PALETAS


def criar_redonda(raio, grossura):
    """Almofada redonda em pé, de frente para -Y."""
    perfil = [(raio * k, z * grossura / 2) for k, z in (
        (0.15, -0.8), (0.4, -0.98), (0.65, -1.0), (0.86, -0.8), (0.97, -0.4), (1.0, 0.0),
        (0.97, 0.4), (0.86, 0.8), (0.65, 1.0), (0.4, 0.98), (0.15, 0.8))]
    verts, faces = girar(perfil, 32)
    return [(x, -h, z + raio) for x, z, h in verts], faces


def criar_geometria(quantidade, formato, tamanho, grossura, arrumacao, semente):
    sorte = Random(semente)
    largura = tamanho * (1.5 if formato == 'RETANGULAR' else 1.0)
    grossura = min(grossura, tamanho * 0.6)
    partes = []
    for i in range(quantidade):
        if formato == 'REDONDA':
            verts, faces = criar_redonda(tamanho / 2, grossura)
        else:
            verts, faces = travesseiro(largura, tamanho, grossura)
        if arrumacao == 'PILHA':
            # Deitadas uma em cima da outra, cada uma um pouco torta.
            verts = [(x, z - tamanho / 2, y + grossura * 0.5) for x, y, z in verts]
            faces = [tuple(reversed(face)) for face in faces]
            verts = virar(verts, sorte.uniform(-0.25, 0.25))
            verts = [(x, y, z + i * grossura * 0.86) for x, y, z in verts]
        else:
            # Em fila, encostadas para trás e alternando entre a frente e o fundo.
            x = (i - (quantidade - 1) / 2) * largura * 0.8
            atras = grossura * 0.5 + tamanho * sin(radians(18))
            y = -atras - (grossura * 1.02 if i % 2 else 0.0)
            tomba = sorte.uniform(-0.07, 0.07)
            c, s = cos(tomba), sin(tomba)
            sobe = largura / 2 * abs(s) * 0.7
            verts = [(a * c - h * s, b, h * c + a * s + sobe) for a, b, h in verts]
            verts = inclinar(verts, radians(18), 0.0, 0.0)
            verts = [(a + x, b + y, h) for a, b, h in verts]
        partes.append((verts, faces, i % 3))
    return juntar(partes)


class MESH_OT_objetos_almofadas(ObjetoBase, bpy.types.Operator):
    """Adiciona almofadas em cima da superfície marcada pelo cursor 3D"""
    bl_idname = "mesh.objetos_almofadas"
    bl_label = "Almofadas"

    icone = 'MATCLOTH'
    grupos = (("Almofadas",
               ("quantidade", "formato", "tamanho", "grossura", "arrumacao", "semente")),)

    quantidade: IntProperty(name="Quantidade", default=3, min=1, max=8)
    formato: EnumProperty(name="Formato", items=(
        ('QUADRADA', "Quadrada", ""), ('RETANGULAR', "Retangular", ""),
        ('REDONDA', "Redonda", "")))
    tamanho: medida("Tamanho", 0.45, 0.2, 0.8)
    grossura: medida("Grossura", 0.17, 0.05, 0.3)
    arrumacao: EnumProperty(name="Arrumação", items=(
        ('FILA', "Encostadas", "Em fila, apoiadas para trás"),
        ('PILHA', "Empilhadas", "Deitadas uma em cima da outra")))
    semente: IntProperty(name="Variação", description="Muda a posição e a estampa",
                         default=1, min=0, max=1000)
    estampa: EnumProperty(name="Estampa", items=(
        ('LISA', "Lisas", "Só as cores escolhidas"),
        ('UMA', "Uma estampada", "A segunda almofada tem estampa"),
        ('TODAS', "Todas estampadas", "")), default='UMA')
    paleta: EnumProperty(name="Cores da estampa", items=(
        ('TERRA', "Terra", ""), ('MAR', "Mar", ""), ('FOLHAS', "Folhas", ""),
        ('PRETO_BRANCO', "Preto e branco", "")))
    cor: prop_cor((0.5, 0.2, 0.08, 1.0), "Cor 1")
    cor2: prop_cor((0.66, 0.58, 0.46, 1.0), "Cor 2")
    cor3: prop_cor((0.1, 0.2, 0.2, 1.0), "Cor 3")

    @property
    def acabamento(self):
        cores = {'LISA': ("cor", "cor2", "cor3"), 'UMA': ("paleta", "cor", "cor3"),
                 'TODAS': ("paleta",)}[self.estampa]
        return ("estampa", *cores, "suavizacao")

    def gerar(self):
        return criar_geometria(self.quantidade, self.formato, self.tamanho, self.grossura,
                               self.arrumacao, self.semente)

    def materiais(self):
        lista = []
        for i, cor in enumerate((self.cor, self.cor2, self.cor3)):
            if self.estampa == 'TODAS' or (self.estampa == 'UMA' and i == 1):
                lista.append(criar_arte(f"Estampa {i + 1}", PALETAS[self.paleta],
                                        self.semente + i * 3, 1.6 / self.tamanho))
            else:
                lista.append(criar_tecido(f"Tecido {i + 1}", cor, 700.0))
        return lista
