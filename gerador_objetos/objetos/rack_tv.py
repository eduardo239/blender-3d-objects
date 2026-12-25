# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, FRENTE, METAL = range(5)


def criar_geometria(comprimento, altura, profundidade, painel, painel_alt):
    meio, p = comprimento / 2, profundidade
    esp = min(0.022, altura * 0.08, comprimento * 0.03)
    pe = min(0.14, altura * 0.3)
    z0, z1 = pe, altura
    canto = 0.002
    m = Montagem()
    # Caixa: tampo, fundo, laterais e divisórias.
    m.caixa((-meio, -p, z1 - esp), (meio, 0.0, z1), MADEIRA_X, canto)
    m.caixa((-meio, -p, z0), (meio, 0.0, z0 + esp), MADEIRA_X, canto)
    for s in (-1, 1):
        for x in (meio - esp / 2, meio * 0.36):
            m.caixa((s * x - esp / 2, -p, z0 + esp - 0.001),
                    (s * x + esp / 2, 0.0, z1 - esp + 0.001), MADEIRA_Z, canto)
    m.caixa((-meio + esp * 0.5, -0.012, z0 + esp * 0.5), (meio - esp * 0.5, -0.004, z1 - esp * 0.5),
            MADEIRA_X, 0.001)
    # Prateleira no nicho do meio.
    zm = (z0 + z1) / 2
    m.caixa((-meio * 0.36, -p * 0.92, zm - esp * 0.4), (meio * 0.36, -0.005, zm + esp * 0.4),
            MADEIRA_X, canto)

    # Portas dos lados, com puxador de metal.
    folga = 0.003
    for s in (-1, 1):
        a, b = sorted((s * (meio * 0.36 + esp / 2 + folga), s * (meio - esp - folga)))
        m.caixa((a, -p + 0.001, z0 + esp + folga), (b, -p + 0.019, z1 - esp - folga), FRENTE, canto)
        x = a + (b - a) * (0.08 if s > 0 else 0.92)
        h = (z1 - z0) * 0.22
        m.caixa((x - 0.005, -p - 0.018, zm - h), (x + 0.005, -p - 0.008, zm + h), METAL, 0.002)
        for z in (zm - h * 0.7, zm + h * 0.7):
            m.caixa((x - 0.004, -p - 0.01, z - 0.004), (x + 0.004, -p + 0.003, z + 0.004), METAL,
                    0.001)

    # Pés torneados.
    r = min(0.02, p * 0.08)
    for s in (-1, 1):
        for y in (-p * 0.16, -p * 0.84):
            m.disco([(r * 0.3, 0.0), (r * 0.6, 0.0), (r * 0.65, 0.004), (r, pe * 0.95),
                     (r, pe + 0.004), (r * 0.4, pe + 0.004)], s * meio * 0.86, y, 0.0, MADEIRA_Z,
                    lados=16)

    # Painel ripado atrás da TV.
    if painel:
        topo = max(painel_alt, altura + 0.2)
        m.caixa((-meio, -0.012, altura - 0.01), (meio, 0.0, topo), FRENTE, canto)
        n = max(6, min(90, round(comprimento / 0.045)))
        passo = comprimento / n
        for i in range(n):
            x = -meio + passo * (i + 0.5)
            m.caixa((x - passo * 0.32, -0.034, altura + 0.004), (x + passo * 0.32, -0.01, topo),
                    MADEIRA_Z, canto)
    return m.terminar()


class MESH_OT_objetos_rack_tv(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um rack de TV na posição do cursor 3D"""
    bl_idname = "mesh.objetos_rack_tv"
    bl_label = "Rack de TV"

    icone = 'SNAP_FACE'
    veios = 'XYZXX'

    comprimento: medida("Comprimento", 1.8, 0.8, 3)
    altura: medida("Altura", 0.5, 0.3, 0.9)
    profundidade: medida("Profundidade", 0.4, 0.25, 0.6)
    painel: BoolProperty(name="Painel ripado", description="Painel atrás da TV", default=False)
    painel_alt: medida("Altura do painel ao chão", 2.0, 0.6, 3)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0))
    cor_portas: prop_cor((0.75, 0.73, 0.69, 1.0), "Cor das portas")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        return (
            ("Rack", ("comprimento", "altura", "profundidade")),
            ("Painel", ("painel", *(("painel_alt",) if self.painel else ()))),
        )

    @property
    def acabamento(self):
        return (*super().acabamento, "cor_portas")

    def gerar(self):
        return criar_geometria(self.comprimento, self.altura, self.profundidade, self.painel,
                               self.painel_alt)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_material("Portas do rack", self.cor_portas, rugosidade=0.4),
            criar_material("Puxador", (0.03, 0.03, 0.03, 1.0), metalico=0.8, rugosidade=0.35),
        ]
