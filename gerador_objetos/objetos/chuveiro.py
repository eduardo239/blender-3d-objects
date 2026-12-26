# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..geometria import inclinar

METAL, PRETO, PLASTICO, VIDRO, AGUA = range(5)
LADO_X, LADO_Y = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)


def flange(m, x, z, raio):
    """Acabamento redondo de um cano que sai da parede."""
    m.disco([(raio * 0.4, -0.001), (raio, -0.001), (raio, 0.004), (raio * 0.75, 0.011),
             (raio * 0.4, 0.012)], x, 0.0, z, METAL, True, 24)


def furinhos(formato, raio):
    """Posições (x, y) das saídas de água."""
    if formato == 'QUADRADO':
        n = 7
        return [(raio * 0.8 * (2 * i / (n - 1) - 1), raio * 0.8 * (2 * j / (n - 1) - 1))
                for i in range(n) for j in range(n)]
    return [(0.0, 0.0)] + [(raio * 0.27 * k * cos(2 * pi * i / (6 * k)),
                            raio * 0.27 * k * sin(2 * pi * i / (6 * k)))
                           for k in (1, 2, 3) for i in range(6 * k)]


def criar_box(m, tipo, largura, fundo, altura, abertura):
    """Vidros do box: a frente em y = -fundo e, no canto, também o lado direito."""
    meio, v = largura / 2, 0.008
    y = -fundo
    base, topo = 0.03, altura
    # Trilhos no chão e em cima.
    m.caixa((-meio, y - 0.022, 0.0), (meio, y + 0.022, base), METAL, 0.002)
    m.caixa((-meio, y - 0.022, topo - 0.035), (meio, y + 0.022, topo), METAL, 0.002)
    # Uma folha fixa e uma que corre por fora dela.
    folha = meio + 0.025
    m.caixa((meio - folha, y + 0.006, base - 0.004), (meio - 0.002, y + 0.006 + v, topo - 0.03),
            VIDRO, 0.001)
    x = -meio + 0.002 + (meio - 0.03) * abertura
    m.caixa((x, y - 0.006 - v, base - 0.004), (x + folha, y - 0.006, topo - 0.03), VIDRO, 0.001)
    m.puxador(x + 0.06, y - 0.006 - v, altura * 0.52, min(0.3, altura * 0.2), True, 0.012, 0.028,
              METAL)
    lados = (-1, 1) if tipo == 'FRENTE' else (-1,)
    for s in lados:
        a, b = sorted((s * meio, s * (meio - 0.014)))
        m.caixa((a, y - 0.018, base - 0.002), (b, y + 0.018, topo - 0.03), METAL, 0.002)
    if tipo == 'CANTO':
        m.caixa((meio - 0.02, y - 0.02, 0.0), (meio + 0.02, y + 0.02, topo), METAL, 0.003)
        m.caixa((meio - 0.012, y + 0.018, 0.0), (meio + 0.012, 0.0, base), METAL, 0.002)
        m.caixa((meio - 0.012, y + 0.018, topo - 0.03), (meio + 0.012, 0.0, topo), METAL, 0.002)
        m.caixa((meio - v / 2, y + 0.015, base - 0.004), (meio + v / 2, -0.001, topo - 0.026),
                VIDRO, 0.001)


def criar_geometria(tipo, formato, diametro, altura, braco, pe_direito, ducha, registro, ligado,
                    box, box_largura, box_fundo, box_altura, abertura):
    m = Montagem()
    eletrico = tipo == 'ELETRICO'
    r = min(diametro, 0.24) / 2 if eletrico else diametro / 2
    braco = max(braco, r + 0.03)
    yc, h = -braco, altura
    cano = 0.022

    # Cabeça.
    if eletrico:
        formato = 'REDONDO'
        corpo = 0.13
        m.disco([(r * 0.4, 0.0), (r * 0.94, 0.0), (r, 0.004), (r, 0.016), (r * 0.95, 0.026),
                 (r * 0.8, 0.05), (r * 0.72, 0.085), (r * 0.66, corpo - 0.015),
                 (r * 0.56, corpo), (r * 0.3, corpo + 0.004)], 0.0, yc, h, PLASTICO, lados=32)
        # Chave de temperatura.
        m.disco([(0.006, -0.01), (0.017, -0.01), (0.017, 0.006), (0.014, 0.009), (0.006, 0.009)],
                0.0, yc - r * 0.72, h + 0.075, PRETO, True, 16)
        entrada = h + 0.09
    elif formato == 'QUADRADO':
        m.caixa((-r, yc - r, h), (r, yc + r, h + 0.01), METAL, 0.002)
        entrada = h + 0.075
    else:
        m.disco([(r * 0.4, 0.0), (r * 0.97, 0.0), (r, 0.002), (r, 0.007), (r * 0.95, 0.01),
                 (r * 0.3, 0.014)], 0.0, yc, h, METAL, lados=40)
        entrada = h + 0.075
    if not eletrico:
        # Junta entre o braço e a cabeça.
        m.disco([(0.008, 0.004), (0.022, 0.004), (0.022, 0.024), (0.016, 0.03), (0.016, 0.046),
                 (0.007, 0.046)], 0.0, yc, h, METAL, lados=20)

    # Braço da parede ou do teto.
    if tipo == 'TETO':
        topo = max(pe_direito, h + 0.1)
        m.haste([(0.0, yc, h + 0.03), (0.0, yc, (h + topo) / 2), (0.0, yc, topo)], LADO_X,
                cano, cano, METAL, 3)
        m.disco([(0.012, -0.012), (0.024, -0.011), (0.032, -0.004), (0.032, 0.0), (0.012, 0.0)],
                0.0, yc, topo, METAL, lados=24)
    elif eletrico:
        flange(m, 0.0, entrada, 0.032)
        fim = yc + r * 0.6
        m.haste([(0.0, 0.0, entrada), (0.0, fim / 2, entrada), (0.0, fim, entrada)], LADO_X,
                cano, cano, PLASTICO, 3)
        # Fio até a saída na parede.
        z = h + 0.24
        m.caixa((0.055, -0.008, z - 0.035), (0.125, 0.0, z + 0.035), PLASTICO, 0.003)
        x, y = 0.09, yc + r * 0.45
        tam = (x * x + y * y) ** 0.5
        # O fio fica no plano que vai do corpo até a saída.
        m.haste([(x * t, y + (-0.006 - y) * t, z0) for t, z0 in (
            (0.0, h + 0.1), (0.12, h + 0.17), (0.45, h + 0.22), (0.8, z - 0.005), (1.0, z))],
                (-(-0.006 - y) / tam, x / tam, 0.0), 0.007, 0.007, PRETO, 4)
    else:
        flange(m, 0.0, entrada, 0.03)
        c = 0.032  # raio da curva
        arco = [(0.0, yc + c - c * sin(a), entrada - c + c * cos(a))
                for a in (pi / 12 * k for k in range(7))]
        m.haste([(0.0, 0.0, entrada), (0.0, yc * 0.5, entrada), *arco, (0.0, yc, h + 0.036)],
                LADO_X, cano, cano, METAL, 1)

    pontos = furinhos(formato, r)
    for x, y in pontos:
        m.disco([(0.0008, -0.0015), (0.0022, -0.0015), (0.0026, 0.001), (0.0008, 0.001)],
                x, yc + y, h, PRETO, lados=8)
    if ligado:
        for i, (x, y) in enumerate(pontos):
            # Os jatos abrem um pouco e terminam no chão.
            abre = 1.0 + 0.35 * h / 2
            m.haste([(x * (1 + (abre - 1) * t), yc + y * (1 + (abre - 1) * t),
                      (h - 0.001) * (1 - t) + 0.002 * t) for t in (0.0, 0.35, 0.7, 1.0)],
                    (0.0, 1.0, 0.0) if abs(y) < 1e-9 else lado_do_jato(x, y),
                    0.0026 + 0.0006 * (i % 3), 0.0026 + 0.0006 * (i % 3), AGUA, 1)

    zr = min(1.1, h * 0.55)
    if registro:
        x = 0.0
        flange(m, x, zr, 0.06 if not eletrico else 0.03)
        m.disco([(0.008, 0.005), (0.021, 0.005), (0.021, 0.05), (0.018, 0.055), (0.008, 0.055)],
                x, 0.0, zr, METAL, True, 24)
        if eletrico:
            for a in (0.0, pi / 2):  # volante em cruz
                m.haste([(x - 0.032 * cos(a), -0.046, zr - 0.032 * sin(a)), (x, -0.046, zr),
                         (x + 0.032 * cos(a), -0.046, zr + 0.032 * sin(a))], LADO_Y, 0.012,
                        0.012, METAL, 2)
        else:
            m.haste([(x, -0.045, zr), (x, -0.049, zr + 0.04), (x, -0.058, zr + 0.095)], LADO_X,
                    0.018, 0.009, METAL, 3)

    if ducha:
        # Ducha de mão em uma barra, com a mangueira.
        x, z0, z1 = 0.24, zr - 0.02, min(h - 0.15, zr + 0.62)
        m.haste([(x, -0.05, z0), (x, -0.05, (z0 + z1) / 2), (x, -0.05, z1)], LADO_X, 0.018, 0.018,
                METAL, 3)
        for z in (z0 + 0.03, z1 - 0.03):
            flange(m, x, z, 0.02)
            m.haste([(x, 0.0, z), (x, -0.025, z), (x, -0.05, z)], LADO_X, 0.014, 0.014, METAL, 1)
        zs = z0 + (z1 - z0) * 0.72  # suporte
        m.caixa((x - 0.018, -0.105, zs - 0.017), (x + 0.018, -0.036, zs + 0.017), PRETO, 0.005)
        m.haste([(x, -0.085, zs - 0.075), (x, -0.087, zs), (x, -0.097, zs + 0.08),
                 (x, -0.118, zs + 0.135)], LADO_X, 0.024, 0.022, METAL, 4)
        cabeca = Montagem()
        yb, zb = -0.118, zs + 0.15
        cabeca.disco([(0.018, -0.012), (0.036, -0.01), (0.05, 0.002), (0.052, 0.01),
                      (0.048, 0.013), (0.018, 0.013)], x, yb, zb, METAL, True, 28)
        cabeca.disco([(0.015, 0.012), (0.041, 0.012), (0.041, 0.0145), (0.015, 0.0145)],
                     x, yb, zb, PRETO, True, 28)
        m.partes += [(inclinar(v, radians(-32), yb, zb), f, mat) for v, f, mat in cabeca.partes]
        # Saída de água na parede e mangueira até o cabo da ducha.
        xs, zs2 = x + 0.15, zr
        flange(m, xs, zs2, 0.024)
        m.haste([(xs, 0.0, zs2), (xs, -0.04, zs2), (xs, -0.075, zs2 - 0.004),
                 (xs, -0.085, zs2 - 0.035)], LADO_X, 0.02, 0.02, METAL, 3)
        baixo = max(0.12, zr - 0.42)
        zc = zs - 0.07
        m.haste([(x, -0.085, zc), (x, -0.085, zc - (zc - baixo) * 0.4),
                 (x + 0.008, -0.085, zc - (zc - baixo) * 0.8), (x + 0.075, -0.085, baixo),
                 (xs - 0.008, -0.085, baixo + (zs2 - baixo) * 0.35), (xs, -0.085, zs2 - 0.03)],
                LADO_Y, 0.013, 0.013, METAL, 6)

    if box != 'SEM':
        criar_box(m, box, box_largura, box_fundo, box_altura, abertura)
        # Ralo quadrado.
        y = -min(box_fundo * 0.5, box_fundo - 0.1)
        m.caixa((-0.055, y - 0.055, 0.0), (0.055, y + 0.055, 0.004), METAL, 0.001)
        for i in range(5):
            x = 0.018 * (i - 2)
            m.caixa((x - 0.004, y - 0.042, 0.002), (x + 0.004, y + 0.042, 0.0046), PRETO, 0.0005)
    return m.terminar()


def lado_do_jato(x, y):
    """Vetor deitado, perpendicular ao plano em que o jato abre."""
    tam = (x * x + y * y) ** 0.5
    return (-y / tam, x / tam, 0.0)


class MESH_OT_objetos_chuveiro(ObjetoBase, bpy.types.Operator):
    """Adiciona um chuveiro na posição do cursor 3D"""
    bl_idname = "mesh.objetos_chuveiro"
    bl_label = "Chuveiro"

    icone = 'OUTLINER_DATA_LIGHTPROBE'

    tipo: EnumProperty(name="Tipo", items=(
        ('PAREDE', "De parede", "Ducha com braço saindo da parede"),
        ('TETO', "De teto", "Ducha presa no teto"),
        ('ELETRICO', "Elétrico", "Chuveiro elétrico de plástico")))
    formato: EnumProperty(name="Formato", items=(
        ('REDONDO', "Redondo", ""), ('QUADRADO', "Quadrado", "")))
    diametro: medida("Tamanho", 0.25, 0.1, 0.4)
    altura: medida("Altura", 2.1, 1.5, 2.4, "Do chão até a saída da água")
    braco: medida("Distância da parede", 0.38, 0.12, 0.6)
    pe_direito: medida("Altura do teto", 2.6, 2, 3.2)
    ducha: BoolProperty(name="Ducha de mão", default=True)
    registro: BoolProperty(name="Registro", default=True)
    ligado: BoolProperty(name="Água caindo", default=False)
    box: EnumProperty(name="Box de vidro", default='CANTO', items=(
        ('SEM', "Sem box", ""), ('FRENTE', "Só a frente", "Entre duas paredes"),
        ('CANTO', "De canto", "Frente e lado direito, com parede à esquerda")))
    box_largura: medida("Largura do box", 1.2, 0.8, 2)
    box_fundo: medida("Profundidade do box", 0.95, 0.7, 1.5)
    box_altura: medida("Altura do box", 1.95, 1.5, 2.4)
    abertura: FloatProperty(name="Abertura da porta", default=0.0, min=0.0, max=1.0,
                            subtype='FACTOR')
    metal: EnumProperty(name="Metais", items=(
        ('CROMADO', "Cromado", ""), ('PRETO', "Preto fosco", ""), ('DOURADO', "Dourado", "")))
    cor: prop_cor((0.8, 0.8, 0.79, 1.0), "Cor do plástico")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        ducha = ("tipo", *(("formato",) if self.tipo != 'ELETRICO' else ()), "diametro", "altura",
                 "braco", *(("pe_direito",) if self.tipo == 'TETO' else ()))
        medidas = (("box_largura", "box_fundo", "box_altura", "abertura")
                   if self.box != 'SEM' else ())
        return (("Chuveiro", ducha), ("Partes", ("registro", "ducha", "ligado")),
                ("Box", ("box", *medidas)))

    @property
    def acabamento(self):
        return ("metal", *(("cor",) if self.tipo == 'ELETRICO' else ()), "suavizacao")

    def gerar(self):
        return criar_geometria(self.tipo, self.formato, self.diametro, self.altura, self.braco,
                               self.pe_direito, self.ducha, self.registro, self.ligado, self.box,
                               self.box_largura, self.box_fundo, self.box_altura, self.abertura)

    def materiais(self):
        cor, metalico, rugosidade = {
            'CROMADO': ((0.7, 0.7, 0.7, 1.0), 1.0, 0.08),
            'PRETO': ((0.015, 0.015, 0.016, 1.0), 0.3, 0.42),
            'DOURADO': ((0.72, 0.46, 0.18, 1.0), 1.0, 0.24)}[self.metal]
        return [
            criar_material("Metal", cor, metalico=metalico, rugosidade=rugosidade),
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.45),
            criar_material("Plástico", self.cor, rugosidade=0.25),
            criar_vidro_plano("Vidro do box", (0.93, 0.98, 0.96, 1.0)),
            criar_material("Água", (0.92, 0.97, 1.0, 1.0), rugosidade=0.0, transmissao=1.0,
                           ior=1.33),
        ]
