# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, FloatProperty

from ..base import ObjetoDeMadeira, medida, prop_cor
from ..geometria import anel_retangular, curva, juntar, ligar_aneis
from ..rotacao import girar

# Os veios seguem o comprimento de cada peça.
MADEIRA_X, MADEIRA_Y, MADEIRA_Z = range(3)


def disco(raio, z0, z1, canto, lados):
    """Disco deitado com a beira arredondada."""
    canto = min(canto, (z1 - z0) * 0.45)
    perfil = [(raio * 0.3, z0), (raio * 0.8, z0)]
    perfil += [(raio - canto + canto * sin(a), z0 + canto - canto * cos(a))
               for a in (0, pi / 4, pi / 2)]
    perfil += [(raio - canto + canto * cos(a), z1 - canto + canto * sin(a))
               for a in (0, pi / 4, pi / 2)]
    perfil += [(raio * 0.8, z1), (raio * 0.3, z1)]
    return girar(perfil, lados)


def criar_pe(inicio, fim, grossura, altura, direcao):
    """Pé em arco, que sai da coluna e desce até o chão na direção dada (0 a 3)."""
    aneis = []
    for i in range(11):
        t = i / 10
        cima = altura * curva(((0, 1.0), (0.25, 0.92), (0.75, 0.42), (1, 0.27)), t)
        baixo = altura * curva(((0, 0.42), (0.35, 0.3), (0.8, 0.0), (1, 0.0)), t)
        meio = grossura / 2 * (1 - 0.25 * t)
        contorno = anel_retangular(0.0, (cima + baixo) / 2, meio, (cima - baixo) / 2,
                                   grossura * 0.15, 0.0)
        aneis.append([(inicio + (fim - inicio) * t, y, z) for y, z, _ in contorno])
    # A ponta é um pouco menor, para a suavização arredondar.
    r, meio_z = fim + grossura * 0.06, altura * 0.135
    aneis.append([(r, y * 0.85, meio_z + (z - meio_z) * 0.85) for _, y, z in aneis[-1]])
    verts, faces = ligar_aneis(aneis)
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[direcao]
    return [(x * c - y * s, x * s + y * c, z) for x, y, z in verts], faces


def criar_geometria(diametro, altura, tampo_esp, coluna, base, abertura):
    raio = diametro / 2
    tampo_esp = min(tampo_esp, altura * 0.2, raio * 0.4)
    baixo_tampo = altura - tampo_esp
    coluna = min(coluna / 2, raio * 0.25, altura * 0.15)
    abertura = max(raio * abertura, coluna * 2.2)
    encaixe = tampo_esp * 0.3  # quanto as peças entram umas nas outras

    partes = [(*disco(raio, baixo_tampo, altura, 0.012, 64), MADEIRA_X)]

    # Apoio embaixo do tampo, que recebe a coluna.
    apoio = min(0.025, altura * 0.05)
    partes.append((*disco(max(raio * 0.4, coluna * 1.8), baixo_tampo - apoio,
                          baixo_tampo + encaixe, apoio * 0.3, 40), MADEIRA_X))

    # Coluna torneada.
    if base == 'PES':
        alto_pe = min(altura * 0.32, abertura * 0.6)
        z0 = alto_pe * 0.32
        for direcao in range(4):
            partes.append((*criar_pe(coluna * 0.5, abertura, coluna * 1.1, alto_pe, direcao),
                           MADEIRA_Y if direcao % 2 else MADEIRA_X))
    else:
        grosso = min(0.04, altura * 0.08)
        z0 = grosso * 0.7
        partes.append((*disco(abertura, 0.0, grosso, grosso * 0.4, 48), MADEIRA_X))
    z1 = baixo_tampo - apoio * 0.5
    contorno = ((0, 1.25), (0.3, 1.25), (0.5, 0.85), (0.75, 0.75), (0.93, 1.05), (1, 1.5))
    perfil = [(coluna * 0.4, z0), (coluna * 1.1, z0)]
    perfil += [(coluna * curva(contorno, t), z0 + (z1 - z0) * t)
               for t in (0.015, 0.05, 0.15, 0.25, 0.32, 0.4, 0.5, 0.62, 0.75, 0.84,
                         0.92, 0.97, 1.0)]
    perfil.append((coluna * 0.4, z1))
    partes.append((*girar(perfil, 32), MADEIRA_Z))
    return juntar(partes)


class MESH_OT_objetos_mesa_redonda(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma mesa de jantar redonda, de pé central, na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa_redonda"
    bl_label = "Mesa de jantar redonda"

    icone = 'MESH_CYLINDER'
    veios = 'XYZ'
    grupos = (
        ("Mesa", ("diametro", "altura", "tampo_esp")),
        ("Pé central", ("base", "coluna", "abertura")),
    )

    diametro: medida("Diâmetro", 1.2, 0.3, 2.5)
    altura: medida("Altura", 0.75, 0.2, 1.2)
    tampo_esp: medida("Espessura do tampo", 0.035, 0.005, 0.12)
    base: EnumProperty(
        name="Base", items=(('PES', "Quatro pés", "Coluna com quatro pés em arco"),
                            ('DISCO', "Disco", "Coluna sobre uma base redonda")))
    coluna: medida("Grossura da coluna", 0.12, 0.03, 0.3)
    abertura: FloatProperty(
        name="Abertura da base", description="Tamanho da base em relação ao tampo",
        default=0.62, min=0.35, max=0.95, subtype='FACTOR')
    cor: prop_cor((0.36, 0.18, 0.08, 1.0))

    def gerar(self):
        return criar_geometria(self.diametro, self.altura, self.tampo_esp, self.coluna,
                               self.base, self.abertura)

    def materiais(self):
        return self.materiais_de_madeira()
