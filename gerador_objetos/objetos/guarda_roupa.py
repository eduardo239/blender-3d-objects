# SPDX-License-Identifier: GPL-3.0-or-later
from math import radians

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import virar

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, FRENTE, METAL, ESPELHO, RODAPE = range(7)


def criar_geometria(largura, altura, profundidade, tipo, portas, gavetas, abertura, espelho):
    meio, p = largura / 2, profundidade
    esp = 0.02
    rodape = min(0.08, altura * 0.06)
    # As portas de correr ficam dentro da caixa; as de abrir, na frente dela.
    frente = -p + (0.022 if tipo == 'ABRIR' else 0.0)
    canto = 0.002
    m = Montagem()

    # Caixa.
    m.caixa((-meio + 0.01, frente + 0.04, 0.0), (meio - 0.01, -0.01, rodape + 0.002), RODAPE, canto)
    for s in (-1, 1):
        a, b = sorted((s * meio, s * (meio - esp)))
        m.caixa((a, frente, rodape), (b, 0.0, altura), MADEIRA_Z, canto)
    m.caixa((-meio + esp * 0.9, frente, rodape), (meio - esp * 0.9, 0.0, rodape + esp), MADEIRA_X,
            canto)
    m.caixa((-meio + esp * 0.9, frente, altura - esp), (meio - esp * 0.9, 0.0, altura), MADEIRA_X,
            canto)
    m.caixa((-meio + esp * 0.5, -0.012, rodape + esp * 0.5),
            (meio - esp * 0.5, -0.004, altura - esp * 0.5), MADEIRA_X, 0.001)

    # Por dentro: um vão para cada duas portas, com cabideiro ou prateleiras.
    por_vao = 2 if tipo == 'ABRIR' else 1
    vaos = -(-portas // por_vao)
    dentro0 = frente + (0.003 if tipo == 'ABRIR' else 0.075)
    z0, z1 = rodape + esp, altura - esp
    livre = 2 * (meio - esp)
    alto_gaveta = min(0.2, altura * 0.09) if gavetas else 0.0
    z_porta = z0 + gavetas * alto_gaveta
    # Cada vão tem a largura das portas dele, mesmo quando a quantidade é ímpar.
    limites = [-meio + esp + livre * min(i * por_vao, portas) / portas for i in range(vaos + 1)]
    for x in limites[1:-1]:
        m.caixa((x - esp / 2, dentro0, z0 - 0.001), (x + esp / 2, -0.008, z1 + 0.001), MADEIRA_Z,
                canto)
    for i, (a, b) in enumerate(zip(limites, limites[1:])):
        a, b = a + 0.001, b - 0.001
        prateleiras = [z1 - (z1 - z_porta) * 0.17]
        if gavetas:  # fecha o vão das gavetas por cima
            prateleiras.append(z_porta - esp / 2 + 0.004)
        if i % 2:
            prateleiras += [z_porta + (z1 - z_porta) * k for k in (0.21, 0.42, 0.63)]
        else:
            z = z1 - (z1 - z_porta) * 0.17 - 0.07
            m.haste([(a, -p * 0.48, z), ((a + b) / 2, -p * 0.48, z), (b, -p * 0.48, z)],
                    (0.0, 0.0, 1.0), 0.03, 0.018, METAL, 2)
        for z in prateleiras:
            m.caixa((a, dentro0 + 0.02, z - esp / 2), (b, -0.008, z + esp / 2), MADEIRA_X, canto)

    folga = 0.0015
    if tipo == 'ABRIR':
        # Gavetas embaixo, uma pilha por vão.
        fora = [-meio, *limites[1:-1], meio]
        for a, b in zip(fora, fora[1:]):
            for k in range(gavetas):
                base = rodape + k * (z_porta - rodape) / gavetas
                topo = rodape + (k + 1) * (z_porta - rodape) / gavetas
                m.caixa((a + folga, -p, base + folga), (b - folga, frente - 0.001, topo - folga),
                        FRENTE, canto)
                m.puxador((a + b) / 2, -p, (base + topo) / 2, min(0.16, (b - a) * 0.4), False, 0.01,
                          0.022, METAL)
        w = 2 * meio / portas
        zp = z_porta if gavetas else rodape
        for i in range(portas):
            a = -meio + w * i
            # As portas abrem aos pares; se sobrar uma, ela abre para a esquerda.
            esquerda = i % 2 == 0
            folha = Montagem()
            folha.caixa((folga, -0.021, zp + folga), (w - folga, -0.001, altura - folga), FRENTE,
                        canto)
            x = w - 0.045 if esquerda else 0.045
            h = min(0.32, (altura - zp) * 0.25)
            folha.puxador(x, -0.021, zp + (altura - zp) * 0.45, h, True, 0.011, 0.024,
                          METAL)
            if espelho and i in ((portas - 1) // 2, portas // 2):
                e = min(0.09, w * 0.2)
                folha.caixa((e, -0.0225, zp + 0.12), (w - e, -0.02, altura - 0.12), ESPELHO, 0.0005)
            for verts, faces, material in folha.partes:
                if esquerda:
                    verts = virar(verts, -abertura, a, frente)
                else:
                    verts = virar([(x - w, y, z) for x, y, z in verts], abertura, a + w, frente)
                m.partes.append((verts, faces, material))
    else:
        # Portas de correr em dois trilhos.
        sobra = 0.03
        w = (livre + sobra * (portas - 1)) / portas
        passo = w - sobra
        fator = abertura / radians(110)
        for i in range(portas):
            atras = i % 2
            y = -p + 0.004 + 0.032 * atras
            a = -meio + esp + passo * i
            if i == 0:
                a += passo * 0.92 * fator
            m.caixa((a, y, z0 + 0.004), (a + w, y + 0.024, z1 - 0.004), FRENTE, canto)
            if espelho and i in ((portas - 1) // 2, portas // 2):
                m.caixa((a + 0.03, y - 0.0015, z0 + 0.034), (a + w - 0.03, y + 0.002, z1 - 0.034),
                        ESPELHO, 0.0005)
            for x in (a + 0.012, a + w - 0.012):
                m.caixa((x - 0.011, y - 0.002, z0 + 0.004), (x + 0.011, y + 0.026, z1 - 0.004),
                        METAL, 0.002)
    return m.terminar()


class MESH_OT_objetos_guarda_roupa(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um guarda-roupa na posição do cursor 3D"""
    bl_idname = "mesh.objetos_guarda_roupa"
    bl_label = "Guarda-roupa"

    icone = 'MOD_ARRAY'
    veios = 'XYZZXXX'

    tipo: EnumProperty(name="Portas", items=(
        ('ABRIR', "De abrir", ""), ('CORRER', "De correr", "")))
    portas: IntProperty(name="Quantidade de portas", default=6, min=1, max=10)
    portas_correr: IntProperty(name="Quantidade de portas", default=2, min=2, max=4)
    gavetas: IntProperty(name="Gavetas em cada vão", default=2, min=0, max=4)
    abertura: FloatProperty(name="Abertura", default=0.0, min=0.0, max=radians(110),
                            subtype='ANGLE')
    largura: medida("Largura", 2.4, 0.6, 4)
    altura: medida("Altura", 2.3, 1.2, 2.8)
    profundidade: medida("Profundidade", 0.58, 0.35, 0.8)
    espelho: BoolProperty(name="Espelho", description="Espelho nas portas do meio", default=False)
    frentes: EnumProperty(name="Frentes", items=(
        ('COR', "Pintadas", "Portas com a cor escolhida"),
        ('MADEIRA', "Madeira", "Portas iguais à caixa")))
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_frentes: prop_cor((0.74, 0.72, 0.68, 1.0), "Cor das portas")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        portas = (("tipo", "portas", "gavetas") if self.tipo == 'ABRIR'
                  else ("tipo", "portas_correr"))
        return (("Medidas", ("largura", "altura", "profundidade")),
                ("Portas", (*portas, "abertura", "espelho")))

    @property
    def acabamento(self):
        return (*super().acabamento, "frentes",
                *(("cor_frentes",) if self.frentes == 'COR' else ()))

    def gerar(self):
        abrir = self.tipo == 'ABRIR'
        return criar_geometria(self.largura, self.altura, self.profundidade, self.tipo,
                               self.portas if abrir else self.portas_correr,
                               self.gavetas if abrir else 0, self.abertura, self.espelho)

    def materiais(self):
        madeiras = self.materiais_de_madeira()
        frente = (madeiras[MADEIRA_Z] if self.frentes == 'MADEIRA'
                  else criar_material("Portas", self.cor_frentes, rugosidade=0.4))
        return [
            *madeiras, frente,
            criar_material("Puxador", (0.45, 0.45, 0.45, 1.0), metalico=1.0, rugosidade=0.3),
            criar_material("Espelho", (0.9, 0.9, 0.9, 1.0), metalico=1.0, rugosidade=0.01),
            criar_material("Rodapé", (0.04, 0.04, 0.04, 1.0), rugosidade=0.6),
        ]
