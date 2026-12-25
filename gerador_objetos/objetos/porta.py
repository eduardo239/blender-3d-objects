# SPDX-License-Identifier: GPL-3.0-or-later
from math import radians

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..geometria import juntar, virar
from ..texturas import MADEIRAS, prop_textura

FOLHA, BATENTE, METAL, VIDRO = range(4)
VEIOS = 'ZZXX'
MODELOS = (('PAINEIS', "Com painéis", "Folha com dois painéis em relevo"),
           ('LISA', "Lisa", "Folha lisa"),
           ('VIDRO', "Com vidro", "Folha com vidros divididos por travessas"))


def espelhar(partes):
    """Troca a esquerda pela direita."""
    return [([(-x, y, z) for x, y, z in verts], [tuple(reversed(f)) for f in faces], material)
            for verts, faces, material in partes]


def criar_folha(largura, altura, modelo):
    """Folha com a dobradiça em x = 0 e a frente em y = 0."""
    m = Montagem()
    esp = 0.035
    z0 = min(0.008, altura * 0.01)
    lado = min(0.11, largura * 0.2)
    tudo = (0.0, z0, largura, altura)
    if modelo == 'LISA':
        m.caixa((0.0, 0.0, z0), (largura, esp, altura), FOLHA, 0.003)
    elif modelo == 'PAINEIS':
        meio = altura * 0.45
        furos = [(lado, z0 + lado * 1.6, largura - lado, meio - lado * 0.6),
                 (lado, meio + lado * 0.6, largura - lado, altura - lado * 1.1)]
        m.em_pe([tudo], furos, 0.0, esp, FOLHA)
        dentro = min(lado * 0.45, (largura - 2 * lado) * 0.2)
        for a, b, c, d in furos:
            m.caixa((a - 0.004, esp * 0.3, b - 0.004), (c + 0.004, esp * 0.7, d + 0.004), FOLHA)
            m.caixa((a + dentro, esp * 0.12, b + dentro), (c - dentro, esp * 0.88, d - dentro),
                    FOLHA, 0.006)
    else:
        furo = (lado, z0 + lado * 1.8, largura - lado, altura - lado)
        m.em_pe([tudo], [furo], 0.0, esp, FOLHA)
        a, b, c, d = furo
        m.caixa((a - 0.004, esp * 0.42, b - 0.004), (c + 0.004, esp * 0.58, d + 0.004), VIDRO,
                0.0005)
        fio = min(0.012, (c - a) * 0.05)
        x = (a + c) / 2
        m.caixa((x - fio, esp * 0.15, b - 0.002), (x + fio, esp * 0.85, d + 0.002), FOLHA)
        for i in range(1, 4):
            z = b + (d - b) * i / 4
            m.caixa((a - 0.002, esp * 0.2, z - fio), (c + 0.002, esp * 0.8, z + fio), FOLHA)

    # Maçaneta dos dois lados, com a barra virada para a dobradiça.
    x, z = largura - lado * 0.5, altura * 0.49
    s = min(1.0, largura / 0.7)
    r = 0.024 * s
    macaneta = Montagem()
    macaneta.disco([(r * 0.4, -0.001), (r * 0.96, -0.001), (r, 0.002), (r, 0.006), (r * 0.9, 0.009),
                    (r * 0.4, 0.009)], x, 0.0, z, METAL, True, 24)
    r = 0.009 * s
    macaneta.disco([(r * 0.4, 0.0), (r, 0.0), (r, 0.025), (r, 0.05), (r * 0.9, 0.054),
                    (r * 0.4, 0.054)], x, 0.0, z, METAL, True, 16)
    macaneta.haste([(x + r * 0.8, -0.045, z), (x - 0.05 * s, -0.047, z),
                    (x - 0.115 * s, -0.043, z)], (0.0, 0.0, 1.0), r * 2.1, r * 1.5, METAL, 4)
    atras = [([(a, esp - b, c) for a, b, c in verts], [tuple(reversed(f)) for f in faces], material)
             for verts, faces, material in macaneta.partes]
    return m.partes + macaneta.partes + atras


def criar_geometria(largura, altura, espessura, modelo, abertura, lado_direito):
    """Porta para um vão de largura x altura em uma parede que vai de y = 0 a espessura."""
    meio = largura / 2
    b = min(0.035, largura * 0.1, altura * 0.05)
    m = Montagem()
    dentro = (-meio + b, -1.0, meio - b, altura - b)
    m.em_pe([(-meio, 0.0, meio, altura)], [dentro], 0.0, espessura, BATENTE)
    g = min(0.065, largura * 0.12)
    fora = (-meio - g, 0.0, meio + g, altura + g)
    vao = (-meio + b * 0.4, -1.0, meio - b * 0.4, altura - b * 0.4)
    m.em_pe([fora], [vao], -0.012, 0.001, BATENTE)
    m.em_pe([fora], [vao], espessura - 0.001, espessura + 0.012, BATENTE)

    folga = 0.003
    x0 = -meio + b + folga
    folha = criar_folha(largura - 2 * (b + folga), altura - b - folga, modelo)
    m.partes += [(virar(verts, -abertura, x0, 0.0), faces, material)
                 for verts, faces, material in folha]
    # Batedor, onde a folha encosta quando fecha.
    c = b * 0.4
    if espessura > 0.06:
        m.em_pe([(-meio + b * 0.5, 0.0, meio - b * 0.5, altura - b * 0.5)],
                [(-meio + b + c, -1.0, meio - b - c, altura - b - c)], 0.038, 0.05, BATENTE)
    return juntar(espelhar(m.partes) if lado_direito else m.partes)


def criar_materiais(folha, cor_batente=(0.8, 0.79, 0.76, 1.0)):
    return [
        folha,
        criar_material("Batente", cor_batente, rugosidade=0.4),
        criar_material("Maçaneta", (0.6, 0.6, 0.6, 1.0), metalico=1.0, rugosidade=0.25),
        criar_vidro_plano("Vidro"),
    ]


class MESH_OT_objetos_porta(ObjetoBase, bpy.types.Operator):
    """Adiciona uma porta com batente, para um vão centrado no cursor 3D"""
    bl_idname = "mesh.objetos_porta"
    bl_label = "Porta"

    icone = 'MESH_PLANE'
    veios = VEIOS

    modelo: EnumProperty(name="Modelo", items=MODELOS)
    largura: medida("Largura do vão", 0.9, 0.5, 1.4)
    altura: medida("Altura do vão", 2.15, 1, 3)
    espessura: medida("Espessura da parede", 0.15, 0.05, 0.4)
    abertura: FloatProperty(name="Abertura", default=0.0, min=0.0, max=radians(170),
                            subtype='ANGLE')
    lado_direito: BoolProperty(
        name="Dobradiça à direita", description="Desligado, a dobradiça fica à esquerda")
    madeira: prop_textura("Madeira", MADEIRAS, 'COR')
    cor: prop_cor((0.8, 0.79, 0.76, 1.0), "Cor da folha")
    cor_batente: prop_cor((0.8, 0.79, 0.76, 1.0), "Cor do batente")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    grupos = (
        ("Porta", ("modelo", "largura", "altura", "espessura")),
        ("Folha", ("abertura", "lado_direito")),
    )

    @property
    def acabamento(self):
        return ("madeira", *(("cor",) if self.madeira == 'COR' else ()), "cor_batente",
                "suavizacao")

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.espessura, self.modelo,
                               self.abertura, self.lado_direito)

    def materiais(self):
        folha = criar_material("Folha da porta", self.cor, rugosidade=0.4)
        return criar_materiais(self.texturizar(folha, self.madeira, 0.8, 0.6), self.cor_batente)
