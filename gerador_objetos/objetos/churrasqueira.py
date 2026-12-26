# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin
from random import Random

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prender, prop_cor
from ..cozinha import rosca, vasilha
from ..eletro import Montagem
from ..geometria import anel_retangular, inclinar, virar
from ..pecas import corda
from ..texturas import PAREDES, prop_textura

TIJOLO, PEDRA, REFRATARIO, METAL, CARVAO, BRASA, CARNE, CABO, ESMALTE = range(9)


def criar_carvao(m, mx, my, z, tamanho, aceso, redondo=False, y0=0.0):
    """Pedaços de carvão espalhados, com alguns em brasa."""
    sorte = Random(3)
    n = int(mx * my * 4 / tamanho ** 2 * 0.95)
    for i in range(min(170, n)):
        x, y = sorte.uniform(-1, 1), sorte.uniform(-1, 1)
        if redondo and x * x + y * y > 1:
            continue
        t = tamanho * sorte.uniform(0.6, 1.15)
        pedaco = Montagem()
        pedaco.caixa((-t * 0.6, -t * 0.4, 0.0), (t * 0.6, t * 0.4, t * sorte.uniform(0.5, 0.9)),
                     BRASA if aceso and sorte.random() < 0.6 else CARVAO, t * 0.15)
        verts, faces, material = pedaco.partes[0]
        torto = inclinar(verts, sorte.uniform(-0.5, 0.5), 0.0, t * 0.3)
        alto = z + (i % 3) * tamanho * 0.18
        m.partes.append(([(a + x * mx, b + y0 + y * my, c + alto) for a, b, c in
                          virar(torto, sorte.uniform(0, pi))], faces, material))


def criar_espeto(m, x, y0, y1, z, carne):
    """Espeto deitado, com o cabo para a frente (y0)."""
    corda(m, [(x, y0, z), (x, (y0 + y1) / 2, z), (x, y1, z)], 0.003, METAL, 6)
    corda(m, [(x, y0 - 0.12, z), (x, y0 - 0.06, z), (x, y0 + 0.01, z)], [0.011, 0.013, 0.01], CABO,
          12)
    if carne == 'PICANHA':
        # Fatias dobradas em meia-lua, com a capa para fora.
        for i in range(3):
            y = y0 + (y1 - y0) * (0.36 + 0.19 * i)
            arco = [(x + 0.043 * cos(a), y, z + 0.012 + 0.046 * sin(a))
                    for a in (-0.7 + 0.76 * k for k in range(7))]
            corda(m, arco, [0.014, 0.022, 0.025, 0.026, 0.025, 0.022, 0.014], CARNE, 10)
    elif carne == 'LINGUICA':
        for i in range(4):
            y = y0 + (y1 - y0) * (0.3 + 0.16 * i)
            corda(m, [(x - 0.055, y - 0.006, z - 0.004), (x - 0.046, y - 0.004, z),
                      (x, y + 0.004, z + 0.004),
                      (x + 0.046, y - 0.004, z), (x + 0.055, y - 0.006, z - 0.004)],
                  [0.006, 0.015, 0.0165, 0.015, 0.006], CARNE, 10)


def criar_alvenaria(largura, altura, profundidade, espetos, aceso):
    m = Montagem()
    w, d = largura / 2, profundidade
    p = 0.12  # parede
    bancada, boca = 0.82, 1.36
    # Base com o vão da lenha, bancada e fornalha.
    m.em_pe([(-w, 0.0, w, bancada - 0.06)], [(-w + p, 0.09, w - p, bancada - 0.2)], -d, -p * 0.6,
            TIJOLO, 0.006)
    m.caixa((-w, -p * 0.6 - 0.001, 0.0), (w, 0.0, bancada - 0.06), TIJOLO, 0.006)
    m.caixa((-w - 0.04, -d - 0.06, bancada - 0.061), (w + 0.04, 0.0, bancada), PEDRA, 0.008)
    m.em_pe([(-w, bancada - 0.001, w, boca + 0.12)], [(-w + p, bancada + 0.03, w - p, boca)], -d,
            -p * 0.6, TIJOLO, 0.006)
    m.caixa((-w, -p * 0.6 - 0.001, bancada - 0.001), (w, 0.0, boca + 0.12), TIJOLO, 0.006)
    # Forro de tijolo refratário no fundo da fornalha e mureta que segura o carvão.
    m.caixa((-w + p - 0.002, -p * 0.6 - 0.025, bancada + 0.028),
            (w - p + 0.002, -p * 0.6, boca + 0.002), REFRATARIO, 0.004)
    m.caixa((-w + p - 0.002, -d + 0.03, bancada + 0.028),
            (w - p + 0.002, -d + 0.085, bancada + 0.14), REFRATARIO, 0.006)
    # Coifa que afina até a chaminé.
    z0 = boca + 0.12
    z1 = min(z0 + 0.55, altura - 0.35)
    c = min(0.15, w * 0.5)
    fundo = 0.0

    def anel(meio_x, frente, z):
        return anel_retangular(0.0, (frente + fundo) / 2, meio_x, (fundo - frente) / 2, 0.006, z)

    aneis = [anel(w * 0.6, -d * 0.6, z0 - 0.002), anel(w - 0.004, -d + 0.004, z0 - 0.002),
             anel(w, -d, z0 + 0.004), anel(w, -d, z0 + 0.05)]
    for t in (0.04, 0.35, 0.65, 0.96):
        aneis.append(anel(w + (c - w) * t, -d + (d - 2 * c) * t, z0 + 0.05 + (z1 - z0 - 0.05) * t))
    aneis += [anel(c, -2 * c, z1), anel(c, -2 * c, z1 + 0.04), anel(c, -2 * c, altura - 0.14),
              anel(c, -2 * c, altura - 0.12), anel(c * 0.5, -1.5 * c, altura - 0.12)]
    m.aneis(aneis, TIJOLO)
    # Chapéu da chaminé sobre quatro pezinhos.
    for sx in (-1, 1):
        for y in (-2 * c + 0.03, -0.03):
            m.caixa((sx * (c - 0.03) - 0.02, y - 0.02, altura - 0.121),
                    (sx * (c - 0.03) + 0.02, y + 0.02,
                                                                       altura - 0.039), PEDRA,
                                                                       0.003)
    m.caixa((-c - 0.05, -2 * c - 0.05, altura - 0.04), (c + 0.05, 0.0, altura), PEDRA, 0.008)

    y0, y1 = -d + 0.085, -p * 0.6 - 0.025
    criar_carvao(m, w - p - 0.05, (y1 - y0) / 2 - 0.05, bancada + 0.028, 0.055, aceso,
                 y0=(y0 + y1) / 2)
    # Dois apoios de metal e os espetos.
    zg = bancada + 0.27
    for y in (y0 - 0.02, y1 - 0.03):
        corda(m, [(-w + p - 0.01, y, zg - 0.0075), (0.0, y, zg - 0.0075),
                  (w - p + 0.01, y, zg - 0.0075)],
              0.006, METAL, 8)
    livre = w - p - 0.09
    for i in range(espetos):
        x = livre * (2 * (i + 0.5) / espetos - 1)
        criar_espeto(m, x, -d - 0.1, y1 - 0.01, zg + 0.002, 'LINGUICA' if i % 3 == 1 else 'PICANHA')
    return m.terminar(), (0.0, (y0 + y1) / 2, bancada + 0.2)


def criar_bafo(altura, diametro, abertura, aceso, comida):
    """Churrasqueira redonda de tampa, com três pés e duas rodas."""
    m = Montagem()
    r = diametro / 2
    zb = altura * 0.68  # borda da bacia
    fundo = min(r * 0.78, zb * 0.6)

    def raio(z):
        t = min(1.0, z / fundo)
        return r * (0.3 + 0.7 * (1 - (1 - t) ** 2.1) ** 0.62)

    vasilha(m, raio, fundo, 0.006, 0.008, 0.02, zb - fundo, ESMALTE, ESMALTE, 48)
    rosca(m, r - 0.002, 0.006, 0.0, 0.0, zb, ESMALTE, 48)
    # Grelha e carvão.
    zg = zb - 0.022
    rg = raio(fundo - 0.022) - 0.012
    rosca(m, rg, 0.004, 0.0, 0.0, zg, METAL, 48)
    n = 17
    for i in range(1, n):
        x = rg * (2 * i / n - 1)
        y = (rg * rg - x * x) ** 0.5
        corda(m, [(x, -y, zg), (x, 0.0, zg), (x, y, zg)], 0.0026, METAL, 6)
    zc = zb - fundo * 0.52
    criar_carvao(m, raio(fundo * 0.48) * 0.66, raio(fundo * 0.48) * 0.66, zc, 0.045, aceso, True)
    m.disco([(r * 0.2, zc - 0.012), (raio(fundo * 0.46) - 0.012, zc - 0.012),
             (raio(fundo * 0.46) - 0.012, zc - 0.004), (r * 0.2, zc - 0.004)], 0.0, 0.0, 0.0, METAL,
            lados=40)
    if comida:
        for i, (x, y, g) in enumerate(((-0.3, 0.2, 0.3), (0.3, 0.3, -0.4), (0.05, -0.35, 0.9))):
            bife = Montagem()
            bife.almofada((-r * 0.27, -r * 0.18, 0.0), (r * 0.27, r * 0.18, 0.022), 0.01, CARNE)
            verts, faces, mat = bife.partes[0]
            m.partes.append(([(a, b, c + zg + 0.0025) for a, b, c in virar(verts, g, x * rg * 1.3,
                                                                           y * rg * 1.3)], faces,
                                                                           mat))
    # Tampa em cúpula, que abre para trás.
    t = Montagem()
    alto = r * 0.72
    angulos = (pi / 2 * k / 9 for k in range(9))
    fora = [(r * 1.012 * cos(a), zb + 0.006 + alto * sin(a)) for a in angulos]
    dentro = [(x - 0.006 * cos(k / 9 * pi / 2), z - 0.006 * sin(k / 9 * pi / 2) - 0.0005)
              for k, (x, z) in enumerate(fora)]
    t.disco([*dentro[::-1], *fora], 0.0, 0.0, 0.0, ESMALTE, lados=48)
    topo = zb + alto
    corda(t, [(-0.06, 0.0, topo - 0.006), (-0.056, 0.0, topo + 0.03), (-0.03, 0.0, topo + 0.045),
              (0.03, 0.0, topo + 0.045), (0.056, 0.0, topo + 0.03), (0.06, 0.0, topo - 0.006)],
              0.009, CABO,
          12)
    m.disco([(0.008, zb - 0.03), (0.018, zb - 0.03), (0.018, zb + 0.02), (0.008, zb + 0.02)], 0.0,
            r + 0.02, 0.0, METAL, lados=16)
    m.partes += [(inclinar(v, abertura, r + 0.02, zb + 0.006), f, mat) for v, f, mat in t.partes]
    # Pés: o da frente é reto e os de trás levam as rodas.
    for a, roda in ((-pi / 2, False), (pi / 6, True), (5 * pi / 6, True)):
        q, za = raio(fundo * 0.35) - 0.004, zb - fundo * 0.65
        c, s = cos(a), sin(a)
        pe = 0.075 if roda else 0.0
        corda(m, [(c * q, s * q, za), (c * r * 0.92, s * r * 0.92, (za + pe) / 2),
                  (c * r * 1.05, s * r * 1.05, pe + 0.004)], 0.011, METAL, 10)
        if roda:
            x, y = c * (r * 1.05), s * r * 1.05
            lado = 1 if c > 0 else -1
            aro = Montagem()
            aro.disco([(0.02, 0.0), (0.066, 0.0), (0.075, 0.006), (0.075, 0.022), (0.066, 0.028),
                       (0.02, 0.028)], 0.0, 0.0, 0.0, CABO, lados=32)
            verts, faces, mat = aro.partes[0]
            m.partes.append(([(x + lado * 0.014 + (h if lado > 0 else h - 0.028), y + p, 0.075 + g)
                              for p, g, h in verts], faces, mat))
    y = r * 1.05 * sin(pi / 6)
    x = r * 1.05 * cos(pi / 6)
    corda(m, [(-x - 0.03, y, 0.075), (0.0, y, 0.075), (x + 0.03, y, 0.075)], 0.008, METAL, 10)
    # Alças de lado.
    for s in (-1, 1):
        z = zb - 0.035
        corda(m, [(s * (r - 0.012), -0.07, z), (s * (r + 0.03), -0.066, z),
                  (s * (r + 0.045), -0.045, z),
                  (s * (r + 0.045), 0.045, z), (s * (r + 0.03), 0.066, z),
                  (s * (r - 0.012), 0.07, z)],
              0.008, CABO, 10)
    return m.terminar(), (0.0, 0.0, zc + 0.08)


class MESH_OT_objetos_churrasqueira(ObjetoBase, bpy.types.Operator):
    """Adiciona uma churrasqueira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_churrasqueira"
    bl_label = "Churrasqueira"

    icone = 'LIGHT_SUN'
    veios = 'XXXXXXXXX'

    tipo: EnumProperty(name="Tipo", items=(
        ('ALVENARIA', "De alvenaria", "Com bancada, coifa e chaminé"),
        ('BAFO', "Redonda com tampa", "Portátil, com rodas")))
    largura: medida("Largura", 0.95, 0.7, 1.6)
    altura: medida("Altura com a chaminé", 2.6, 2.1, 4)
    profundidade: medida("Profundidade", 0.65, 0.5, 0.9)
    bafo_alt: medida("Altura", 0.95, 0.7, 1.2)
    diametro: medida("Diâmetro", 0.56, 0.4, 0.75)
    abertura: FloatProperty(name="Abertura da tampa", default=1.2, min=0.0, max=1.5,
                            subtype='ANGLE')
    espetos: IntProperty(name="Espetos", default=4, min=0, max=7)
    carne: BoolProperty(name="Carne", default=True)
    aceso: BoolProperty(name="Fogo aceso", description="Carvão em brasa e luz quente", default=True)
    revestimento: prop_textura("Tijolo", PAREDES, 'red_brick')
    cor: prop_cor((0.42, 0.13, 0.07, 1.0))
    cor_esmalte: prop_cor((0.02, 0.02, 0.022, 1.0), "Cor da churrasqueira")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        if self.tipo == 'ALVENARIA':
            return (("Churrasqueira", ("tipo", "largura", "altura", "profundidade")),
                    ("Fogo", ("aceso", "espetos")))
        return (("Churrasqueira", ("tipo", "bafo_alt", "diametro", "abertura")),
                ("Fogo", ("aceso", "carne")))

    @property
    def acabamento(self):
        if self.tipo == 'BAFO':
            return ("cor_esmalte", "suavizacao")
        return ("revestimento", *(("cor",) if self.revestimento == 'COR' else ()), "suavizacao")

    def montar(self):
        if self.tipo == 'ALVENARIA':
            return criar_alvenaria(self.largura, self.altura, self.profundidade, self.espetos,
                                   self.aceso)
        return criar_bafo(self.bafo_alt, self.diametro, self.abertura, self.aceso, self.carne)

    def gerar(self):
        return self.montar()[0]

    def materiais(self):
        tijolo = criar_material("Tijolo", self.cor, rugosidade=0.9)
        if self.tipo == 'ALVENARIA':
            self.texturizar(tijolo, self.revestimento)
        return [
            tijolo,
            criar_material("Pedra", (0.3, 0.29, 0.28, 1.0), rugosidade=0.6),
            criar_material("Refratário", (0.5, 0.33, 0.18, 1.0), rugosidade=0.95),
            criar_material("Metal", (0.45, 0.45, 0.45, 1.0), metalico=1.0, rugosidade=0.35),
            criar_material("Carvão", (0.012, 0.011, 0.01, 1.0), rugosidade=0.95),
            criar_material("Brasa", (1.0, 0.13, 0.015, 1.0), rugosidade=0.9, emissao=5.0),
            criar_material("Carne", (0.2, 0.06, 0.025, 1.0), rugosidade=0.45),
            criar_material("Cabo", (0.05, 0.03, 0.02, 1.0), rugosidade=0.6),
            criar_material("Esmalte", self.cor_esmalte, rugosidade=0.15)]

    def completar(self, context, objeto):
        if not self.aceso:
            return
        dados = bpy.data.lights.new("Luz da brasa", 'POINT')
        dados.energy = 8
        dados.color = (1.0, 0.35, 0.1)
        dados.shadow_soft_size = 0.1
        prender(objeto, bpy.data.objects.new("Luz da brasa", dados), self.montar()[1])
