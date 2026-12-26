# SPDX-License-Identifier: GPL-3.0-or-later
from math import radians

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import medida
from ..eletro import Montagem
from ..geometria import virar
from ..moveis import (
    ESPESSURA, FRENTE, MADEIRA_X, MADEIRA_Y, MADEIRA_Z, METAL, MovelDeGavetas, criar_gaveteiro,
    criar_pes, pe_palito)


def criar_armario(m, x0, x1, p, z0, z1, esquerda, angulo, ripado, puxador):
    """Vão com uma prateleira e uma porta que abre para fora do móvel."""
    e = ESPESSURA
    frente = -p + 0.02
    for a in (x0, x1 - e):
        m.caixa((a, frente, z0), (a + e, 0.0, z1), MADEIRA_Z, 0.002)
    for z in (z0, z1 - e):
        m.caixa((x0 + e * 0.9, frente, z), (x1 - e * 0.9, 0.0, z + e), MADEIRA_X, 0.002)
    m.caixa((x0 + e * 0.5, -0.012, z0 + e * 0.5), (x1 - e * 0.5, -0.004, z1 - e * 0.5), MADEIRA_X,
            0.001)
    zm = (z0 + z1) / 2
    m.caixa((x0 + e * 0.9, frente + 0.03, zm - e / 2), (x1 - e * 0.9, -0.005, zm + e / 2),
            MADEIRA_X, 0.002)
    w = x1 - x0
    folha = Montagem()
    f = 0.0015
    folha.caixa((f, -0.02, z0 + f), (w - f, -0.001, z1 - f), FRENTE, 0.002)
    if ripado:
        n = max(4, round(w / 0.032))
        passo = (w - 2 * f) / n
        for i in range(n):
            x = f + passo * (i + 0.5)
            folha.caixa((x - passo * 0.32, -0.03, z0 + f + 0.001),
                        (x + passo * 0.32, -0.018, z1 - f - 0.001), FRENTE, 0.003)
    elif puxador != 'CAVA':
        x = w - 0.04 if esquerda else 0.04
        if puxador == 'BARRA':
            folha.puxador(x, -0.02, zm + (z1 - z0) * 0.12, (z1 - z0) * 0.32, True, 0.01, 0.022,
                          METAL)
        else:
            r = 0.013
            folha.disco([(r * 0.3, -0.002), (r * 0.5, -0.002), (r * 0.45, r * 0.7),
                         (r * 0.95, r * 1.1), (r, r * 1.5), (r * 0.8, r * 1.8),
                         (r * 0.3, r * 1.9)], x, -0.02, zm + (z1 - z0) * 0.12, METAL, True, 16)
    for verts, faces, material in folha.partes:
        if esquerda:
            verts = virar(verts, -angulo, x0, frente)
        else:
            verts = virar([(x - w, y, z) for x, y, z in verts], angulo, x1, frente)
        m.partes.append((verts, faces, material))


def criar_geometria(tipo, largura, altura, profundidade, gavetas, portas, puxador, abertura,
                    angulo, apoio):
    meio, p = largura / 2, profundidade
    tampo = 0.025
    m = Montagem()
    m.caixa((-meio, -p, altura - tampo), (meio, 0.0, altura), MADEIRA_X, 0.004)
    dentro, pp = meio - 0.008, p - 0.008
    topo = altura - tampo + 0.001
    if tipo == 'CONSOLE':
        # Mesa estreita e alta, com gavetas rasas e uma prateleira embaixo.
        alto = min(0.13, altura * 0.2)
        z0 = topo - alto
        criar_gaveteiro(m, -dentro, dentro, pp, z0, topo, 1, gavetas, puxador, abertura)
        t = 0.034
        zp = altura * 0.18
        for s in (-1, 1):
            for y in (-pp + 0.02, -t - 0.002):
                a, b = sorted((s * dentro, s * (dentro - t)))
                m.caixa((a, y, 0.0), (b, y + t, z0 + 0.002), MADEIRA_Z, 0.004)
            a, b = sorted((s * (dentro - 0.004), s * (dentro - t + 0.004)))
            m.caixa((a, -pp + 0.03, zp), (b, -t * 0.7, zp + 0.03), MADEIRA_Y, 0.003)
        m.caixa((-dentro + t * 0.6, -pp + 0.03, zp + 0.006), (dentro - t * 0.6, -0.012, zp + 0.024),
                MADEIRA_X, 0.003)
        return m.terminar()

    z0 = min(0.17, altura * 0.25) if apoio == 'PALITO' else 0.06
    lado = 2 * dentro * 0.34
    ripado = portas == 'RIPADA'
    criar_armario(m, -dentro, -dentro + lado, pp, z0, topo, True, angulo, ripado, puxador)
    criar_armario(m, dentro - lado, dentro, pp, z0, topo, False, angulo, ripado, puxador)
    criar_gaveteiro(m, -dentro + lado, dentro - lado, pp, z0, topo, gavetas, 1, puxador, abertura)
    criar_pes(m, apoio, -dentro, dentro, pp, z0)
    if apoio == 'PALITO' and largura > 1.3:
        for y in (-pp + 0.06, -0.06):
            pe_palito(m, 0.0, y, 0.0, z0 + 0.002, 0.019)
    return m.terminar()


class MESH_OT_objetos_aparador(MovelDeGavetas, bpy.types.Operator):
    """Adiciona um aparador na posição do cursor 3D"""
    bl_idname = "mesh.objetos_aparador"
    bl_label = "Aparador"

    icone = 'SNAP_FACE'

    tipo: EnumProperty(name="Tipo", items=(
        ('BUFFET', "Buffet", "Portas nos lados e gavetas no meio"),
        ('CONSOLE', "Console", "Mesa estreita com gavetas rasas")))
    largura: medida("Largura", 1.5, 0.8, 2.2)
    altura: medida("Altura", 0.8, 0.6, 1.1)
    profundidade: medida("Profundidade", 0.4, 0.25, 0.55)
    gavetas: IntProperty(name="Gavetas", default=3, min=1, max=5)
    portas: EnumProperty(name="Portas", items=(
        ('RIPADA', "Ripadas", "Com ripas na vertical"), ('LISA', "Lisas", "")))
    angulo: FloatProperty(name="Portas abertas", default=0.0, min=0.0, max=radians(110),
                          subtype='ANGLE')
    apoio: EnumProperty(name="Apoio", items=(
        ('PALITO', "Pés palito", ""), ('RODAPE', "Rodapé", "")))

    @property
    def grupos(self):
        buffet = ("portas", "angulo", "apoio") if self.tipo == 'BUFFET' else ()
        return (("Medidas", ("tipo", "largura", "altura", "profundidade")),
                ("Partes", ("gavetas", "puxador", "abertura", *buffet)))

    def gerar(self):
        return criar_geometria(self.tipo, self.largura, self.altura, self.profundidade,
                               self.gavetas, self.portas, self.puxador, self.abertura, self.angulo,
                               self.apoio)
