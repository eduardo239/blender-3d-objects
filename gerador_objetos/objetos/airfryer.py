# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty

from ..base import medida, prop_cor
from ..eletro import CORPO, LUZ, METAL, PRETO, VIDRO, Eletrodomestico, Montagem
from ..geometria import anel_retangular, curva, ligar_aneis


def criar_geometria(largura, altura, profundidade, painel):
    menor = min(largura, profundidade, altura)
    meio, raio = largura / 2, min(largura, profundidade) * 0.24
    pe = min(0.012, altura * 0.05)
    alto = altura - pe
    fundo = -0.004  # a grade de trás chega até y = 0
    divisa = pe + alto * 0.56  # onde a gaveta termina e começa o painel

    def tamanho(z):
        """Afina um pouco perto do chão e arredonda no topo."""
        return curva(((0, 0.9), (0.3, 1.0), (0.86, 1.0), (0.95, 0.955), (1, 0.84)),
                     (z - pe) / alto)

    def anel(z, encolher=1.0):
        s = tamanho(z) * encolher
        prof = (profundidade + fundo) * s
        meio_y = (profundidade + fundo) / 2
        return anel_retangular(0.0, fundo - meio_y, meio * s, prof / 2, raio * s, z)

    def frente(z):
        return fundo - (profundidade + fundo) / 2 * (1 + tamanho(z))

    m = Montagem()
    alturas = [pe + alto * t for t in (0.012, 0.1, 0.2, 0.3, 0.45, 0.6, 0.75, 0.86, 0.91, 0.95,
                                       0.98, 1.0)]
    aneis = [anel(pe, 0.6), anel(pe, 0.97), *(anel(z) for z in alturas),
             anel(altura + alto * 0.006, 0.8), anel(altura + alto * 0.008, 0.4)]
    m.partes.append((*ligar_aneis(aneis), CORPO))
    for sx in (-1, 1):
        for y in (-profundidade * 0.25, -profundidade * 0.75):
            r = menor * 0.05
            m.disco([(r * 0.5, 0.0), (r, 0.0), (r, pe * 1.5), (r * 0.5, pe * 1.5)],
                    sx * meio * 0.55, y, 0.0, PRETO, lados=12)

    # Gaveta: acompanha a frente do corpo e fica um pouco saltada.
    salto = menor * 0.03
    fundura = profundidade * 0.3

    def anel_gaveta(z, folga=0.0):
        y = frente(z) - salto + fundura / 2
        meio_x, meio_y = meio * 0.84 * tamanho(z), fundura / 2
        dentro = 1 - folga / min(meio_x, meio_y)
        return anel_retangular(0.0, y, meio_x * dentro, meio_y * dentro,
                               min(raio * 0.8, fundura * 0.45) * dentro, z)

    g0, g1 = pe + alto * 0.05, divisa - alto * 0.015
    canto = menor * 0.012
    zs = [g0 + canto, *(g0 + (g1 - g0) * t for t in (0.15, 0.35, 0.6, 0.85)), g1 - canto]
    m.partes.append((*ligar_aneis([
        anel_gaveta(g0, fundura * 0.2), anel_gaveta(g0, canto), *(anel_gaveta(z) for z in zs),
        anel_gaveta(g1, canto), anel_gaveta(g1, fundura * 0.2)]), CORPO))

    # Friso de metal entre a gaveta e o painel.
    z0, z1 = divisa - alto * 0.004, divisa + alto * 0.012
    m.partes.append((*ligar_aneis([
        anel(z0, 0.8), anel(z0, 1.004), anel(z0 + (z1 - z0) * 0.25, 1.008),
        anel(z0 + (z1 - z0) * 0.75, 1.008), anel(z1, 1.004), anel(z1, 0.8)]), METAL))

    # Alça da gaveta, com uma chapinha de metal em cima.
    z = g0 + (g1 - g0) * 0.66
    y0, sai = frente(z) - salto, min(0.085, profundidade * 0.27)
    w, h = largura * 0.085, alto * 0.055
    aneis = []
    for t, a, b in ((-0.12, 1.5, 1.5), (0.0, 1.5, 1.5), (0.06, 1.3, 1.25), (0.2, 0.95, 0.85),
                    (0.45, 0.95, 0.8), (0.75, 1.1, 0.85), (0.95, 1.1, 0.8), (1.0, 0.95, 0.62)):
        aneis.append([(x, y0 - sai * t, z - h * 0.35 * t * t + dz) for x, dz, _ in
                      anel_retangular(0.0, 0.0, w * a, h * b, h * 0.45, 0.0)])
    m.partes.append((*ligar_aneis(aneis), PRETO))
    topo = z + h * 0.62
    m.caixa((-w * 0.5, y0 - sai * 0.86, topo - h * 0.3),
            (w * 0.5, y0 - sai * 0.42, topo + h * 0.12), METAL, h * 0.08)

    # Painel na parte reta da frente.
    y = frente(divisa)
    p0, p1 = pe + alto * 0.62, pe + alto * 0.85
    if painel == 'DIGITAL':
        meio_p = meio * 0.6
        m.caixa((-meio_p, y - 0.004, p0), (meio_p, y + raio * 0.4, p1), VIDRO, 0.003)
        meio_z = p0 + (p1 - p0) * 0.62
        m.caixa((-meio_p * 0.36, y - 0.005, meio_z - alto * 0.03),
                (meio_p * 0.36, y, meio_z + alto * 0.03), LUZ, 0.0008)
        r = min(meio_p * 0.045, alto * 0.012)
        for i in range(7):
            m.disco([(r * 0.5, -0.001), (r, -0.001), (r, 0.001), (r * 0.5, 0.001)],
                    (i - 3) * meio_p * 0.26, y - 0.004, p0 + (p1 - p0) * 0.2, LUZ, True, 12)
    else:
        r = min(meio * 0.21, (p1 - p0) * 0.38)
        meio_z = (p0 + p1) / 2
        for s in (-1, 1):
            x = s * meio * 0.32
            m.disco([(r * 0.6, -0.002), (r * 1.25, -0.002), (r * 1.25, 0.002), (r * 0.6, 0.002)],
                    x, y, meio_z, PRETO, True, 32)
            m.botao(x, y - 0.002, meio_z, r, menor * 0.07)
            m.caixa((x - r * 0.06, y - 0.004 - menor * 0.07, meio_z + r * 0.35),
                    (x + r * 0.06, y - menor * 0.06, meio_z + r * 0.8), PRETO, 0.0005)

    # Saída de ar atrás.
    for i in range(6):
        z = pe + alto * (0.5 + 0.05 * i)
        m.caixa((-meio * 0.45, fundo - 0.004, z), (meio * 0.45, 0.0, z + alto * 0.022),
                PRETO, 0.001)
    return m.terminar()


class MESH_OT_objetos_airfryer(Eletrodomestico, bpy.types.Operator):
    """Adiciona uma airfryer na posição do cursor 3D"""
    bl_idname = "mesh.objetos_airfryer"
    bl_label = "Airfryer"

    icone = 'MOD_FLUID'
    grupos = (
        ("Airfryer", ("painel", "largura", "altura", "profundidade", "inox")),
    )

    painel: EnumProperty(
        name="Painel", items=(('DIGITAL', "Digital", "Painel de vidro com visor"),
                              ('BOTOES', "Botões", "Dois botões giratórios")))
    largura: medida("Largura", 0.28, 0.15, 0.5)
    altura: medida("Altura", 0.33, 0.18, 0.5)
    profundidade: medida("Profundidade", 0.32, 0.18, 0.5, "Sem contar a alça")
    inox: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=False)
    cor: prop_cor((0.025, 0.027, 0.03, 1.0))

    def gerar(self):
        return criar_geometria(self.largura, self.altura, self.profundidade, self.painel)
