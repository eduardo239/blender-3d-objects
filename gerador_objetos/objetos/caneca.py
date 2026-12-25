# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import IntProperty

from ..alca import girar_com_alca
from ..base import ObjetoBase, medida, prop_cor

FOLGA = 0.001  # distância mínima entre anéis vizinhos da parede (1 mm)


def limitar(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))


def ajustar_medidas(altura, raio, parede, alca_altura, alca_prof, alca_larg, alca_esp):
    """Devolve as medidas corrigidas para que a caneca sempre possa ser montada."""
    parede = min(parede, raio * 0.4, altura * 0.2)
    curva = min(0.006, raio * 0.25, altura * 0.1)  # arredondamento da base

    # Trecho reto da parede, onde a alça pode ser presa.
    z_min = curva + FOLGA
    z_max = altura - parede / 2 - FOLGA
    livre = z_max - z_min

    alca_esp = min(alca_esp, livre * 0.3)
    alca_larg = min(alca_larg, raio)
    # alca_altura é a medida externa, de ponta a ponta.
    alca_altura = limitar(alca_altura, alca_esp * 3.2, livre)
    alca_prof = limitar(alca_prof, alca_esp * 2.2, alca_altura * 1.2)

    centro = limitar(altura / 2, z_min + alca_altura / 2, z_max - alca_altura / 2)
    return parede, curva, centro, alca_altura, alca_prof, alca_larg, alca_esp


def criar_geometria(altura, raio, parede, alca_altura, alca_prof, alca_larg,
                    alca_esp, segmentos):
    """Monta a caneca como uma malha única e fechada: (vértices, faces)."""
    parede, curva, centro, alca_altura, alca_prof, alca_larg, alca_esp = ajustar_medidas(
        altura, raio, parede, alca_altura, alca_prof, alca_larg, alca_esp)

    meia_esp = alca_esp / 2
    z_baixo = centro - alca_altura / 2 + meia_esp
    z_alto = centro + alca_altura / 2 - meia_esp

    # Perfil (raio, z) que gira em torno do eixo Z, da base externa ao fundo interno.
    perfil = [((raio - curva) * 0.6, 0.0)]
    for i in range(5):
        a = i / 4 * pi / 2
        perfil.append((raio - curva + curva * sin(a), curva - curva * cos(a)))

    linha_baixo = len(perfil)
    perfil += [(raio, z_baixo - meia_esp), (raio, z_baixo), (raio, z_baixo + meia_esp)]
    vao = (z_alto - meia_esp) - (z_baixo + meia_esp)
    for i in range(1, 4):
        perfil.append((raio, z_baixo + meia_esp + vao * i / 4))
    linha_alto = len(perfil)
    perfil += [(raio, z_alto - meia_esp), (raio, z_alto), (raio, z_alto + meia_esp)]

    borda = parede / 2
    for i in range(7):
        a = i / 6 * pi
        perfil.append((raio - borda + borda * cos(a), altura - borda + borda * sin(a)))

    raio_int = raio - parede
    curva_int = min(curva, raio_int * 0.5)
    for i in range(5):
        a = i / 4 * pi / 2
        perfil.append((raio_int - curva_int + curva_int * cos(a),
                       parede + curva_int - curva_int * sin(a)))
    perfil.append(((raio_int - curva_int) * 0.6, parede))

    return girar_com_alca(perfil, linha_baixo, linha_alto, alca_prof, alca_larg,
                          alca_esp, segmentos)


class MESH_OT_objetos_caneca(ObjetoBase, bpy.types.Operator):
    """Adiciona uma caneca na posição do cursor 3D"""
    bl_idname = "mesh.objetos_caneca"
    bl_label = "Caneca"

    icone = 'MESH_CYLINDER'
    grupos = (
        ("Corpo", ("altura", "raio", "parede", "segmentos")),
        ("Alça", ("alca_altura", "alca_prof", "alca_larg", "alca_esp")),
    )

    altura: medida("Altura", 0.095, 0.02, 0.3)
    raio: medida("Raio", 0.041, 0.01, 0.15)
    parede: medida("Espessura da parede", 0.004, 0.001, 0.02)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta da caneca",
        default=40, min=12, max=128)
    alca_altura: medida("Altura da alça", 0.068, 0.01, 0.25)
    alca_prof: medida("Profundidade da alça", 0.034, 0.005, 0.1,
                      "Quanto a alça se afasta da parede")
    alca_larg: medida("Largura da alça", 0.013, 0.002, 0.04)
    alca_esp: medida("Espessura da alça", 0.009, 0.002, 0.03)
    cor: prop_cor((0.8, 0.12, 0.08, 1.0))

    def gerar(self):
        return criar_geometria(
            self.altura, self.raio, self.parede, self.alca_altura, self.alca_prof,
            self.alca_larg, self.alca_esp, self.segmentos)
