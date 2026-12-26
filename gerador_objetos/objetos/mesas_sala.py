# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from .. import livros
from ..base import ObjetoDeMadeira, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..geometria import ligar_aneis
from ..moveis import pe_palito
from ..rotacao import girar
from ..texturas import PEDRAS, prop_textura

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, TAMPO, METAL, LOUCA, LIVROS = range(7)


def placa_redonda(m, meio_x, meio_y, z0, z1, x, y, material):
    """Tampo redondo ou oval."""
    c = min(0.004, (z1 - z0) * 0.3)
    verts, faces = girar([(0.4, z0), (1 - c / meio_x, z0), (1.0, z0 + c), (1.0, z1 - c),
                          (1 - c / meio_x, z1), (0.4, z1)], 48)
    m.partes.append(([(x + a * meio_x, y + b * meio_y, h) for a, b, h in verts], faces, material))


def criar_mesa(m, formato, base, meio_x, meio_y, altura, grosso, prateleira, x=0.0, y=0.0):
    z1 = altura - grosso
    reta = formato == 'RETANGULAR'

    def placa(folga, a, b, material):
        if reta:
            m.caixa((x - meio_x + folga, y - meio_y + folga, a),
                    (x + meio_x - folga, y + meio_y - folga, b), material, 0.004)
        else:
            placa_redonda(m, meio_x - folga, meio_y - folga, a, b, x, y, material)

    placa(0.0, z1, altura, TAMPO)
    menor = min(meio_x, meio_y)
    if base == 'PEDESTAL':
        r = min(0.035, menor * 0.18)
        q = menor * 0.62
        m.disco([(q * 0.4, 0.0), (q * 0.98, 0.0), (q, 0.004), (q * 0.99, 0.012), (q * 0.9, 0.018),
                 (r * 2.0, 0.028), (r * 1.1, 0.05), (r, 0.09), (r, z1 - 0.06),
                 (r * 1.2, z1 - 0.025), (r * 2.6, z1 - 0.004), (r * 2.6, z1 + 0.001),
                 (r, z1 + 0.001)], x, y, 0.0, METAL, lados=32)
        return
    if reta:
        pes = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
        pontos = [(sx * (meio_x - 0.07), sy * (meio_y - 0.06), sx, sy) for sx, sy in pes]
    else:
        n = 4 if meio_x > 0.32 else 3
        fase = pi / 4 if n == 4 else pi / 2
        pontos = [(meio_x * 0.68 * cos(a), meio_y * 0.68 * sin(a), cos(a), sin(a))
                  for a in (fase + 2 * pi * i / n for i in range(n))]
    zp = altura * 0.3
    if base == 'PALITO':
        abre = min(0.05, menor * 0.14)
        for px, py, dx, dy in pontos:
            pe_palito(m, x + px, y + py, 0.0, z1 + 0.001, min(0.021, menor * 0.09), dx * abre,
                      dy * abre)
    elif reta:
        # Dois quadros de metal, um em cada ponta.
        t = 0.02
        for s in (-1, 1):
            xa = x + s * (meio_x - 0.09)
            a, b = y - meio_y + 0.03, y + meio_y - 0.03
            for yp in (a, b - t):
                m.caixa((xa - t / 2, yp, 0.0), (xa + t / 2, yp + t, z1 + 0.001), METAL, 0.003)
            for z in (0.0, z1 - t):
                m.caixa((xa - t / 2 + 0.0008, a + t * 0.5, z + 0.0008),
                        (xa + t / 2 - 0.0008, b - t * 0.5, z + t), METAL, 0.003)
    else:
        # Varetas de metal com um aro embaixo do tampo e outro no chão.
        r = 0.007
        for px, py, _, _ in pontos:
            m.disco([(r * 0.4, 0.0), (r, 0.0), (r, 0.01), (r, z1 - 0.01), (r, z1 + 0.001),
                     (r * 0.4, z1 + 0.001)], x + px, y + py, 0.0, METAL, lados=12)
        for z in (r * 1.2, z1 - r):
            aro_oval(m, x, y, z, meio_x * 0.68, meio_y * 0.68, r)
    if prateleira:
        folga = 0.1 if reta else min(meio_x, meio_y) * 0.3
        placa(folga, zp, zp + 0.016, MADEIRA_X)


def aro_oval(m, x, y, z, raio_x, raio_y, grossura):
    voltas = []
    for k in range(8):
        b = 2 * pi * k / 8
        f, h = grossura * cos(b), grossura * sin(b)
        voltas.append([(x + (raio_x + f) * cos(a), y + (raio_y + f) * sin(a), z + h)
                       for a in (2 * pi * i / 40 for i in range(40))])
    m.partes.append((*ligar_aneis(voltas, True), METAL))


def criar_enfeites(m, x, y, z, espaco):
    """Dois livros empilhados e uma tigela de louça."""
    e = min(1.0, espaco / 0.3)
    alto = 0.0
    for i, (cor, largo, grosso, giro) in enumerate(((1, 0.28, 0.03, 0.2), (4, 0.24, 0.024, -0.05))):
        livros.livro_deitado(m, x - 0.1 * e, y, z + alto, largo * e, 0.2 * e, grosso * e, cor,
                             LIVROS, giro)
        alto += grosso * e
    r = 0.085 * e
    m.disco([(r * 0.2, 0.0), (r * 0.42, 0.0), (r * 0.46, r * 0.06), (r * 0.75, r * 0.3),
             (r * 0.95, r * 0.62), (r, r * 0.86), (r * 0.97, r * 0.89), (r * 0.93, r * 0.86),
             (r * 0.87, r * 0.62), (r * 0.66, r * 0.36), (r * 0.36, r * 0.17),
             (r * 0.15, r * 0.15)], x + 0.17 * e, y - 0.02 * e, z, LOUCA, lados=32)


class MesaDeSala(ObjetoDeMadeira):
    """Base da mesa de centro e da mesa lateral."""
    veios = 'XYZXXX' + 'X' * livros.QUANTOS

    base: EnumProperty(name="Base", items=(
        ('PALITO', "Pés palito", "De madeira"), ('METAL', "Metal", "Estrutura fina"),
        ('PEDESTAL', "Pedestal", "Uma coluna no centro")))
    prateleira: BoolProperty(name="Prateleira embaixo", default=False)
    enfeites: BoolProperty(name="Livros e tigela", default=False)
    tampo: EnumProperty(name="Material do tampo", items=(
        ('MADEIRA', "Madeira", ""), ('VIDRO', "Vidro", ""),
        ('PEDRA', "Pedra", "Com textura ou só cor")))
    pedra: prop_textura("Pedra", PEDRAS, 'COR')
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_pedra: prop_cor((0.74, 0.72, 0.69, 1.0), "Cor da pedra")
    cor_metal: prop_cor((0.03, 0.03, 0.032, 1.0), "Cor do metal")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        pedra = ("pedra", *(("cor_pedra",) if self.pedra == 'COR' else ()))
        return ("tampo", *(pedra if self.tampo == 'PEDRA' else ()), *super().acabamento,
                *(("cor_metal",) if self.base != 'PALITO' else ()))

    def materiais(self):
        madeiras = self.materiais_de_madeira()
        if self.tampo == 'VIDRO':
            tampo = criar_vidro_plano("Tampo de vidro", (0.9, 0.97, 0.95, 1.0))
        elif self.tampo == 'PEDRA':
            tampo = self.texturizar(criar_material("Tampo", self.cor_pedra, rugosidade=0.15),
                                    self.pedra, 0.35, 0.25)
        else:
            tampo = madeiras[MADEIRA_X]
        return [
            *madeiras, tampo,
            criar_material("Metal", self.cor_metal, metalico=0.6, rugosidade=0.35),
            criar_material("Tigela", (0.13, 0.25, 0.26, 1.0), rugosidade=0.15),
            *livros.criar_materiais(),
        ]


class MESH_OT_objetos_mesa_centro(MesaDeSala, bpy.types.Operator):
    """Adiciona uma mesa de centro na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa_centro"
    bl_label = "Mesa de centro"

    icone = 'MESH_CYLINDER'
    formato: EnumProperty(name="Formato", items=(
        ('REDONDA', "Redonda", ""), ('RETANGULAR', "Retangular", ""), ('OVAL', "Oval", "")))
    comprimento: medida("Comprimento", 0.8, 0.4, 1.6)
    largura: medida("Largura", 0.55, 0.35, 1)
    altura: medida("Altura", 0.38, 0.25, 0.6)
    grosso: medida("Espessura do tampo", 0.025, 0.008, 0.06)
    dupla: BoolProperty(name="Mesa menor junto", description="Conjunto de duas mesas",
                        default=False)

    @property
    def grupos(self):
        largura = ("largura",) if self.formato != 'REDONDA' else ()
        return (("Mesa", ("formato", "comprimento", *largura, "altura", "grosso")),
                ("Partes", ("base", "prateleira", "dupla", "enfeites")))

    def gerar(self):
        m = Montagem()
        a = self.comprimento / 2
        b = a if self.formato == 'REDONDA' else self.largura / 2
        criar_mesa(m, self.formato, self.base, a, b, self.altura, self.grosso, self.prateleira)
        if self.dupla:
            # A menor é mais baixa e entra um pouco embaixo da maior.
            k = 0.62
            criar_mesa(m, self.formato, self.base, a * k, b * k, self.altura * 0.78,
                       min(self.grosso, 0.03), False, a * 0.98, -b * 0.85)
        if self.enfeites:
            criar_enfeites(m, 0.0, 0.0, self.altura, min(a, b) * 0.8)
        return m.terminar()


class MESH_OT_objetos_mesa_lateral(MesaDeSala, bpy.types.Operator):
    """Adiciona uma mesa lateral na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa_lateral"
    bl_label = "Mesa lateral"

    icone = 'MESH_CONE'
    formato: EnumProperty(name="Formato", items=(
        ('REDONDA', "Redonda", ""), ('RETANGULAR', "Quadrada", "")))
    largura: medida("Largura", 0.45, 0.3, 0.7)
    altura: medida("Altura", 0.55, 0.35, 0.8)
    grosso: medida("Espessura do tampo", 0.02, 0.008, 0.05)
    grupos = (
        ("Mesa", ("formato", "largura", "altura", "grosso")),
        ("Partes", ("base", "prateleira", "enfeites")),
    )

    def gerar(self):
        m = Montagem()
        a = self.largura / 2
        criar_mesa(m, self.formato, self.base, a, a, self.altura, self.grosso, self.prateleira)
        if self.enfeites:
            criar_enfeites(m, 0.0, 0.0, self.altura, a * 0.8)
        return m.terminar()
