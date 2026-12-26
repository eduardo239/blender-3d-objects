# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import placa, virar
from .torradeira import fatia_de_pao

MADEIRA, CASCA, MIOLO = 0, 1, 2


def criar_pao(m, x, y, z, tamanho):
    """Pão caseiro alongado, já cortado de um lado."""
    c, r = tamanho, tamanho * 0.23
    aneis = []
    for t, k in ((0.0, 0.3), (0.02, 0.55), (0.08, 0.8), (0.2, 0.96), (0.4, 1.0), (0.62, 1.0),
                 (0.8, 1.0), (0.82, 0.97), (0.822, 0.5)):
        aneis.append([(x - c * 0.55 + c * t, y + r * k * cos(a),
                       z + r * 0.78 * (k if t < 0.5 else 1) * max(-0.8, sin(a)) + r * 0.62)
                      for a in (2 * pi * i / 24 for i in range(24))])
    corpo = Montagem()
    corpo.aneis(aneis, CASCA)
    verts, faces, _ = corpo.partes[0]
    # A ponta cortada mostra o miolo.
    indices = [MIOLO if i == len(aneis) - 2 else CASCA for i in range(len(aneis) - 1)
               for _ in range(24)] + [CASCA, MIOLO]
    m.partes.append((verts, faces, indices))


def criar_geometria(formato, comprimento, largura, grossura, cabo, canaleta, pao):
    m = Montagem()
    mx, my = comprimento / 2, min(largura, comprimento) / 2
    e = min(grossura, my * 0.4)
    canal = min(0.005, my * 0.06)
    if formato == 'REDONDA':
        r = my
        q = min(e * 0.3, 0.004)
        perfil = [(r * 0.3, 0.0), (r - q * 2, 0.0), (r - q * 0.4, q * 0.4), (r, q * 1.4),
                  (r, e - q * 1.4), (r - q * 0.4, e - q * 0.4), (r - q * 2, e)]
        if canaleta:
            f = min(r * 0.86, r - q * 2 - canal * 2)
            perfil += [(f + canal * 1.4, e), (f + canal * 0.8, e - canal * 0.35),
                       (f, e - canal * 0.75),
                       (f - canal * 0.8, e - canal * 0.35), (f - canal * 1.4, e)]
        m.disco([*perfil, (r * 0.3, e)], 0.0, 0.0, 0.0, MADEIRA, lados=48)
        mx = my
    else:
        retangulos = [(-mx, -my, mx, my)]
        furos = []
        recuo = min(0.018, my * 0.18)
        if canaleta:
            # Este retângulo não muda o contorno, só cria as linhas da canaleta.
            retangulos.append((-mx + recuo, -my + recuo, mx - recuo, my - recuo))
        if cabo:
            c, w = min(0.13, mx * 0.9), min(0.024, my * 0.4)
            f = w * 0.5
            retangulos.append((mx - w, -w, mx + c, w))
            furos.append((mx + c - w * 1.5 - f, -f, mx + c - w * 1.5 + f, f))
        verts, faces = placa(retangulos, furos, 0.0, e, canal)
        if canaleta:
            fundo = min(canal * 0.8, e * 0.4)
            ax, ay = mx - recuo, my - recuo
            verts = [(x, y, z - fundo) if z == e and abs(max(abs(x) - ax, abs(y) - ay)) < 1e-6
                     else (x, y, z) for x, y, z in verts]
        m.partes.append((verts, faces, MADEIRA))
    if pao:
        lado = min(mx * 1.1, my * 1.7, 0.26)
        criar_pao(m, -mx * 0.08, my * 0.18, e - lado * 0.0045, lado)
        # Fatias deitadas na frente, uma apoiada na outra.
        t = lado * 0.4
        for i in range(2):
            f = Montagem()
            fatia_de_pao(f, 0.0, 0.0, -t / 2, t, t, t * 0.13)
            verts, faces, mats = f.partes[0]
            mats = [MIOLO if k == 5 else CASCA for k in mats]
            deitada = [(a, c, -b + t * 0.065) for a, b, c in verts]
            m.partes.append((virar(deitada, 0.5 + 0.7 * i, mx * 0.42 - t * 0.35 * i,
                                   -my * 0.4 + t * 0.08 * i), faces, mats))
            m.partes[-1] = ([(a, b, c + e + i * t * 0.13) for a, b, c in m.partes[-1][0]], faces,
                            mats)
    return m.terminar()


class MESH_OT_objetos_tabua(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma tábua de corte na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tabua"
    bl_label = "Tábua de corte"

    icone = 'MESH_PLANE'
    veios = 'XXX'

    formato: EnumProperty(name="Formato", items=(
        ('RETANGULAR', "Retangular", ""), ('REDONDA', "Redonda", "")))
    comprimento: medida("Comprimento", 0.36, 0.15, 0.6, "Sem contar o cabo")
    largura: medida("Largura", 0.24, 0.1, 0.4)
    grossura: medida("Espessura", 0.02, 0.008, 0.05)
    cabo: BoolProperty(name="Cabo com furo", default=True)
    canaleta: BoolProperty(name="Canaleta", description="Sulco que segura os líquidos",
                           default=True)
    pao: BoolProperty(name="Pão", default=False)
    cor: prop_cor((0.42, 0.21, 0.09, 1.0))

    @property
    def grupos(self):
        partes = (("comprimento", "largura", "grossura", "cabo") if self.formato == 'RETANGULAR'
                  else ("largura", "grossura"))
        return (("Tábua", ("formato", *partes, "canaleta", "pao")),)

    def gerar(self):
        return criar_geometria(self.formato, max(self.comprimento, self.largura), self.largura,
                               self.grossura, self.cabo, self.canaleta, self.pao)

    def materiais(self):
        return [self.materiais_de_madeira()[0],
                criar_material("Casca do pão", (0.36, 0.14, 0.035, 1.0), rugosidade=0.7),
                criar_material("Miolo", (0.7, 0.5, 0.26, 1.0), rugosidade=0.9)]
