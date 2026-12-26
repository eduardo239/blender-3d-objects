# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..pecas import chapa_em_pe, moldura, quinas
from ..rotacao import girar_anel

ARO, FUNDO, MARCA, SEGUNDO, VIDRO = range(5)


def criar_geometria(formato, diametro, centro, marcas, horas, minutos, segundos, vidro):
    m = Montagem()
    r = diametro / 2
    aro, d = r * 0.07, max(0.02, r * 0.18)
    if formato == 'REDONDO':
        b = aro * 0.3
        contorno = [(r - aro, 0.0), (r - b, 0.0), (r, b), (r, d - b), (r - b, d), (r - aro + b, d),
                    (r - aro, d - b)]
        verts, faces = girar_anel(contorno, 64)
        m.partes.append(([(x, -h, centro + z) for x, z, h in verts], faces, ARO))
        m.disco([(r * 0.3, 0.001), (r - aro * 0.6, 0.001), (r - aro * 0.6, d * 0.4),
                 (r * 0.6, d * 0.4), (r * 0.3, d * 0.4)], 0.0, 0.0, centro, FUNDO, True, 64)
    else:
        def quadrado(q):
            return quinas([(-q, centro - q), (q, centro - q), (q, centro + q), (-q, centro + q)],
                          r * 0.05)

        moldura(m, quadrado(r), quadrado(r - aro), -d, 0.0, ARO)
        chapa_em_pe(m, quadrado(r - aro * 0.5), -d * 0.4, -0.001, FUNDO)
    y = -d * 0.4

    def girada(x0, x1, z0, z1, frente, grossura, angulo, material):
        """Barra que aponta para cima e é girada no sentido do relógio."""
        p = Montagem()
        p.caixa((x0, y - frente - grossura, z0), (x1, y - frente, z1), material,
                min(0.0012, (x1 - x0) / 4))
        verts, faces, _ = p.partes[0]
        c, s = cos(angulo), sin(angulo)
        m.partes.append(([(a * c + h * s, b, centro + h * c - a * s) for a, b, h in verts], faces,
                         material))

    fora = r - aro * 1.9
    for i in range(60 if marcas == 'MINUTOS' else 12):
        hora = marcas != 'MINUTOS' or i % 5 == 0
        n = i // 5 if marcas == 'MINUTOS' else i
        if marcas == 'QUARTOS' and n % 3:
            continue
        largo, longo = (r * 0.016, r * 0.13) if hora else (r * 0.005, r * 0.05)
        if hora and n % 3 == 0:
            largo, longo = r * 0.024, r * 0.17
        girada(-largo, largo, fora - longo, fora, -0.0006, 0.0016,
               2 * pi * i / (60 if marcas == 'MINUTOS' else 12), MARCA)
    # Ponteiros, um na frente do outro.
    minuto = 2 * pi * minutos / 60
    hora = 2 * pi * (horas % 12 + minutos / 60) / 12
    e = d * 0.05
    girada(-r * 0.03, r * 0.03, -r * 0.1, r * 0.5, e * 1.2, e, hora, MARCA)
    girada(-r * 0.02, r * 0.02, -r * 0.12, r * 0.74, e * 2.6, e, minuto, MARCA)
    if segundos >= 0:
        girada(-r * 0.0065, r * 0.0065, -r * 0.2, r * 0.8, e * 4, e * 0.7, 2 * pi * segundos / 60,
               SEGUNDO)
    p = r * 0.045
    m.disco([(p * 0.4, -0.001), (p, -0.001), (p, e * 5), (p * 0.8, e * 5.6), (p * 0.4, e * 5.6)],
            0.0, y, centro, SEGUNDO if segundos >= 0 else MARCA, True, 24)
    if vidro:
        z = d * 0.82
        if formato == 'REDONDO':
            q = r - aro * 0.8
            m.disco([(q * 0.4, z), (q * 0.99, z), (q, z + 0.0004), (q, z + 0.0012),
                     (q * 0.99, z + 0.0016),
                     (q * 0.4, z + 0.0016)], 0.0, 0.0, centro, VIDRO, True, 64)
        else:
            q = r - aro * 0.8
            m.caixa((-q, -z - 0.0016, centro - q), (q, -z, centro + q), VIDRO, 0.0004)
    return m.terminar()


class MESH_OT_objetos_relogio(ObjetoBase, bpy.types.Operator):
    """Adiciona um relógio de parede, com o cursor 3D marcando o chão junto à parede"""
    bl_idname = "mesh.objetos_relogio"
    bl_label = "Relógio de parede"

    icone = 'TIME'
    acabamento = ("cor", "cor_fundo", "cor_marcas", "cor_segundo", "suavizacao")
    grupos = (("Relógio", ("formato", "diametro", "centro", "marcas", "vidro")),
              ("Hora", ("horas", "minutos", "ponteiro", "segundos")))

    formato: EnumProperty(name="Formato", items=(
        ('REDONDO', "Redondo", ""), ('QUADRADO', "Quadrado", "")))
    diametro: medida("Tamanho", 0.32, 0.15, 0.8)
    centro: medida("Altura até o chão", 1.9, 0.3, 4)
    marcas: EnumProperty(name="Marcas", items=(
        ('HORAS', "Horas", ""), ('MINUTOS', "Horas e minutos", ""),
        ('QUARTOS', "Só 12, 3, 6 e 9", "")))
    vidro: BoolProperty(name="Vidro", default=True)
    horas: IntProperty(name="Horas", default=10, min=0, max=23)
    minutos: IntProperty(name="Minutos", default=9, min=0, max=59)
    ponteiro: BoolProperty(name="Ponteiro dos segundos", default=True)
    segundos: IntProperty(name="Segundos", default=36, min=0, max=59)
    cor: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor do aro")
    cor_fundo: prop_cor((0.82, 0.81, 0.77, 1.0), "Cor do fundo")
    cor_marcas: prop_cor((0.02, 0.02, 0.022, 1.0), "Cor dos ponteiros")
    cor_segundo: prop_cor((0.6, 0.04, 0.03, 1.0), "Cor dos segundos")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    def gerar(self):
        return criar_geometria(self.formato, self.diametro, self.centro, self.marcas, self.horas,
                               self.minutos, self.segundos if self.ponteiro else -1, self.vidro)

    def materiais(self):
        return [criar_material("Aro", self.cor, rugosidade=0.35),
                criar_material("Fundo", self.cor_fundo, rugosidade=0.7),
                criar_material("Ponteiros", self.cor_marcas, rugosidade=0.4),
                criar_material("Segundos", self.cor_segundo, rugosidade=0.4),
                criar_vidro_plano("Vidro do relógio")]
