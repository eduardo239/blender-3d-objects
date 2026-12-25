# SPDX-License-Identifier: GPL-3.0-or-later
from math import atan2, exp, hypot, pi

import bpy
from bpy.props import FloatProperty, IntProperty

from ..alca import girar_com_alca
from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import curva, juntar
from ..rotacao import girar, perfil_recipiente

VIDRO, AGUA = range(2)


def puxar_bico(verts, altura, bico):
    """Puxa para fora a borda do lado -X, oposto à alça."""
    inicio = altura * 0.75
    resultado = []
    for x, y, z in verts:
        if z > inicio and x < 0:
            lado = atan2(y, -x)  # 0 no meio do bico
            forca = bico * ((z - inicio) / (altura - inicio)) ** 2 * exp(-(lado / 0.38) ** 2)
            escala = 1 + forca / hypot(x, y)
            x, y, z = x * escala, y * escala, z + forca * 0.25
        resultado.append((x, y, z))
    return resultado


def criar_geometria(altura, bojo_diam, boca_diam, parede, bico, alca_altura, alca_prof,
                    alca_larg, alca_esp, agua, segmentos):
    bojo = min(bojo_diam / 2, altura * 0.4)
    boca = max(bojo * 0.65, min(boca_diam / 2, bojo * 1.1))
    gargalo = min(boca, bojo) * 0.88
    base = bojo * 0.8
    menor = min(gargalo, base)
    bico = min(bico, boca * 0.5)
    # Um bico grande torce a parede, por isso pede vidro mais grosso.
    parede = min(max(parede, bico * 0.1), menor * 0.12, altura * 0.04)
    fundo = parede * 2
    canto = min(menor * 0.15, altura * 0.05)

    contorno = [(0, base), (altura * 0.33, bojo), (altura * 0.8, gargalo), (altura, boca)]

    def raio(z):
        return curva(contorno, z)

    # A alça é presa entre a parte de baixo do corpo e a borda.
    z_min, z_max = canto + altura * 0.04, altura * 0.94
    livre = z_max - z_min
    alca_esp = min(alca_esp, livre * 0.2, bojo * 0.4)
    alca_larg = min(alca_larg, menor)
    alca_altura = max(alca_esp * 3.2, min(alca_altura, livre))
    meia_esp = alca_esp / 2
    z_alto = z_max - meia_esp
    z_baixo = z_max - alca_altura + meia_esp

    # A alça precisa passar por fora da barriga do corpo.
    r_alto, r_baixo = raio(z_alto), raio(z_baixo)
    barriga = max(raio(z_baixo + (z_alto - z_baixo) * i / 10)
                  - (r_baixo + (r_alto - r_baixo) * i / 10) for i in range(11))
    alca_prof = max(alca_esp * 2.2 + barriga * 1.3, min(alca_prof, alca_altura * 1.2))

    baixo = [z_baixo - meia_esp, z_baixo, z_baixo + meia_esp]
    alto = [z_alto - meia_esp, z_alto, z_alto + meia_esp]
    antes = [canto + (baixo[0] - canto) * i / 5 for i in range(1, 5)]
    if baixo[0] - canto < altura * 0.1:
        antes = []
    entre = [baixo[2] + (alto[0] - baixo[2]) * i / 7 for i in range(1, 7)]
    perfil = perfil_recipiente(raio, altura, parede, fundo, canto,
                               antes + baixo + entre + alto)
    linha_baixo = 5 + len(antes)  # 5 linhas formam a base
    linha_alto = linha_baixo + 3 + len(entre)
    verts, faces = girar_com_alca(perfil, linha_baixo, linha_alto, alca_prof, alca_larg,
                                  alca_esp, segmentos)
    partes = [(puxar_bico(verts, altura, bico), faces, VIDRO)]

    if agua > 0:
        # A água entra um pouco no vidro, para não sobrar um vão de ar entre os dois.
        entra = parede * 0.3
        nivel = fundo + canto + (altura * 0.74 - fundo - canto) * agua
        z0 = fundo - entra
        dentro = parede - entra
        linhas = [(raio(fundo) * 0.4, z0), (raio(fundo) - dentro - canto, z0),
                  (raio(fundo + canto * 0.3) - dentro - canto * 0.3, z0 + canto * 0.3),
                  (raio(fundo + canto) - dentro, fundo + canto - entra * 0.5)]
        for i in range(1, 9):
            z = fundo + canto + (nivel - fundo - canto) * i / 8
            linhas.append((raio(z) - dentro, z))
        linhas.append(((raio(nivel) - dentro) * 0.97, nivel))
        linhas.append(((raio(nivel) - dentro) * 0.5, nivel))
        partes.append((*girar(linhas, segmentos), AGUA))
    return juntar(partes)


class MESH_OT_objetos_jarra(ObjetoBase, bpy.types.Operator):
    """Adiciona uma jarra de água na posição do cursor 3D"""
    bl_idname = "mesh.objetos_jarra"
    bl_label = "Jarra de água"

    icone = 'MOD_FLUIDSIM'
    grupos = (
        ("Jarra", ("altura", "bojo_diam", "boca_diam", "parede", "bico", "agua",
                   "segmentos")),
        ("Alça", ("alca_altura", "alca_prof", "alca_larg", "alca_esp")),
    )

    altura: medida("Altura", 0.23, 0.05, 0.4)
    bojo_diam: medida("Diâmetro do corpo", 0.13, 0.03, 0.3)
    boca_diam: medida("Diâmetro da boca", 0.1, 0.02, 0.3)
    parede: medida("Espessura do vidro", 0.003, 0.0005, 0.01)
    bico: medida("Bico", 0.02, 0, 0.06, "Quanto o bico se projeta da borda")
    agua: FloatProperty(
        name="Água", description="Quanto a jarra está cheia (0 deixa vazia)",
        default=0.7, min=0, max=1, subtype='FACTOR')
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta da jarra",
        default=40, min=24, max=128)
    alca_altura: medida("Altura da alça", 0.145, 0.01, 0.35)
    alca_prof: medida("Profundidade da alça", 0.055, 0.005, 0.15,
                      "Quanto a alça se afasta da parede")
    alca_larg: medida("Largura da alça", 0.016, 0.002, 0.05)
    alca_esp: medida("Espessura da alça", 0.01, 0.002, 0.03)
    cor: prop_cor((1.0, 1.0, 1.0, 1.0))

    def gerar(self):
        return criar_geometria(
            self.altura, self.bojo_diam, self.boca_diam, self.parede, self.bico,
            self.alca_altura, self.alca_prof, self.alca_larg, self.alca_esp, self.agua,
            self.segmentos)

    def materiais(self):
        return [
            criar_material("Vidro da jarra", self.cor, rugosidade=0.0, transmissao=1.0),
            criar_material("Água", (0.85, 0.95, 1.0, 1.0), rugosidade=0.0,
                           transmissao=1.0, ior=1.33),
        ]
