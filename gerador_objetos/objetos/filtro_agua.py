# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..cozinha import torneira
from ..eletro import Montagem
from ..geometria import curva
from ..rotacao import girar, perfil_recipiente

CORPO, PRETO, METAL, LUZ, GALAO, AGUA = range(6)


def criar_barro(m, h, w):
    """Filtro de barro: dois potes empilhados, com a tampa e a torneira."""
    r = min(w / 2, h * 0.4)
    divisa = h * 0.5

    def pote(z0, z1, pe, boca):
        a = z1 - z0
        linhas = [(r * 0.4, z0), (r * pe * 0.97, z0), (r * pe, z0 + a * 0.02)]
        for t in (0.1, 0.22, 0.4, 0.58, 0.74, 0.86):
            linhas.append((r * curva(((0, pe), (0.5, 1.0), (0.9, boca)), t), z0 + a * t))
        linhas += [(r * boca, z0 + a * 0.91), (r * (boca + 0.05), z0 + a * 0.93),
                   (r * (boca + 0.055), z0 + a * 0.98), (r * (boca + 0.03), z1), (r * 0.4, z1)]
        m.disco(linhas, 0.0, 0.0, 0.0, CORPO, lados=48)

    pote(0.0, divisa, 0.8, 0.9)
    pote(divisa - h * 0.004, h * 0.9, 0.84, 0.88)
    z = h * 0.898
    m.disco([(r * 0.4, z), (r * 0.96, z), (r * 0.98, z + h * 0.008), (r * 0.94, z + h * 0.02),
             (r * 0.7, z + h * 0.042), (r * 0.35, z + h * 0.056), (r * 0.13, z + h * 0.062),
             (r * 0.11, z + h * 0.072), (r * 0.19, z + h * 0.084), (r * 0.19, z + h * 0.095),
             (r * 0.08, h)], 0.0, 0.0, 0.0, CORPO, lados=48)
    torneira(m, 0.0, -r * 0.93, h * 0.115, r * 0.42, PRETO, METAL)


def criar_galao(m, h, w, cheio):
    """Bebedouro de mesa, com o galão virado em cima."""
    a, p = w / 2, w / 2
    base = h * 0.45
    z0 = h * 0.02
    for x in (-a * 0.75, a * 0.75):
        for y in (-p * 0.75, p * 0.75):
            q = w * 0.05
            m.disco([(q * 0.4, 0.0), (q, 0.0), (q, z0 * 1.4), (q * 0.4, z0 * 1.4)], x, y, 0.0,
                    PRETO, lados=12)
    # Corpo recortado na frente, onde fica o copo.
    fundo = -p * 0.35
    m.perfil_lateral([(fundo, z0, p, base), (-p, base * 0.62, p, base), (-p, z0, p, base * 0.16)],
                     a, CORPO, w * 0.03)
    m.caixa((-a * 0.88, fundo - w * 0.008, base * 0.17), (a * 0.88, fundo + w * 0.01, base * 0.615),
            PRETO, 0.002)
    m.caixa((-a * 0.7, -p * 0.92, base * 0.15), (a * 0.7, -p * 0.45, base * 0.185), PRETO, 0.002)
    for i in range(6):
        x = a * (-0.55 + 0.22 * i)
        m.caixa((x - a * 0.035, -p * 0.85, base * 0.18), (x + a * 0.035, -p * 0.52, base * 0.195),
                METAL, 0.001)
    for s in (-1, 1):
        x = s * a * 0.36
        m.disco([(w * 0.012, base * 0.52), (w * 0.028, base * 0.52), (w * 0.032, base * 0.63),
                 (w * 0.012, base * 0.63)], x, -p * 0.7, 0.0, METAL, lados=16)
        m.almofada((x - a * 0.15, -p - w * 0.03, base * 0.72), (x + a * 0.15, -p + w * 0.02,
                                                              base * 0.84), w * 0.012, PRETO)
        m.disco([(0.0006, 0.0), (0.002, 0.0), (0.002, 0.0015), (0.0006, 0.0015)], x, -p,
                base * 0.91, LUZ if s < 0 else METAL, True, 10)
    # O galão é feito em pé e depois virado de ponta-cabeça.
    r = w * 0.43
    alto = h - base + h * 0.03
    linha = ((0, 1.0), (0.17, 1.0), (0.2, 0.95), (0.23, 1.0), (0.4, 1.0), (0.43, 0.95), (0.46, 1.0),
             (0.68, 1.0), (0.78, 0.8), (0.88, 0.34), (0.92, 0.26), (1, 0.26))

    def raio(z):
        return r * curva(linha, z / alto)

    parede, canto = r * 0.02, r * 0.12
    alturas = [alto * t for t in (0.13, 0.17, 0.2, 0.23, 0.31, 0.4, 0.43, 0.46, 0.57, 0.68, 0.73,
                                  0.78, 0.83, 0.88, 0.92, 0.97)]
    topo = base - h * 0.03 + alto

    def virado(perfil, material):
        verts, faces = girar(perfil, 40)
        m.partes.append(([(x, -y, topo - z) for x, y, z in verts], faces, material))

    virado(perfil_recipiente(raio, alto, parede, parede * 1.5, canto, alturas), GALAO)
    if cheio:
        # A água vai do gargalo até o nível, encostada no galão.
        z = parede * 2 + canto + (alto * 0.8 - parede * 2 - canto) * (1 - cheio)
        folga = parede * 0.7
        nivel = [(raio(z) * 0.4, z), ((raio(z) - folga) * 0.97, z)]
        virado([*nivel, *((raio(a) - folga, a) for a in (z + alto * 0.004, *alturas)
                          if a > z + alto * 0.002),
                (raio(alto) * 0.4, alto * 0.97)], AGUA)
    # Colar por onde o galão entra.
    m.disco([(r * 0.4, base - h * 0.01), (r * 0.72, base - h * 0.01), (r * 0.7, base + h * 0.006),
             (r * 0.42, base + h * 0.022), (r * 0.36, base + h * 0.022)], 0.0, 0.0, 0.0, CORPO,
            lados=40)


def criar_purificador(m, h, w):
    """Purificador de bancada, com painel de vidro e bandeja."""
    a, p = w / 2, w * 0.62
    m.perfil_lateral([(-p * 0.1, 0.0, p, h), (-p, h * 0.6, p, h), (-p, 0.0, p, h * 0.07)], a, CORPO,
                     w * 0.03)
    m.caixa((-a * 0.9, -p * 0.1 - w * 0.006, h * 0.08), (a * 0.9, -p * 0.1 + w * 0.01, h * 0.59),
            PRETO, 0.002)
    m.caixa((-a * 0.72, -p - w * 0.008, h * 0.66), (a * 0.72, -p + w * 0.02, h * 0.94), PRETO,
            0.003)
    for i in range(3):
        r = w * 0.035
        m.disco([(r * 0.5, 0.0), (r, 0.0), (r, 0.0012), (r * 0.5, 0.0014)], a * 0.42 * (i - 1),
                -p - w * 0.008, h * 0.8, LUZ, True, 20)
    m.disco([(w * 0.02, h * 0.53), (w * 0.045, h * 0.53), (w * 0.055, h * 0.61),
             (w * 0.02, h * 0.61)],
            0.0, -p * 0.55, 0.0, METAL, lados=20)
    m.disco([(w * 0.1, h * 0.065), (w * 0.3, h * 0.065), (w * 0.3, h * 0.078),
             (w * 0.28, h * 0.082), (w * 0.1, h * 0.08)], 0.0, -p * 0.55, 0.0, METAL, lados=32)


class MESH_OT_objetos_filtro_agua(ObjetoBase, bpy.types.Operator):
    """Adiciona um filtro de água na posição do cursor 3D"""
    bl_idname = "mesh.objetos_filtro_agua"
    bl_label = "Filtro de água"

    icone = 'MOD_FLUID'

    tipo: EnumProperty(name="Tipo", items=(
        ('BARRO', "De barro", "Dois potes de barro com torneira"),
        ('GALAO', "Bebedouro com galão", ""),
        ('PURIFICADOR', "Purificador", "De bancada, com painel")))
    escala: FloatProperty(name="Tamanho", description="Multiplica as medidas do modelo",
                          default=1.0, min=0.4, max=2.0)
    cheio: FloatProperty(name="Água no galão", default=0.7, min=0, max=1, subtype='FACTOR')
    cor_barro: prop_cor((0.4, 0.15, 0.075, 1.0), "Cor do barro")
    cor: prop_cor((0.75, 0.75, 0.74, 1.0))
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        cheio = ("cheio",) if self.tipo == 'GALAO' else ()
        return (("Filtro", ("tipo", "escala", *cheio)),)

    @property
    def acabamento(self):
        return ("cor_barro" if self.tipo == 'BARRO' else "cor", "suavizacao")

    def gerar(self):
        m, k = Montagem(), self.escala
        if self.tipo == 'BARRO':
            criar_barro(m, 0.5 * k, 0.25 * k)
        elif self.tipo == 'GALAO':
            criar_galao(m, 0.8 * k, 0.31 * k, self.cheio)
        else:
            criar_purificador(m, 0.38 * k, 0.24 * k)
        return m.terminar()

    def materiais(self):
        if self.tipo == 'BARRO':
            corpo = criar_material("Barro", self.cor_barro, rugosidade=0.8)
        else:
            corpo = criar_material("Plástico", self.cor, rugosidade=0.3)
        return [
            corpo,
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.25),
            criar_material("Metal", (0.62, 0.62, 0.62, 1.0), metalico=1.0, rugosidade=0.22),
            criar_material("Luz", (0.35, 0.8, 1.0, 1.0), emissao=2.0),
            criar_material("Galão", (0.55, 0.8, 1.0, 1.0), rugosidade=0.02, transmissao=1.0),
            criar_material("Água", (0.7, 0.88, 1.0, 1.0), rugosidade=0.0, transmissao=1.0,
                           ior=1.33),
        ]
