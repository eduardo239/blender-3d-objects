# SPDX-License-Identifier: GPL-3.0-or-later
from math import radians

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..geometria import inclinar

CORPO, PRETO, PAPEL, VIDRO, TELA, LUZ = range(6)


def criar_geometria(tipo, largura, altura, profundidade, papel, tampa):
    meio, p, h = largura / 2, profundidade, altura
    laser = tipo == 'LASER'
    m = Montagem()
    pe = 0.008
    for x in (-meio + 0.05, meio - 0.05):
        for y in (-p + 0.05, -0.05):
            m.disco([(0.004, 0.0), (0.012, 0.0), (0.013, 0.002), (0.013, pe + 0.002),
                     (0.004, pe + 0.002)], x, y, 0.0, PRETO, lados=16)

    # Corpo com o vão de saída do papel na frente. O perfil é visto de lado (y, z).
    escaner = 0.045 if laser else 0.05  # altura da parte de cima
    z1 = h - escaner
    boca0 = pe + (z1 - pe) * (0.6 if laser else 0.3)
    boca1 = pe + (z1 - pe) * (0.86 if laser else 0.72)
    fundo = -p * 0.42
    m.perfil_lateral([(-p, pe, 0.0, boca0), (fundo, boca0 - 0.01, 0.0, z1), (-p, boca1, 0.0, z1)],
                     meio - 0.012, CORPO, 0.005)
    parede = meio - 0.055
    for s in (-1, 1):
        a, b = sorted((s * parede, s * meio))
        m.caixa((a, -p - 0.0015, pe - 0.001), (b, 0.0015, z1 + 0.001), CORPO, 0.007)
    # Interior escuro da boca.
    m.caixa((-parede - 0.002, fundo - 0.004, boca0 - 0.004), (parede + 0.002, fundo + 0.002,
                                                            boca1 + 0.004), PRETO, 0.001)
    m.caixa((-parede - 0.001, -p + 0.004, boca0 - 0.003), (parede + 0.001, fundo, boca0 + 0.003),
            PRETO, 0.001)

    # Papel A4 em retrato, com 21 cm de largura.
    folha = min(0.105, parede - 0.01)
    # Bandeja de saída.
    sai = 0.1 if laser else 0.15
    m.caixa((-folha * 0.75, -p - sai, boca0 + 0.002), (folha * 0.75, fundo + 0.02, boca0 + 0.007),
            PRETO, 0.002)
    m.caixa((-folha * 0.4, -p - sai - 0.004, boca0 + 0.002), (folha * 0.4, -p - sai + 0.004,
                                                           boca0 + 0.022), PRETO, 0.003)
    if papel:
        m.caixa((-folha, -p - sai * 0.72, boca0 + 0.0068), (folha, fundo + 0.01, boca0 + 0.0135),
                PAPEL, 0.0006)

    if laser:
        # Gaveta de papel embaixo.
        z = pe + (boca0 - pe) * 0.62
        m.caixa((-meio + 0.004, -p - 0.008, pe + 0.004), (meio - 0.004, -p + 0.01, z), CORPO, 0.004)
        m.caixa((-0.06, -p - 0.0095, z - 0.026), (0.06, -p - 0.006, z - 0.01), PRETO, 0.0015)
        m.caixa((-meio + 0.006, -p - 0.0005, z), (meio - 0.006, -p + 0.006, z + 0.003), PRETO,
                0.0008)
    else:
        # Alimentador atrás, com o apoio e as folhas inclinados.
        apoio = Montagem()
        y, z = -0.012, h - 0.03
        apoio.caixa((-folha - 0.012, y - 0.004, z), (folha + 0.012, y + 0.002, z + 0.17), CORPO,
                    0.002)
        if papel:
            apoio.caixa((-folha, y - 0.013, z + 0.004), (folha, y - 0.003, z + 0.25), PAPEL, 0.0006)
        for s in (-1, 1):
            a, b = sorted((s * (folha + 0.001), s * (folha + 0.009)))
            apoio.caixa((a, y - 0.02, z), (b, y - 0.002, z + 0.05), PRETO, 0.002)
        m.partes += [(inclinar(v, radians(16), y, z), f, mat) for v, f, mat in apoio.partes]

    # Mesa do escâner, com o vidro, e a tampa.
    atras = 0.0 if laser else -0.045
    m.caixa((-meio, -p, z1 + 0.0015), (meio, atras, z1 + 0.022), CORPO, 0.005)
    if not laser:
        m.caixa((-meio + 0.004, atras - 0.004, z1 - 0.002), (meio - 0.004, 0.0, z1 + 0.014), CORPO,
                0.004)
    m.caixa((-meio + 0.03, -p + 0.065, z1 + 0.02), (meio - 0.03, atras - 0.03, z1 + 0.0232), PRETO,
            0.0008)
    m.caixa((-meio + 0.045, -p + 0.078, z1 + 0.0225), (meio - 0.045, atras - 0.043, z1 + 0.0238),
            VIDRO, 0.0004)
    capa = Montagem()
    y0, za = -p + 0.05, z1 + 0.0245
    capa.caixa((-meio + 0.002, y0, za), (meio - 0.002, atras - 0.004, h), CORPO, 0.006)
    capa.caixa((-meio + 0.035, y0 + 0.02, za - 0.0004), (meio - 0.035, atras - 0.035, za + 0.002),
               PAPEL, 0.0004)
    m.partes += [(inclinar(v, tampa, atras - 0.006, za), f, mat) for v, f, mat in capa.partes]

    # Painel com tela e botões, na borda da frente.
    zp = z1 + 0.022
    painel = Montagem()
    y = -p + 0.004
    painel.caixa((-meio * 0.62, y, zp - 0.006), (meio * 0.62, y + 0.04, zp + 0.004), PRETO, 0.002)
    painel.caixa((-0.032, y + 0.006, zp + 0.003), (0.032, y + 0.034, zp + 0.0046), TELA, 0.0004)
    for i in range(3):
        for s in (-1, 1):
            x = s * (0.05 + 0.021 * i)
            if abs(x) + 0.008 > meio * 0.62:
                continue
            painel.disco([(0.002, 0.003), (0.0062, 0.003), (0.0062, 0.0052), (0.0055, 0.006),
                          (0.002, 0.006)], x, y + 0.02, zp, LUZ if (i, s) == (0, 1) else CORPO,
                         lados=16)
    m.partes += [(inclinar(v, radians(-7), y + 0.04, zp - 0.006), f, mat)
                 for v, f, mat in painel.partes]
    if not laser:
        # O alimentador inclinado passa do fundo; o recuo o mantém antes da parede.
        m.partes = [([(x, y - 0.055, z) for x, y, z in v], f, mat) for v, f, mat in m.partes]
    return m.terminar()


class MESH_OT_objetos_impressora(ObjetoBase, bpy.types.Operator):
    """Adiciona uma impressora multifuncional na posição do cursor 3D"""
    bl_idname = "mesh.objetos_impressora"
    bl_label = "Impressora"

    icone = 'FILE'
    acabamento = ("cor", "suavizacao")
    grupos = (
        ("Impressora", ("tipo", "largura", "altura", "profundidade")),
        ("Partes", ("papel", "tampa", "ligada")),
    )

    tipo: EnumProperty(name="Tipo", items=(
        ('TINTA', "Jato de tinta", "Papel entra por trás"),
        ('LASER', "Laser", "Mais alta, com gaveta de papel")))
    largura: medida("Largura", 0.42, 0.34, 0.55)
    altura: medida("Altura", 0.19, 0.15, 0.45)
    profundidade: medida("Profundidade", 0.34, 0.28, 0.5)
    papel: BoolProperty(name="Papel", default=True)
    tampa: FloatProperty(name="Abertura da tampa", description="Tampa do escâner", default=0.0,
                         min=0.0, max=radians(75), subtype='ANGLE')
    ligada: BoolProperty(name="Ligada", description="Acende a tela", default=True)
    cor: prop_cor((0.72, 0.72, 0.71, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        altura = self.altura * (1.6 if self.tipo == 'LASER' else 1.0)
        return criar_geometria(self.tipo, self.largura, altura, self.profundidade, self.papel,
                               self.tampa)

    def materiais(self):
        aceso = 1.0 if self.ligada else 0.0
        tela = (0.08, 0.3, 0.55, 1.0) if self.ligada else (0.01, 0.01, 0.012, 1.0)
        return [
            criar_material("Plástico", self.cor, rugosidade=0.4),
            criar_material("Plástico escuro", (0.025, 0.025, 0.028, 1.0), rugosidade=0.4),
            criar_material("Papel", (0.82, 0.82, 0.8, 1.0), rugosidade=0.8),
            criar_vidro_plano("Vidro do escâner"),
            criar_material("Tela", tela, rugosidade=0.1, emissao=1.2 * aceso),
            criar_material("Botão aceso", (0.3, 0.9, 0.45, 1.0), rugosidade=0.3,
                           emissao=2.0 * aceso),
        ]
