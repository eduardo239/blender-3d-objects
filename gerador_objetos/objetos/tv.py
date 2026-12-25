# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_arte, criar_material, medida, prop_cor
from ..eletro import Montagem

CORPO, TELA, SUPORTE, LUZ = range(4)


def criar_geometria(polegadas, suporte, centro):
    diagonal = polegadas * 0.0254
    larg, alto = diagonal * 0.8716, diagonal * 0.4903  # 16:9
    b = 0.006 + diagonal * 0.002  # borda
    fina = 0.012 + diagonal * 0.006
    meio = larg / 2 + b
    m = Montagem()
    if suporte == 'PES':
        prof = 0.14 + diagonal * 0.1
        y, z0 = -prof / 2, 0.05 + diagonal * 0.015
    else:
        y, z0 = -0.05, centro - alto / 2 - b
    queixo = b * 1.8
    z1 = z0 + alto + b + queixo

    m.caixa((-meio, y - fina, z0), (meio, y, z1), CORPO, 0.003)
    m.caixa((-larg / 2, y - fina - 0.0012, z0 + queixo), (larg / 2, y - fina + 0.002, z1 - b), TELA,
            0.0005)
    # Caixa mais grossa atrás, onde fica a eletrônica.
    m.caixa((-meio * 0.6, y - 0.002, z0 + alto * 0.08), (meio * 0.6, y + 0.03, z0 + alto * 0.6),
            CORPO, 0.008)
    m.caixa((-0.012, y - fina - 0.001, z0 + queixo * 0.35), (0.012, y - fina + 0.001,
                                                          z0 + queixo * 0.6), LUZ, 0.0003)
    if suporte == 'PES':
        g = 0.008 + diagonal * 0.003
        for s in (-1, 1):
            x = s * meio * 0.68
            m.haste([(x, y - fina / 2, z0 + 0.012), (x, y - fina / 2 - prof * 0.12, z0 * 0.55),
                     (x, -prof * 0.94, g * 0.5)], (1.0, 0.0, 0.0), g * 2.2, g, SUPORTE, 4)
            m.haste([(x, y - fina / 2, z0 + 0.012), (x, y - fina / 2 + prof * 0.12, z0 * 0.55),
                     (x, -prof * 0.06, g * 0.5)], (1.0, 0.0, 0.0), g * 2.2, g, SUPORTE, 4)
    else:
        c = z0 + alto * 0.45
        w = min(0.2, larg * 0.3)
        m.caixa((-w, y + 0.02, c - w * 0.6), (w, 0.0, c + w * 0.6), SUPORTE)
    return m.terminar()


class MESH_OT_objetos_tv(ObjetoBase, bpy.types.Operator):
    """Adiciona uma TV na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tv"
    bl_label = "TV"

    icone = 'DESKTOP'
    acabamento = ("ligada", "cor", "suavizacao")

    polegadas: IntProperty(name="Polegadas", description="Diagonal da tela", default=55,
                           min=15, max=120)
    suporte: EnumProperty(name="Suporte", items=(
        ('PES', "Com pés", "Apoiada no móvel, na altura do cursor"),
        ('PAREDE', "Na parede", "Presa à parede, com o cursor marcando o chão")))
    centro: medida("Altura do centro ao chão", 1.15, 0.3, 2.5)
    ligada: BoolProperty(name="Ligada", description="Mostra uma imagem colorida na tela",
                         default=False)
    cor: prop_cor((0.015, 0.015, 0.016, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        return (("TV", ("polegadas", "suporte",
                        *(("centro",) if self.suporte == 'PAREDE' else ()))),)

    def gerar(self):
        return criar_geometria(self.polegadas, self.suporte, self.centro)

    def materiais(self):
        if self.ligada:
            tela = criar_arte("Tela ligada", (
                (0.01, 0.02, 0.09, 1), (0.03, 0.1, 0.35, 1), (0.25, 0.08, 0.4, 1),
                (0.75, 0.15, 0.25, 1), (0.95, 0.45, 0.12, 1)), 2.0, 1.6, 1.2)
        else:
            tela = criar_material("Tela", (0.004, 0.004, 0.005, 1.0), rugosidade=0.12)
        return [
            criar_material("Corpo da TV", self.cor, rugosidade=0.35),
            tela,
            criar_material("Suporte", (0.03, 0.03, 0.032, 1.0), metalico=0.6, rugosidade=0.35),
            criar_material("Luz da TV", (0.9, 0.1, 0.05, 1.0), emissao=1.0),
        ]
