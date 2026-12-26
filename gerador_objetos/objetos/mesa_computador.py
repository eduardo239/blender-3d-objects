# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, FRENTE, METAL = range(5)


def criar_geometria(largura, altura, profundidade, gaveteiro, gavetas, prateleira):
    meio, p = largura / 2, profundidade
    esp = min(0.028, altura * 0.05)
    baixo = altura - esp
    canto = 0.003
    m = Montagem()
    m.caixa((-meio, -p, baixo), (meio, 0.0, altura), MADEIRA_X, canto)

    movel = min(0.38, largura * 0.35)
    lados = {'DIREITA': (1,), 'ESQUERDA': (-1,), 'DOIS': (-1, 1)}.get(gaveteiro, ())
    for s in lados:
        a, b = sorted((s * (meio - 0.015), s * (meio - 0.015 - movel)))
        pe = min(0.05, altura * 0.08)
        y0 = -p + 0.03
        m.caixa((a, y0 + 0.02, pe), (b, -0.015, baixo + 0.001), MADEIRA_Z, canto)
        for x in (a + 0.04, b - 0.04):
            for y in (y0 + 0.06, -0.05):
                m.caixa((x - 0.014, y - 0.014, 0.0), (x + 0.014, y + 0.014, pe + 0.002), METAL,
                        canto)
        alto = (baixo - 0.006 - pe) / gavetas
        for i in range(gavetas):
            z = pe + alto * i
            m.caixa((a + 0.0015, y0, z + 0.0015), (b - 0.0015, y0 + 0.021, z + alto - 0.0015),
                    FRENTE, 0.002)
            m.puxador((a + b) / 2, y0, z + alto * 0.62, movel * 0.4, False, 0.01, 0.022, METAL)

    # Pés de metal em forma de quadro, onde não há gaveteiro.
    t = 0.032
    for s in (-1, 1):
        if s in lados:
            continue
        x = s * (meio - 0.06)
        x0, x1 = x - t / 2, x + t / 2
        for y in (-p + 0.05, -0.05 - t):
            m.caixa((x0, y, 0.0), (x1, y + t, baixo + 0.001), METAL, canto)
        m.caixa((x0 + 0.001, -p + 0.06, 0.004), (x1 - 0.001, -0.06, 0.004 + t * 0.8), METAL, canto)
        m.caixa((x0 + 0.001, -p + 0.06, baixo - t), (x1 - 0.001, -0.06, baixo), METAL, canto)
    # Travessa atrás, para firmar.
    m.caixa((-meio + 0.05, -0.05, baixo - 0.12), (meio - 0.05, -0.034, baixo + 0.001), MADEIRA_X,
            canto)

    # Suporte elevado para o monitor.
    if prateleira:
        w, h = min(0.45, meio * 0.7), 0.11
        m.caixa((-w, -min(0.24, p * 0.42), altura + h - 0.018), (w, -0.01, altura + h), MADEIRA_X,
                canto)
        for s in (-1, 1):
            a, b = sorted((s * (w - 0.02), s * (w - 0.038)))
            m.caixa((a, -min(0.24, p * 0.42) + 0.01, altura - 0.001),
                    (b, -0.015, altura + h - 0.017), MADEIRA_Z, canto)
    return m.terminar()


class MESH_OT_objetos_mesa_computador(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma mesa para computador na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa_computador"
    bl_label = "Mesa para computador"

    icone = 'SNAP_FACE'
    veios = 'XYZXX'

    largura: medida("Largura", 1.4, 0.7, 2.4)
    altura: medida("Altura", 0.75, 0.5, 1.2)
    profundidade: medida("Profundidade", 0.65, 0.4, 1)
    gaveteiro: EnumProperty(name="Gaveteiro", items=(
        ('DIREITA', "À direita", ""), ('ESQUERDA', "À esquerda", ""),
        ('DOIS', "Dos dois lados", ""), ('SEM', "Sem gaveteiro", "")))
    gavetas: IntProperty(name="Gavetas", default=3, min=1, max=6)
    prateleira: BoolProperty(
        name="Suporte do monitor", description="Prateleira baixa em cima do tampo", default=False)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0))
    cor_gavetas: prop_cor((0.74, 0.72, 0.68, 1.0), "Cor das gavetas")
    cor_metal: prop_cor((0.03, 0.03, 0.032, 1.0), "Cor do metal")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        partes = ["gaveteiro"] + (["gavetas"] if self.gaveteiro != 'SEM' else [])
        return (("Mesa", ("largura", "altura", "profundidade")),
                ("Partes", (*partes, "prateleira")))

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_gavetas",) if self.gaveteiro != 'SEM' else ()),
                "cor_metal")

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.gaveteiro,
                               self.gavetas, self.prateleira)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_material("Gavetas", self.cor_gavetas, rugosidade=0.4),
            criar_material("Metal pintado", self.cor_metal, metalico=0.5, rugosidade=0.4),
        ]
