# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty

from ..base import ObjetoBase, criar_material, criar_tecido, medida, prop_cor
from ..cozinha import rosca
from ..eletro import Montagem
from ..pecas import corda, pano, sobre_barra
from ..rotacao import girar, perfil_recipiente

CESTO, ROUPA, ROUPA_2, METAL = range(4)


def criar_geometria(tipo, diametro, altura, tampa, roupas):
    m = Montagem()
    r, h = diametro / 2, altura
    parede = 0.007 if tipo == 'VIME' else 0.004
    vime = tipo == 'VIME'

    def raio(z):
        return r * (0.84 + 0.16 * z / h)

    # No vime, cada fileira passa por fora de um fio e por dentro do seguinte.
    fileiras = max(6, min(34, round(h / 0.018))) if vime else 7
    canto = r * 0.1
    alturas = [canto + (h - parede - canto) * (i + 1) / (fileiras + 1) for i in range(fileiras)]
    lados = 64
    perfil = perfil_recipiente(raio, h, parede, parede * 1.3, canto, alturas)
    verts, faces = girar(perfil, lados)
    if vime:
        linha = {z: i for i, z in enumerate(alturas)}
        soltos = []
        for k, (x, y, z) in enumerate(verts):
            if z in linha:
                sinal = 1 if (k % lados // 2 + linha[z]) % 2 else -1
                e = 1 + sinal * 0.0035 / r
                x, y = x * e, y * e
            soltos.append((x, y, z))
        verts = soltos
    m.partes.append((verts, faces, CESTO))
    if vime:
        rosca(m, r - parede / 2, 0.009, 0.0, 0.0, h, CESTO, 64)
        rosca(m, raio(0) - canto * 0.1, 0.008, 0.0, 0.0, 0.009, CESTO, 64)
    else:
        rosca(m, r - parede / 2, 0.005, 0.0, 0.0, h, METAL, 48)
    # Alças dos dois lados.
    z = h * 0.8
    for s in (-1, 1):
        x = s * (raio(z) - 0.002)
        w = min(0.06, r * 0.4)
        fora = x + s * 0.03
        corda(m, [(x - s * w * w / r * 0.5, -w, z), (fora - s * 0.006, -w * 0.9, z + 0.006),
                  (fora, -w * 0.45, z + 0.012), (fora, w * 0.45, z + 0.012),
                  (fora - s * 0.006, w * 0.9, z + 0.006), (x - s * w * w / r * 0.5, w, z)], 0.007,
              CESTO, 10)
    if roupas:
        # Monte de roupa: uma almofada redonda e amassada, com uma peça pendurada na beira.
        cheio = h * (0.7 if tampa else 0.94)
        ri = raio(cheio) - parede - 0.006
        m.disco([(ri * 0.4, cheio - 0.06), (ri * 0.9, cheio - 0.06), (ri, cheio - 0.045),
                 (ri, cheio - 0.02), (ri * 0.94, cheio), (ri * 0.8, cheio + 0.025),
                 (ri * 0.62, cheio + 0.042), (ri * 0.44, cheio + 0.055), (ri * 0.27, cheio + 0.06),
                 (ri * 0.1, cheio + 0.062)], 0.0, 0.0, 0.0, ROUPA, lados=40)
        verts, faces, material = m.partes[-1]
        amassado = []
        for x, y, z in verts:
            if z > cheio - 0.001:
                u, v = x / r * 7, y / r * 7
                k = 1 - (x * x + y * y) / (ri * ri)
                dobra = sin(u + 1.3 * sin(v)) * cos(1.2 * v + 0.5 * u)
                z += 0.045 * max(0.0, k) ** 0.5 * dobra
            amassado.append((x, y, z))
        m.partes[-1] = (amassado, faces, material)
        if not tampa:
            w = min(0.13, r * 0.6)
            caminho = sobre_barra(0.0, h, 0.0125 if vime else 0.01, h * 0.42, 0.03)[:-1]
            pano(m, -w - 0.03, w - 0.03, caminho, 0.004, ROUPA_2, 0.005, semente=0.4)
            # O pano acompanha a curva da beira.
            verts, faces, material = m.partes[-1]
            rb = r - parede / 2
            m.partes[-1] = ([((rb - y) * sin(x / rb), -(rb - y) * cos(x / rb), z)
                             for x, y, z in verts], faces, material)
    if tampa:
        t = r + 0.008
        z = h + (0.009 if vime else 0.005)
        m.disco([(t * 0.4, z), (t * 0.97, z), (t, z + 0.004), (t, z + 0.012), (t * 0.96, z + 0.017),
                 (t * 0.7, z + 0.026), (t * 0.4, z + 0.03)], 0.0, 0.0, 0.0, CESTO, lados=64)
        corda(m, [(-0.045, 0.0, z + 0.026), (-0.04, 0.0, z + 0.048), (-0.018, 0.0, z + 0.058),
                  (0.018, 0.0, z + 0.058), (0.04, 0.0, z + 0.048), (0.045, 0.0, z + 0.026)], 0.006,
              CESTO if vime else METAL, 10)
    return m.terminar()


class MESH_OT_objetos_cesto_roupa(ObjetoBase, bpy.types.Operator):
    """Adiciona um cesto de roupa na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cesto_roupa"
    bl_label = "Cesto de roupa"

    icone = 'MOD_LATTICE'
    grupos = (("Cesto", ("tipo", "diametro", "altura", "tampa", "roupas")),)
    acabamento = ("cor", "cor_roupa", "cor_roupa_2", "suavizacao")

    tipo: EnumProperty(name="Tipo", items=(('VIME', "Vime", ""), ('TECIDO', "Tecido", "")))
    diametro: medida("Diâmetro", 0.4, 0.25, 0.6)
    altura: medida("Altura", 0.52, 0.25, 0.75)
    tampa: BoolProperty(name="Tampa", default=False)
    roupas: BoolProperty(name="Roupas", default=True)
    cor: prop_cor((0.46, 0.28, 0.13, 1.0), "Cor do cesto")
    cor_roupa: prop_cor((0.6, 0.6, 0.6, 1.0), "Cor das roupas")
    cor_roupa_2: prop_cor((0.1, 0.18, 0.32, 1.0), "Cor da peça pendurada")

    def gerar(self):
        return criar_geometria(self.tipo, self.diametro, self.altura, self.tampa, self.roupas)

    def materiais(self):
        cesto = (criar_material("Vime", self.cor, rugosidade=0.6) if self.tipo == 'VIME'
                 else criar_tecido("Tecido do cesto", self.cor, 350.0))
        return [cesto, criar_tecido("Roupa", self.cor_roupa, 700.0),
                criar_tecido("Roupa pendurada", self.cor_roupa_2, 700.0),
                criar_material("Metal", (0.6, 0.6, 0.6, 1.0), metalico=1.0, rugosidade=0.25)]
