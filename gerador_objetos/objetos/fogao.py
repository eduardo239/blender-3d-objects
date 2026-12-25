# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty

from ..base import medida
from ..eletro import CORPO, LUZ, METAL, PRETO, VIDRO, Eletrodomestico, Montagem


def criar_boca(m, x, y, z, raio):
    """Queimador: base de metal e tampa preta."""
    m.disco([(raio * 0.4, -0.002), (raio * 1.1, -0.002), (raio * 1.1, 0.003), (raio * 0.8, 0.006),
             (raio * 0.78, 0.014), (raio * 0.4, 0.014)], x, y, z, METAL)
    m.disco([(raio * 0.4, 0.013), (raio * 0.86, 0.013), (raio * 0.88, 0.017),
             (raio * 0.8, 0.021), (raio * 0.4, 0.021)], x, y, z, PRETO)


def criar_trempe(m, x0, y0, x1, y1, z, centros):
    """Grade de ferro sobre os queimadores."""
    g = 0.005
    topo, baixo = z + 0.036, z + 0.024
    for y in (y0, y1):
        m.caixa((x0 - g, y - g, baixo), (x1 + g, y + g, topo), PRETO)
    for x in (x0, x1):
        m.caixa((x - g, y0, baixo), (x + g, y1, topo), PRETO)
        for y in (y0, y1):
            m.caixa((x - g, y - g, z - 0.002), (x + g, y + g, baixo + 0.002), PRETO)
    # Braços que apontam para cada boca, sem chegar ao meio.
    for x, y, raio in centros:
        livre = raio * 0.45
        for a, b in ((x0, x - livre), (x + livre, x1)):
            m.caixa((a, y - g * 0.8, baixo + 0.001), (b, y + g * 0.8, topo), PRETO)
        perto = [c for c in centros if c[1] != y]
        fim0 = (y + perto[0][1]) / 2 if perto and perto[0][1] < y else y0
        fim1 = (y + perto[0][1]) / 2 if perto and perto[0][1] > y else y1
        for a, b in ((fim0, y - livre), (y + livre, fim1)):
            m.caixa((x - g * 0.8, a, baixo + 0.001), (x + g * 0.8, b, topo), PRETO)


def criar_geometria(bocas, largura, altura, profundidade):
    meio = largura / 2
    porta = 0.035
    frente = -profundidade
    corpo = frente + porta + 0.003
    pe = min(0.08, altura * 0.1)
    painel = min(0.1, altura * 0.13)
    mesa = altura - 0.012  # onde começa a mesa de vidro
    gaveta = pe + (altura - pe) * 0.17
    forno1 = mesa - painel - 0.008

    m = Montagem()
    m.caixa((-meio, corpo, pe), (meio, 0.0, mesa), CORPO)
    m.caixa((-meio + 0.02, corpo + 0.04, 0.0), (meio - 0.02, -0.02, pe + 0.002), PRETO)
    m.caixa((-meio, frente - 0.005, mesa), (meio, 0.0, altura), VIDRO, 0.004)

    # Gaveta e porta do forno, com janela de vidro.
    m.caixa((-meio, frente, pe), (meio, corpo + 0.002, gaveta - 0.006), CORPO, 0.004)
    m.caixa((-meio, frente, gaveta), (meio, corpo + 0.002, forno1), CORPO, 0.004)
    alto = forno1 - gaveta
    m.caixa((-meio + largura * 0.09, frente - 0.003, gaveta + alto * 0.14),
            (meio - largura * 0.09, frente + 0.01, gaveta + alto * 0.76), VIDRO)
    m.puxador(0.0, frente, gaveta + alto * 0.89, largura * 0.8, False, 0.018, 0.045)

    # Painel com um botão por boca, um para o forno e o relógio no meio.
    m.caixa((-meio, frente, forno1 + 0.006), (meio, corpo + 0.002, mesa), CORPO, 0.004)
    z = (forno1 + 0.006 + mesa) / 2
    visor = largura * 0.09
    m.caixa((-visor, frente - 0.002, z - painel * 0.22), (visor, frente + 0.01, z + painel * 0.22),
            VIDRO)
    m.caixa((-visor * 0.45, frente - 0.003, z - painel * 0.07),
            (visor * 0.45, frente, z + painel * 0.07), LUZ, 0.0008)
    n = bocas + 1
    esquerda = (n + 1) // 2
    raio = min(0.019, painel * 0.24, largura * 0.028)
    for lado, quantos in ((-1, esquerda), (1, n - esquerda)):
        for i in range(quantos):
            x = visor + (meio - visor) * (i + 0.6) / (quantos + 0.2)
            m.botao(lado * x, frente, z, raio, 0.026)

    # Bocas em colunas de duas; com cinco, a do meio é maior e fica sozinha.
    topo = altura
    y0, y1 = frente + 0.05, -0.05
    fundo, perto = y1 - (y1 - y0) * 0.24, y0 + (y1 - y0) * 0.24
    colunas = 3 if bocas == 5 else bocas // 2
    margem = 0.025
    passo = (largura - 2 * margem) / colunas
    menor = min(passo, (y1 - y0) / 2)
    for i in range(colunas):
        x0 = -meio + margem + passo * i
        x = x0 + passo / 2
        if bocas == 5 and i == 1:
            centros = [(x, (y0 + y1) / 2, menor * 0.27)]
        else:
            r = menor * (0.17 if i % 2 else 0.21)
            centros = [(x, fundo, r), (x, perto, menor * 0.38 - r)]
        for cx, cy, r in centros:
            criar_boca(m, cx, cy, topo, r)
        criar_trempe(m, x0 + 0.01, y0, x0 + passo - 0.01, y1, topo, centros)
    return m.terminar()


class MESH_OT_objetos_fogao(Eletrodomestico, bpy.types.Operator):
    """Adiciona um fogão com forno na posição do cursor 3D"""
    bl_idname = "mesh.objetos_fogao"
    bl_label = "Fogão com forno"

    icone = 'OUTLINER_OB_FORCE_FIELD'
    grupos = (
        ("Fogão", ("bocas", "largura", "altura", "profundidade", "inox")),
    )

    bocas: EnumProperty(name="Bocas", items=(
        ('4', "4 bocas", ""), ('5', "5 bocas", "Com uma boca maior no meio"),
        ('6', "6 bocas", "")), default='4')
    largura: medida("Largura", 0.6, 0.45, 1.2)
    altura: medida("Altura", 0.9, 0.5, 1.1)
    profundidade: medida("Profundidade", 0.6, 0.4, 0.8)

    def gerar(self):
        return criar_geometria(int(self.bocas), self.largura, self.altura, self.profundidade)
