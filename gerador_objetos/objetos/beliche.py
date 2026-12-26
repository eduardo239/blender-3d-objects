# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_tecido, medida, prop_cor
from ..eletro import Montagem

(MADEIRA_X, MADEIRA_Y, MADEIRA_Z, COLCHAO, LENCOL, COLCHA_BAIXO, COLCHA_CIMA) = range(7)


def criar_cama(m, meio, y0, y1, base, colchao, colcha, roupa):
    """Colchão com travesseiro e edredom, que cabem dentro das laterais."""
    topo = base + colchao
    m.almofada((-meio, y0, base), (meio, y1, topo), 0.04, COLCHAO)
    if roupa:
        w = min(0.32, meio * 0.78)
        m.almofada((-w, y1 - 0.44, topo - 0.012), (w, y1 - 0.05, topo + 0.09), 0.045, LENCOL, 0.02)
        dobra = y1 - 0.5
        m.almofada((-meio - 0.012, y0 - 0.008, topo - 0.05), (meio + 0.012, dobra, topo + 0.035),
                   0.035, colcha, 0.012)
        m.almofada((-meio - 0.014, dobra - 0.2, topo - 0.03),
                   (meio + 0.014, dobra + 0.02, topo + 0.048), 0.03, LENCOL, 0.008)


def criar_geometria(largura, comprimento, altura, baixo, escada, grade, roupa):
    meio = largura / 2 + 0.02
    colchao = 0.14
    t = 0.06  # lado das colunas
    y0, y1 = -t - comprimento - 0.02, -t  # do pé à cabeceira
    fora = meio + 0.028
    grade = min(grade, altura * 0.25)
    # O estrado de cima deixa espaço para sentar na cama de baixo.
    cama1 = min(baixo, altura * 0.35) - colchao
    cama2 = altura - grade - colchao
    m = Montagem()

    def trava(x0, x1, y, z, h, material=MADEIRA_X):
        m.caixa((x0, y - 0.011, z), (x1, y + 0.011, z + h), material, 0.003)

    for sx in (-1, 1):
        a, b = sorted((sx * (fora + 0.004), sx * (fora + 0.004 - t)))
        for y in (y0 - t, y1):
            m.caixa((a, y, 0.0), (b, y + t, altura), MADEIRA_Z, 0.006)
    # Cabeceira e peseira: travessas entre as colunas.
    dentro = fora - t + 0.01
    for y in (y0 - t / 2, y1 + t / 2):
        for z, h in ((cama1 - 0.05, 0.11), (cama1 + 0.2, 0.08), (cama1 + 0.33, 0.08),
                     (cama2 - 0.05, 0.11), (altura - 0.1, 0.08)):
            trava(-dentro, dentro, y, z, h)
        folga = altura - 0.1 - (cama2 + 0.06)
        if folga > 0.14:
            trava(-dentro, dentro, y, cama2 + 0.06 + folga / 2 - 0.035, 0.07)

    lado = 1 if escada == 'DIREITA' else -1
    vao = 0.42  # abertura da escada, junto ao pé da cama
    for sx in (-1, 1):
        a, b = sorted((sx * fora, sx * (fora - 0.024)))
        for z in (cama1, cama2):
            m.caixa((a, y0 - 0.01, z - 0.05), (b, y1 + 0.01, z + 0.06), MADEIRA_Y, 0.004)
        # Grade de proteção da cama de cima.
        comeca = y0 + vao if sx == lado and escada != 'SEM' else y0 - 0.01
        n = 2 if grade > 0.2 else 1
        for i in range(n):
            z = altura - 0.095 - i * (grade + colchao - 0.16) / 2
            if z > cama2 + 0.07:
                m.caixa((a, comeca, z), (b, y1 + 0.01, z + 0.07), MADEIRA_Y, 0.004)
        if sx == lado and escada != 'SEM':
            ap = comeca + 0.02
            m.caixa((min(a, b) + 0.002, ap - 0.022, cama2),
                    (max(a, b) - 0.002, ap + 0.022, altura - 0.024), MADEIRA_Z, 0.003)
    for z in (cama1, cama2):
        m.caixa((-fora + 0.02, y0, z - 0.018), (fora - 0.02, y1, z), MADEIRA_X, 0.003)

    if escada != 'SEM':
        # Escada por fora da lateral, com degraus entre dois montantes.
        x0, x1 = fora - 0.002, fora + 0.028
        ya, yb = y0 + 0.02, y0 + vao - 0.03
        a, b = sorted((lado * x0, lado * x1))
        for y in (ya, yb - 0.04):
            m.caixa((a, y, 0.0), (b, y + 0.04, altura - 0.02), MADEIRA_Z, 0.005)
        n = max(3, round((cama2 - 0.05) / 0.27))
        for i in range(1, n + 1):
            z = (cama2 + 0.02) * i / (n + 0.4)
            m.caixa((a + 0.003, ya + 0.038, z - 0.018), (b - 0.003, yb - 0.038, z + 0.018),
                    MADEIRA_Y, 0.005)

    meio_colchao = largura / 2
    criar_cama(m, meio_colchao, y0 + 0.012, y1 - 0.006, cama1 - 0.002, colchao, COLCHA_BAIXO, roupa)
    criar_cama(m, meio_colchao, y0 + 0.012, y1 - 0.006, cama2 - 0.002, colchao, COLCHA_CIMA, roupa)
    return m.terminar()


class MESH_OT_objetos_beliche(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um beliche, com a cabeceira no cursor 3D"""
    bl_idname = "mesh.objetos_beliche"
    bl_label = "Beliche"

    icone = 'ALIGN_JUSTIFY'
    veios = 'XYZXXXX'

    largura: medida("Largura do colchão", 0.88, 0.7, 1.4)
    comprimento: medida("Comprimento do colchão", 1.88, 1.4, 2.1)
    altura: medida("Altura", 1.7, 1.4, 2.1)
    baixo: medida("Altura da cama de baixo", 0.44, 0.3, 0.6, "Do chão até em cima do colchão")
    grade: medida("Grade de proteção", 0.3, 0.12, 0.4,
                  "Quanto a grade passa do colchão de cima")
    escada: EnumProperty(name="Escada", items=(
        ('DIREITA', "À direita", ""), ('ESQUERDA', "À esquerda", ""), ('SEM', "Sem escada", "")))
    roupa: BoolProperty(name="Roupa de cama", default=True)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_baixo: prop_cor((0.1, 0.2, 0.3, 1.0), "Edredom de baixo")
    cor_cima: prop_cor((0.55, 0.3, 0.12, 1.0), "Edredom de cima")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)
    grupos = (
        ("Medidas", ("largura", "comprimento", "altura", "baixo")),
        ("Partes", ("escada", "grade", "roupa")),
    )

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_baixo", "cor_cima") if self.roupa else ()))

    def gerar(self):
        return criar_geometria(self.largura, self.comprimento, self.altura, self.baixo,
                               self.escada, self.grade, self.roupa)

    def materiais(self):
        return [
            *self.materiais_de_madeira(),
            criar_tecido("Colchão", (0.75, 0.74, 0.72, 1.0)),
            criar_tecido("Lençol", (0.8, 0.79, 0.77, 1.0), 1500.0),
            criar_tecido("Edredom de baixo", self.cor_baixo),
            criar_tecido("Edredom de cima", self.cor_cima),
        ]
