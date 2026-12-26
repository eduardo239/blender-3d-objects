# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_tecido_fino, medida, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular, curva, dar_espessura, faces_da_grade, ligar_aneis
from ..rotacao import girar, girar_anel

TECIDO, VOIL, METAL = range(3)
LADO = (0.0, 1.0, 0.0)


def criar_pano(m, x_fixo, sentido, largura, y, z0, z1, prega, fundura, material, presa=0.0,
               semente=0.0):
    """Pano com pregas, preso em cima. Ele começa em x_fixo e vai para o sentido dado.

    presa é a altura do laço, ou 0 quando o pano cai solto. Devolve onde fica o laço."""
    pregas = max(2, round(largura / prega))
    colunas = pregas * 8 + 1
    alto = z1 - z0
    alturas = [z1, z1 - 0.012] + [z1 - alto * t for t in (0.06, 0.18, 0.32, 0.46, 0.6, 0.74, 0.88)]
    perfil = ()
    if presa:
        # O pano se junta no laço e volta a abrir embaixo.
        k = min(1.0, alto / 1.5)
        alturas += [presa + h * k for h in (
            0.42, 0.35, 0.28, 0.22, 0.16, 0.11, 0.05, 0.0, -0.05, -0.11, -0.16, -0.22)]
        # Um pano baixo e largo não chega a se juntar tanto.
        junta = min(1.0, 0.8 * alto / largura)
        perfil = [(z, 1 - (1 - w) * junta) for z, w in (
            (z0, 0.62), (presa - 0.2 * k, 0.5), (presa, 0.36), (presa + 0.3 * k, 0.6), (z1, 1.0))]
    alturas += [z0 + 0.012, z0]
    unicas = []
    for z in sorted(alturas, reverse=True):
        if z0 <= z <= z1 and (not unicas or unicas[-1] - z > 0.008):
            unicas.append(z)
    pontos = []
    for z in unicas:
        desce = (z1 - z) / alto
        w = largura * (curva(perfil, z) if presa else 1.0)
        passo = w / pregas
        a = min(fundura * (0.75 + 0.25 * desce), passo * 0.5)
        for j in range(colunas):
            t = j / (colunas - 1)
            fase = 2 * pi * pregas * t
            # Cada prega é um pouco diferente e balança ao descer.
            jeito = 1 + 0.22 * sin(2.7 * fase / (2 * pi) + semente) * desce
            x = w * t + passo * 0.1 * desce * sin(1.3 * fase / (2 * pi) + semente * 2)
            pontos.append((x_fixo + sentido * x, y - a * jeito * sin(fase), z))
    faces = faces_da_grade(len(unicas), colunas)
    if sentido < 0:
        faces = [tuple(reversed(face)) for face in faces]
    grossura = 0.003 if presa else 0.0016
    m.partes.append((*dar_espessura(pontos, [grossura] * len(pontos), faces), material))
    if presa:
        meio = largura * curva(perfil, presa) / 2
        xc = x_fixo + sentido * meio
        fora = min(fundura, meio * 2 / pregas * 0.5) * 1.25 + 0.006
        aneis = [anel_retangular(xc, y, meio + 0.014 + f, fora + f, fora * 0.6, presa + h)
                 for f, h in ((0.0, -0.025), (0.003, -0.027), (0.005, -0.02), (0.005, 0.02),
                              (0.003, 0.027), (0.0, 0.025))]
        m.partes.append((*ligar_aneis(aneis, True), material))
    return pregas


def criar_varao(m, meio, y, z, raio, ponteira):
    m.haste([(-meio, y, z), (0.0, y, z), (meio, y, z)], LADO, 2 * raio, 2 * raio, METAL, 1)
    if ponteira:
        r = raio * 1.9
        for s in (-1, 1):
            verts, faces = bola(r)
            m.partes.append(([(s * (meio - 0.004 + h), y + s * a, z + b) for a, b, h in verts],
                             faces, METAL))
    apoios = (-meio + 0.06, meio - 0.06) if meio < 1.3 else (-meio + 0.06, 0.0, meio - 0.06)
    for x in apoios:
        m.haste([(x, 0.0, z - raio * 0.4), (x, y / 2, z - raio * 0.4), (x, y, z - raio * 0.4)],
                (1.0, 0.0, 0.0), raio * 0.9, raio * 0.9, METAL, 1)
        m.disco([(raio * 0.6, -0.001), (raio * 1.9, -0.001), (raio * 1.9, 0.004),
                 (raio * 0.6, 0.006)], x, 0.0, z - raio * 0.4, METAL, True, 20)


def bola(r):
    return girar([(r * 0.45, 0.0), (r * 0.5, r * 0.2)]
                 + [(r * cos(a), r * 1.05 + r * sin(a)) for a in (-0.7, -0.3, 0.1, 0.5, 0.9, 1.3)],
                 16)


def argola(m, x, y, z, raio):
    """Argola em volta do varão."""
    g = 0.0022
    contorno = [(raio + g * cos(a), g * sin(a)) for a in (2 * pi * k / 6 for k in range(6))]
    verts, faces = girar_anel(contorno, 16)
    m.partes.append(([(x + h, y + a, z + b) for a, b, h in verts], faces, METAL))


def criar_geometria(largura, altura, chao, folhas, abertura, presa, voil, suporte, prega):
    meio = largura / 2
    m = Montagem()
    y = -0.11 if voil else -0.085
    raio = 0.012
    varao = suporte == 'VARAO'
    topo = altura - (raio + 0.03 if varao else 0.032)
    fundura = 0.045
    laco = chao + (topo - chao) * 0.4 if presa else 0.0

    cada = largura / folhas
    largo = cada * (1 - 0.68 * abertura)
    lados = ((-meio, 1), (meio, -1)) if folhas == 2 else ((-meio, 1),)
    for i, (x, s) in enumerate(lados):
        n = criar_pano(m, x, s, largo - 0.004, y, chao, topo, prega * (1 - 0.68 * abertura) + 1e-6,
                       fundura, TECIDO, laco, 1.0 + 2.3 * i)
        if varao:
            for k in range(n):
                xa = x + s * (largo - 0.004) * (k + 0.5) / n
                argola(m, xa, y, altura - 0.008, raio + 0.009)
                m.caixa((xa - 0.002, y - 0.002, topo - 0.006),
                        (xa + 0.002, y + 0.002, altura - 0.0285), METAL, 0.0005)
    if voil:
        criar_pano(m, -meio, 1, largura, -0.034, chao, topo, 0.09, 0.014, VOIL, 0.0, 4.0)

    if varao:
        criar_varao(m, meio + 0.07, y, altura, raio, True)
        if voil:
            criar_varao(m, meio + 0.03, -0.034, topo + 0.002, 0.005, False)
    else:
        # Trilho com bandô liso, para prender no teto ou na parede.
        m.caixa((-meio - 0.02, y - 0.066, altura - 0.035), (meio + 0.02, 0.0, altura), METAL, 0.003)
        m.caixa((-meio - 0.02, y - 0.066, altura - 0.12), (meio + 0.02, y - 0.054, altura - 0.03),
                METAL, 0.003)
    return m.terminar()


class MESH_OT_objetos_cortina(ObjetoBase, bpy.types.Operator):
    """Adiciona uma cortina encostada na parede, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_cortina"
    bl_label = "Cortina"

    icone = 'MOD_CLOTH'

    largura: medida("Largura", 2.0, 0.6, 4)
    altura: medida("Altura do suporte", 2.4, 0.8, 3, "Do chão até o varão ou o trilho")
    chao: FloatProperty(name="Barra ao chão", description="Distância do chão até a barra",
                        default=0.02, min=0.0, soft_max=1.5, max=5.0, unit='LENGTH')
    folhas: IntProperty(name="Folhas", default=2, min=1, max=2)
    abertura: FloatProperty(name="Abertura", default=0.55, min=0.0, max=1.0, subtype='FACTOR')
    presa: BoolProperty(name="Presa com laço", default=False)
    voil: BoolProperty(name="Voil atrás", description="Pano fino e transparente, sempre fechado",
                       default=True)
    suporte: EnumProperty(name="Suporte", items=(
        ('VARAO', "Varão", "Com argolas"), ('TRILHO', "Trilho", "Com bandô na frente")))
    prega: medida("Tamanho da prega", 0.16, 0.12, 0.3)
    cor: prop_cor((0.42, 0.36, 0.29, 1.0), "Cor da cortina")
    cor_voil: prop_cor((0.85, 0.84, 0.81, 1.0), "Cor do voil")
    cor_metal: prop_cor((0.03, 0.03, 0.032, 1.0), "Cor do suporte")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)
    grupos = (
        ("Medidas", ("largura", "altura", "chao")),
        ("Cortina", ("folhas", "abertura", "presa", "prega", "voil", "suporte")),
    )

    @property
    def acabamento(self):
        return ("cor", *(("cor_voil",) if self.voil else ()), "cor_metal", "suavizacao")

    def gerar(self):
        chao = min(self.chao, self.altura - 0.5)
        return criar_geometria(self.largura, self.altura, chao, self.folhas, self.abertura,
                               self.presa, self.voil, self.suporte, self.prega)

    def materiais(self):
        return [
            criar_tecido_fino("Cortina", self.cor, 0.3),
            criar_tecido_fino("Voil", self.cor_voil, 0.5, 0.35),
            criar_material("Suporte", self.cor_metal, metalico=0.6, rugosidade=0.35),
        ]
