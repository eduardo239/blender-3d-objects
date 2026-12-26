# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, radians, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem, criar_inox
from ..geometria import anel_retangular, inclinar, ligar_aneis

CORPO, PRETO, METAL, SACO = range(4)


def criar_geometria(tipo, formato, diametro, altura, abertura, saco):
    raio, h = diametro / 2, altura
    redonda = formato == 'REDONDA'
    parede = min(0.004, raio * 0.05)
    pe = 0.8 if tipo != 'PEDAL' else 1.0  # o cesto e a basculante afinam embaixo
    m = Montagem()

    def anel(r, z, onda=0.0):
        if redonda:
            return [((r + onda * sin(7 * a)) * cos(a), (r + onda * sin(7 * a)) * sin(a), z)
                    for a in (2 * pi * k / 48 for k in range(48))]
        return anel_retangular(0.0, 0.0, r + onda, r + onda, raio * 0.3, z)

    def fora(z):
        return raio * (pe + (1 - pe) * z / h)

    # Corpo oco.
    base = 0.012 if tipo == 'PEDAL' else 0.0
    if tipo == 'PEDAL':
        m.aneis([anel(raio * 0.4, 0.0), anel(raio * 0.97, 0.0), anel(raio * 1.015, 0.003),
                 anel(raio * 1.015, 0.018), anel(raio * 0.985, 0.022), anel(raio * 0.4, 0.022)],
                PRETO)
    topo = h * (0.86 if tipo != 'CESTO' else 1.0)
    alturas = [base + (topo - base) * t for t in (0.06, 0.35, 0.65, 0.94)]
    fundo = base + 0.012
    aneis = [anel(fora(base) * 0.4, base), anel(fora(base) - 0.004, base),
             anel(fora(base), base + 0.004), *(anel(fora(z), z) for z in alturas)]
    if tipo == 'CESTO':
        aneis += [anel(fora(topo) + 0.001, topo - 0.007), anel(fora(topo) + 0.004, topo - 0.004),
                  anel(fora(topo) + 0.003, topo)]
    else:
        aneis += [anel(fora(topo), topo)]
    aneis += [anel(fora(topo) - parede, topo),
              *(anel(fora(z) - parede, z) for z in reversed(alturas) if z > fundo + 0.004),
              anel(fora(fundo) - parede * 1.5, fundo + 0.002), anel(fora(fundo) * 0.4, fundo)]
    m.aneis(aneis, CORPO)

    if saco:
        # Saco: forra por dentro e dobra por cima da borda.
        g, f = 0.0018, 0.0015
        barra = topo - min(0.05, h * 0.16)
        por_fora = 0.0055 if tipo == 'CESTO' else 0.001
        onda = min(0.002, raio * 0.015)
        dentro = [z for z in alturas if z > fundo + 0.01]
        pele = [(fora(fundo) * 0.35, fundo + f, 0.0),
                (fora(fundo) - parede * 2 - f, fundo + f + 0.003, 0.0),
                *((fora(z) - parede - f - onda * 0.6, z, onda * 0.5) for z in dentro),
                (fora(topo) - parede - f, topo, 0.0),
                (fora(topo) - parede - f * 0.5, topo + f, 0.0),
                (fora(topo) + por_fora, topo + f, 0.0),
                (fora(topo) + por_fora + 0.001, topo - 0.006, 0.0),
                (fora(barra) + por_fora + 0.002 + onda, barra, onda)]
        volta = [(fora(barra) + por_fora + 0.002 + onda + g, barra, onda),
                 (fora(topo) + por_fora + 0.001 + g, topo - 0.006, 0.0),
                 (fora(topo) + por_fora + g, topo + f + g, 0.0),
                 (fora(topo) - parede - f - g * 0.7, topo + f + g, 0.0),
                 (fora(topo) - parede - f - g, topo, 0.0),
                 *((fora(z) - parede - f - g - onda * 0.6, z, onda * 0.5)
                   for z in reversed(dentro)),
                 (fora(fundo) - parede * 2 - f - g, fundo + f + 0.003 + g, 0.0),
                 (fora(fundo) * 0.35, fundo + f + g, 0.0)]
        m.aneis([anel(*p) for p in pele + volta], SACO)

    if tipo == 'PEDAL':
        # Aro preto, tampa abaulada e pedal.
        partes = Montagem()
        r = raio * 1.012
        alto = h - topo
        partes.aneis([anel(r * 0.4, topo + 0.006), anel(r * 0.985, topo + 0.006),
                      anel(r, topo + 0.009), anel(r, topo + 0.006 + alto * 0.35),
                      anel(r * 0.96, topo + 0.006 + alto * 0.55),
                      anel(r * 0.8, topo + 0.004 + alto * 0.8), anel(r * 0.5, h - 0.001),
                      anel(r * 0.2, h)], CORPO)
        for verts, faces, material in partes.partes:
            m.partes.append((inclinar(verts, abertura, r, topo + 0.006), faces, material))
        w = raio * 0.3
        m.caixa((-w, raio * 0.97, topo - 0.03), (w, raio + 0.016, topo + 0.009), PRETO, 0.003)
        m.caixa((-raio * 0.2, -raio - 0.035, 0.005), (raio * 0.2, -raio * 0.8, 0.013), METAL,
                0.002)
        m.caixa((-raio * 0.24, -raio - 0.04, 0.0125), (raio * 0.24, -raio - 0.012, 0.018), PRETO,
                0.002)
    elif tipo == 'BASCULANTE':
        # Tampa com a boca aberta e a aba que balança no meio dela.
        r, alto = fora(topo) + 0.004, h - topo
        rb = raio * 0.7
        aneis = [anel(r - 0.002, topo - 0.014), anel(r, topo - 0.012), anel(r, topo + 0.004),
                 anel(r - 0.004, topo + alto * 0.25),
                 anel((r + rb) / 2 + 0.004, topo + alto * 0.75),
                 anel(rb + 0.008, h - 0.001), anel(rb, h - 0.002), anel(rb, h - 0.007),
                 anel((r + rb) / 2 - 0.002, topo + alto * 0.75 - 0.008),
                 anel(r - 0.0045 - 0.002, topo + 0.003), anel(r - 0.0035, topo - 0.012)]
        m.partes.append((*ligar_aneis(aneis, True), PRETO))
        rf = rb - 0.004
        aba = Montagem()
        aba.aneis([anel(rf * 0.4, h - 0.009), anel(rf - 0.001, h - 0.009), anel(rf, h - 0.007),
                   anel(rf - 0.001, h - 0.003), anel(rf * 0.7, h + 0.001),
                   anel(rf * 0.3, h + 0.002)], CORPO)
        for verts, faces, material in aba.partes:
            m.partes.append((inclinar(verts, -min(abertura, radians(75)), 0.0, h - 0.005), faces,
                             material))
    return m.terminar()


class MESH_OT_objetos_lixeira(ObjetoBase, bpy.types.Operator):
    """Adiciona uma lixeira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_lixeira"
    bl_label = "Lixeira"

    icone = 'TRASH'

    tipo: EnumProperty(name="Tipo", items=(
        ('PEDAL', "Com pedal", "Tampa que abre com o pé"),
        ('BASCULANTE', "Basculante", "Tampa que balança no meio"),
        ('CESTO', "Cesto aberto", "Sem tampa")))
    formato: EnumProperty(name="Formato", items=(
        ('REDONDA', "Redonda", ""), ('QUADRADA', "Quadrada", "")))
    diametro: medida("Largura", 0.21, 0.1, 0.45)
    altura: medida("Altura", 0.29, 0.15, 0.8)
    abertura: FloatProperty(name="Abertura da tampa", default=0.0, min=0.0, max=radians(85),
                            subtype='ANGLE')
    saco: BoolProperty(name="Saco de lixo", default=False)
    inox: BoolProperty(name="Inox", description="Desligado, é de plástico colorido", default=True)
    cor: prop_cor((0.12, 0.2, 0.19, 1.0), "Cor do plástico")
    cor_saco: prop_cor((0.7, 0.7, 0.7, 1.0), "Cor do saco")

    @property
    def grupos(self):
        return (("Lixeira", ("tipo", "formato", "diametro", "altura")),
                ("Partes", (*(("abertura",) if self.tipo != 'CESTO' else ()), "saco")))

    @property
    def acabamento(self):
        return ("inox", *(() if self.inox else ("cor",)),
                *(("cor_saco",) if self.saco else ()), "suavizacao")

    def gerar(self):
        return criar_geometria(self.tipo, self.formato, self.diametro, self.altura, self.abertura,
                               self.saco)

    def materiais(self):
        return [
            criar_inox("Inox escovado", (0.55, 0.55, 0.56, 1.0)) if self.inox
            else criar_material("Plástico", self.cor, rugosidade=0.35),
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.45),
            criar_material("Metal", (0.62, 0.62, 0.62, 1.0), metalico=1.0, rugosidade=0.22),
            criar_material("Saco", self.cor_saco, rugosidade=0.3),
        ]
