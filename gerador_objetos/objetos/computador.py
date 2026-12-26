# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_arte, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..geometria import virar
from ..rotacao import girar_anel

CORPO, TELA, METAL, VIDRO, LUZ, DENTRO = range(6)

IMAGEM = ((0.01, 0.03, 0.07, 1), (0.02, 0.12, 0.22, 1), (0.05, 0.35, 0.42, 1),
          (0.6, 0.5, 0.3, 1), (0.85, 0.35, 0.12, 1))


def criar_tela(ligada):
    if ligada:
        return criar_arte("Tela ligada", IMAGEM, 4.0, 2.6, 1.0)
    return criar_material("Tela", (0.004, 0.004, 0.005, 1.0), rugosidade=0.15)


def criar_monitor(m, polegadas):
    """Monitor de frente para -Y, com o pé centrado em y = 0. Devolve a largura."""
    diagonal = polegadas * 0.0254
    larg, alto = diagonal * 0.8716, diagonal * 0.4903
    b = 0.007
    meio = larg / 2 + b
    z0 = 0.09 + diagonal * 0.05
    z1 = z0 + alto + 3 * b
    y = -0.045
    m.caixa((-meio, y - 0.012, z0), (meio, y + 0.004, z1), CORPO, 0.003)
    m.caixa((-larg / 2, y - 0.0128, z0 + 2 * b), (larg / 2, y - 0.01, z1 - b), TELA, 0.0004)
    m.almofada((-meio * 0.6, y - 0.002, z0 + alto * 0.12), (meio * 0.6, y + 0.03, z0 + alto * 0.85),
               0.02, CORPO)
    m.caixa((meio - 0.03, y - 0.0126, z0 + b * 0.7), (meio - 0.022, y - 0.011, z0 + b * 1.1), LUZ,
            0.0002)
    # Pé: coluna e base.
    w = 0.03 + diagonal * 0.02
    m.caixa((-w, y + 0.024, 0.006), (w, y + 0.044, z0 + alto * 0.55), METAL, 0.004)
    m.caixa((-w * 0.8, y + 0.015, z0 + alto * 0.35), (w * 0.8, y + 0.035, z0 + alto * 0.6), METAL,
            0.004)
    base = 0.1 + diagonal * 0.05
    m.caixa((-base, -0.12, 0.0), (base, 0.08, 0.009), METAL, 0.003)
    return 2 * meio


def criar_torre(m, x, y1, z):
    """Gabinete com a frente e o lado esquerdo de vidro, e o canto de trás em y1."""
    w, d, h = 0.215, 0.43, 0.46
    a, b, f = x - w / 2, x + w / 2, y1 - d
    pe, e = z + 0.018, 0.004
    topo = z + h
    m.caixa((a, f, pe), (b, y1, pe + 0.012), CORPO, 0.003)
    m.caixa((a, f, topo - 0.012), (b, y1, topo), CORPO, 0.003)
    m.caixa((b - 0.01, f, pe + 0.011), (b, y1, topo - 0.011), CORPO, 0.002)
    m.caixa((a, y1 - 0.01, pe + 0.011), (b - 0.009, y1, topo - 0.011), CORPO, 0.002)
    m.caixa((a, f, pe + 0.011), (a + 0.012, f + 0.012, topo - 0.011), CORPO, 0.002)
    m.caixa((a, f + 0.012, pe + 0.011), (a + e, y1 - 0.009, topo - 0.011), VIDRO, 0.0008)
    m.caixa((a + 0.012, f, pe + 0.011), (b - 0.009, f + e, topo - 0.011), VIDRO, 0.0008)
    for sx in (a + 0.025, b - 0.025):
        for sy in (f + 0.04, y1 - 0.04):
            m.disco([(0.006, 0.0), (0.012, 0.0), (0.014, 0.019), (0.006, 0.019)], sx, sy, z, METAL,
                    lados=16)

    # Por dentro: placa-mãe, placa de vídeo, memórias e a capa da fonte.
    m.caixa((b - 0.022, f + 0.12, pe + 0.13), (b - 0.012, y1 - 0.02, topo - 0.03), DENTRO, 0.001)
    m.caixa((a + 0.012, f + 0.05, pe + 0.011), (b - 0.011, y1 - 0.011, pe + 0.1), CORPO, 0.003)
    m.caixa((a + 0.05, f + 0.13, pe + 0.17), (b - 0.02, y1 - 0.014, pe + 0.215), METAL, 0.005)
    m.caixa((a + 0.049, f + 0.15, pe + 0.188), (a + 0.052, y1 - 0.05, pe + 0.196), LUZ, 0.0005)
    for i in range(4):
        y = f + 0.17 + i * 0.011
        m.caixa((b - 0.055, y, topo - 0.17), (b - 0.02, y + 0.005, topo - 0.05), METAL, 0.001)
        m.caixa((b - 0.058, y, topo - 0.17), (b - 0.054, y + 0.005, topo - 0.05), LUZ, 0.0008)

    # Ventoinhas: três na frente, uma no processador e uma atrás.
    def ventoinha(cx, cy, cz, raio, de_lado=False):
        pecas = [(girar_anel([(raio * 0.86, 0.0), (raio, 0.0), (raio, 0.02), (raio * 0.86, 0.02)],
                             40), DENTRO),
                 (girar_anel([(raio * 0.8, 0.006), (raio * 0.862, 0.006), (raio * 0.862, 0.021),
                              (raio * 0.8, 0.021)], 40), LUZ)]
        nucleo = Montagem()
        nucleo.disco([(raio * 0.12, 0.002), (raio * 0.28, 0.002), (raio * 0.28, 0.018),
                      (raio * 0.12, 0.018)], 0.0, 0.0, 0.0, DENTRO, lados=24)
        for k in range(7):
            pa = Montagem()
            pa.haste([(raio * 0.24, 0.0, 0.01), (raio * 0.5, 0.0, 0.01), (raio * 0.77, 0.0, 0.01)],
                     (0.0, 1.0, 0.0), raio * 0.34, 0.003, DENTRO, 2)
            (verts, faces, _), = pa.partes
            pecas.append(((virar(verts, 2 * pi * k / 7), faces), DENTRO))
        pecas += [((v, fc), mat) for v, fc, mat in nucleo.partes]
        for (verts, faces), material in pecas:
            if de_lado:  # virada para -X
                novos = [(cx - c, cy - p, cz + q) for p, q, c in verts]
            else:  # virada para -Y
                novos = [(cx + p, cy - c, cz + q) for p, q, c in verts]
            m.partes.append((novos, faces, material))

    r = 0.06
    meio_z = (pe + topo) / 2
    for i in (-1, 0, 1):
        ventoinha(x, f + 0.034, meio_z + i * 0.128, r)
    ventoinha(b - 0.03, y1 - 0.16, topo - 0.11, r * 0.85, True)
    ventoinha(x, y1 - 0.013, topo - 0.09, r)
    # Botão de ligar em cima.
    m.disco([(0.003, 0.0), (0.008, 0.0), (0.008, 0.0015), (0.003, 0.0015)], b - 0.03, f + 0.04,
            topo - 0.0005, LUZ, lados=16)


def criar_geometria(polegadas, monitores, torre, mesa):
    m = Montagem()
    unico = Montagem()
    largura = criar_monitor(unico, polegadas)
    angulo = 0.3 if monitores > 1 else 0.0
    for i in range(monitores):
        lugar = i - (monitores - 1) / 2
        giro = -angulo * lugar
        # Os monitores dos lados viram para o centro.
        x = lugar * (largura * cos(angulo * abs(lugar) * 0.6) + 0.012)
        y = -0.09 - abs(lugar) ** 2 * largura * sin(angulo) * 0.5
        m.partes += [(virar(verts, giro, x, y), faces, material)
                     for verts, faces, material in unico.partes]
    if torre != 'SEM':
        x = monitores * largura / 2 + 0.2
        criar_torre(m, x, -0.02, -mesa if torre == 'CHAO' else 0.0)
    return m.terminar()


class MESH_OT_objetos_computador(ObjetoBase, bpy.types.Operator):
    """Adiciona um computador, com o cursor 3D marcando o tampo da mesa"""
    bl_idname = "mesh.objetos_computador"
    bl_label = "Computador"

    icone = 'DESKTOP'
    acabamento = ("ligado", "cor_luz", "cor", "suavizacao")

    polegadas: IntProperty(name="Polegadas do monitor", default=27, min=15, max=49)
    monitores: IntProperty(name="Monitores", default=1, min=1, max=3)
    torre: EnumProperty(name="Gabinete", items=(
        ('MESA', "Em cima da mesa", ""), ('CHAO', "No chão", "Embaixo do tampo"),
        ('SEM', "Sem gabinete", "Só o monitor")))
    mesa: medida("Altura da mesa", 0.75, 0.3, 1.2)
    ligado: BoolProperty(name="Ligado", description="Acende a tela e as luzes", default=True)
    cor_luz: prop_cor((0.05, 0.45, 1.0, 1.0), "Cor das luzes")
    cor: prop_cor((0.02, 0.02, 0.022, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        return (("Computador", ("polegadas", "monitores", "torre",
                                *(("mesa",) if self.torre == 'CHAO' else ()))),)

    def gerar(self):
        return criar_geometria(self.polegadas, self.monitores, self.torre, self.mesa)

    def materiais(self):
        return [
            criar_material("Corpo do computador", self.cor, rugosidade=0.4),
            criar_tela(self.ligado),
            criar_material("Metal", (0.2, 0.2, 0.21, 1.0), metalico=1.0, rugosidade=0.35),
            criar_vidro_plano("Vidro do gabinete", (0.75, 0.77, 0.8, 1.0)),
            criar_material("Luzes", self.cor_luz, emissao=3.0 if self.ligado else 0.0),
            criar_material("Peças de dentro", (0.03, 0.032, 0.035, 1.0), rugosidade=0.5),
        ]
