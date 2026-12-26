# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, prop_cor
from ..eletro import Montagem
from ..geometria import inclinar
from ..pecas import chapa_em_pe, moldura, quinas

PLACA, MODULO, FURO, METAL = range(4)
ALTURAS = {'BAIXA': 0.3, 'MEDIA': 1.1, 'ALTA': 2.1}


def criar_tomada(m, z):
    """Tomada de três pinos do padrão brasileiro, com o rebaixo de seis lados."""
    y = -0.0075
    w, h, bico = 0.0145, 0.0095, 0.0215
    hexagono = quinas([(-w, z - h), (w, z - h), (bico, z), (w, z + h), (-w, z + h), (-bico, z)],
                      0.0015)
    fora = quinas([(-w * 1.09, z - h - 0.002), (w * 1.09, z - h - 0.002), (bico + 0.0025, z),
                   (w * 1.09, z + h + 0.002), (-w * 1.09, z + h + 0.002), (-bico - 0.0025, z)],
                   0.0015)
    chapa_em_pe(m, hexagono, y - 0.0005, y + 0.002, MODULO)
    moldura(m, fora, hexagono, y - 0.0035, y + 0.001, MODULO)
    for x, dz in ((-0.0095, 0.0), (0.0, -0.003), (0.0095, 0.0)):
        m.disco([(0.0009, -0.001), (0.0024, -0.001), (0.0024, 0.0004), (0.0009, 0.0005)], x,
                y - 0.0005, z + dz, FURO, True, 16)


def criar_tecla(m, z, altura, ligada):
    """Tecla de interruptor, inclinada para um dos lados."""
    y = -0.0075
    t = Montagem()
    t.caixa((-0.0225, y - 0.0045, z - altura / 2), (0.0225, y + 0.0035, z + altura / 2), MODULO,
            0.0012)
    m.partes += [(inclinar(v, 0.09 if ligada else -0.09, y + 0.001, z), f, mat)
                 for v, f, mat in t.partes]


def criar_geometria(tipo, quantidade, z):
    m = Montagem()
    m.caixa((-0.0375, -0.0055, z - 0.0585), (0.0375, 0.0, z + 0.0585), PLACA, 0.003)
    m.caixa((-0.0265, -0.0078, z - 0.0455), (0.0265, -0.004, z + 0.0455), MODULO, 0.0012)
    for s in (-1, 1):
        m.disco([(0.001, -0.001), (0.003, -0.001), (0.003, 0.0006), (0.001, 0.001)], 0.0, -0.0055,
                z + s * 0.052, METAL, True, 14)
    teclas = {'TOMADA': 0, 'INTERRUPTOR': quantidade, 'MISTO': 1}[tipo]
    if tipo == 'MISTO':
        quantidade = 2
    passo = 0.0295
    for i in range(quantidade):
        zc = z + passo * ((quantidade - 1) / 2 - i)
        if i < teclas:
            criar_tecla(m, zc, 0.0265, i % 2 == 0)
        else:
            criar_tomada(m, zc)
    return m.terminar()


class MESH_OT_objetos_tomada(ObjetoBase, bpy.types.Operator):
    """Adiciona uma tomada ou interruptor, com o cursor 3D marcando o chão junto à parede"""
    bl_idname = "mesh.objetos_tomada"
    bl_label = "Tomada e interruptor"

    icone = 'PLUGIN'
    acabamento = ("cor", "cor_modulo", "suavizacao")

    tipo: EnumProperty(name="Tipo", items=(
        ('TOMADA', "Tomada", "Padrão brasileiro, de três pinos"),
        ('INTERRUPTOR', "Interruptor", ""), ('MISTO', "Interruptor e tomada", "")))
    quantidade: IntProperty(name="Quantidade", description="Tomadas ou teclas na mesma placa",
                            default=2, min=1, max=3)
    posicao: EnumProperty(name="Altura", default='BAIXA', items=(
        ('BAIXA', "Baixa (0,30 m)", ""), ('MEDIA', "Média (1,10 m)", "Interruptores e bancadas"),
        ('ALTA', "Alta (2,10 m)", "Ar-condicionado e chuveiro")))
    cor: prop_cor((0.82, 0.82, 0.8, 1.0), "Cor da placa")
    cor_modulo: prop_cor((0.75, 0.75, 0.73, 1.0), "Cor das peças")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        quantas = ("quantidade",) if self.tipo != 'MISTO' else ()
        return (("Tomada", ("tipo", *quantas, "posicao")),)

    def gerar(self):
        return criar_geometria(self.tipo, self.quantidade, ALTURAS[self.posicao])

    def materiais(self):
        return [criar_material("Placa", self.cor, rugosidade=0.3),
                criar_material("Peças", self.cor_modulo, rugosidade=0.35),
                criar_material("Furos", (0.01, 0.01, 0.01, 1.0), rugosidade=0.8),
                criar_material("Metal", (0.6, 0.6, 0.6, 1.0), metalico=1.0, rugosidade=0.3)]
