# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import juntar, tubo
from ..rotacao import afastar, girar

CUPULA, DENTRO, CABO, LAMPADA = range(4)


def ajustar_medidas(teto, altura, cupula_diam, cupula_alt):
    """Medidas corrigidas: (altura da boca, raio, altura da cúpula)."""
    altura = min(altura, teto * 0.85)
    livre = teto - altura
    return altura, min(cupula_diam / 2, livre), min(cupula_alt, livre * 0.7)


def criar_pendente(teto, altura, raio, cupula_alt, segmentos):
    """Partes de uma luminária, com a boca da cúpula na altura dada."""
    parede = min(raio, cupula_alt) * 0.025
    colar = raio * 0.16

    # Cúpula por fora, da boca até o topo.
    fora = []
    for i in range(10):
        a = pi / 2 * (1 - i / 9)
        fora.append((colar + (raio - colar) * sin(a), altura + cupula_alt * 0.9 * cos(a)))
    dentro = afastar(fora, parede)
    topo = altura + cupula_alt
    # O perfil começa no meio, por dentro, desce até a boca e volta por fora.
    centro = [(colar * 0.4, dentro[-1][1])]
    borda = [(raio - parede / 2, altura - parede * 0.4)]
    ponta = [(colar, topo - cupula_alt * 0.02), (colar * 0.8, topo), (colar * 0.3, topo)]
    perfil = centro + dentro[::-1] + borda + fora + ponta
    verts, faces = girar(perfil, segmentos)
    faixas_dentro = len(centro) + len(dentro)
    indices = [DENTRO if i // segmentos < faixas_dentro else CUPULA
               for i in range(len(faces) - 2)] + [DENTRO, CUPULA]
    partes = [(verts, faces, indices)]

    # Canopla no teto e cabo entre ela e a cúpula.
    canopla = min(raio * 0.4, 0.05)
    esp = min(canopla * 0.5, (teto - topo) * 0.3)
    partes.append((*girar([(canopla * 0.3, teto - esp), (canopla * 0.75, teto - esp),
                           (canopla, teto - esp * 0.6), (canopla, teto - esp * 0.1),
                           (canopla * 0.95, teto), (canopla * 0.4, teto)], segmentos), CUPULA))
    fio = min(0.003, raio * 0.04)
    z0, z1 = topo - cupula_alt * 0.03, teto - esp * 0.5
    # Os anéis perto das pontas impedem que a suavização encurte o cabo.
    alturas = (z0, z0 + fio, (z0 + z1) / 2, z1 - fio, z1)
    partes.append((*tubo([(0, 0, z) for z in alturas], [fio] * 5), CABO))

    # Lâmpada: bocal e bulbo, dentro da cúpula.
    bulbo = min(raio * 0.24, cupula_alt * 0.2)
    base = dentro[-1][1]  # teto da cúpula por dentro
    meio = base - bulbo * 2.2
    bocal = bulbo * 0.55
    partes.append((*tubo([(0, 0, z) for z in (meio + bulbo * 0.8, meio + bulbo * 1.2,
                                             base - bulbo * 0.2, base + parede * 0.5)],
                         [bocal] * 4, 12), CABO))
    angulos = [-pi / 2 + 0.15 + (pi - 0.45) * i / 8 for i in range(9)]
    partes.append((*girar([(bulbo * cos(a), meio + bulbo * sin(a)) for a in angulos], 16),
                   LAMPADA))
    return partes, meio - bulbo * 1.25


def posicoes(quantidade, espaco):
    return [(i - (quantidade - 1) / 2) * espaco for i in range(quantidade)]


class MESH_OT_objetos_pendente(ObjetoBase, bpy.types.Operator):
    """Adiciona luminárias pendentes, com o cursor 3D marcando o chão"""
    bl_idname = "mesh.objetos_pendente"
    bl_label = "Luminária pendente"

    icone = 'LIGHT_SPOT'
    metalico = 0.0
    grupos = (
        ("Posição no ambiente", ("teto", "altura", "quantidade", "espaco")),
        ("Cúpula", ("cupula_diam", "cupula_alt", "segmentos", "cor_dentro")),
        ("Luz", ("potencia", "cor_luz")),
    )

    teto: medida("Altura do teto", 2.6, 0.5, 5, "Distância do chão até o teto")
    altura: medida("Altura da cúpula ao chão", 1.5, 0.1, 4)
    quantidade: IntProperty(name="Quantidade", default=3, min=1, max=10)
    espaco: medida("Espaço entre elas", 0.5, 0.05, 2, "De centro a centro")
    cupula_diam: medida("Diâmetro", 0.28, 0.05, 1)
    cupula_alt: medida("Altura", 0.19, 0.03, 0.6)
    segmentos: IntProperty(
        name="Segmentos", description="Divisões em volta da cúpula",
        default=40, min=12, max=128)
    potencia: FloatProperty(
        name="Potência", description="Força de cada luz (0 deixa apagada)", default=40,
        min=0, soft_max=200, unit='POWER')
    cor_luz: prop_cor((1.0, 0.72, 0.42, 1.0), "Cor da luz")
    cor_dentro: prop_cor((0.85, 0.65, 0.3, 1.0), "Cor por dentro")
    cor: prop_cor((0.03, 0.035, 0.04, 1.0), "Cor por fora")

    def gerar(self):
        altura, raio, cupula_alt = ajustar_medidas(
            self.teto, self.altura, self.cupula_diam, self.cupula_alt)
        partes, _ = criar_pendente(self.teto, altura, raio, cupula_alt, self.segmentos)
        todas = [([(x + dx, y, z) for x, y, z in verts], faces, material)
                 for dx in posicoes(self.quantidade, max(self.espaco, raio * 2.1))
                 for verts, faces, material in partes]
        return juntar(todas)

    def completar(self, context, objeto):
        """Cria uma luz de verdade embaixo de cada lâmpada, presa à luminária."""
        if not self.potencia:
            return
        altura, raio, cupula_alt = ajustar_medidas(
            self.teto, self.altura, self.cupula_diam, self.cupula_alt)
        _, z = criar_pendente(self.teto, altura, raio, cupula_alt, self.segmentos)
        dados = bpy.data.lights.new("Luz do pendente", 'POINT')
        dados.energy = self.potencia
        dados.color = self.cor_luz[:3]
        dados.shadow_soft_size = raio * 0.15
        for x in posicoes(self.quantidade, max(self.espaco, raio * 2.1)):
            luz = bpy.data.objects.new("Luz do pendente", dados)
            for colecao in objeto.users_collection:
                colecao.objects.link(luz)
            luz.parent = objeto
            luz.location = (x, 0, z)

    def materiais(self):
        return [
            criar_material("Cúpula", self.cor, rugosidade=0.35),
            criar_material("Cúpula por dentro", self.cor_dentro, metalico=0.6,
                           rugosidade=0.35),
            criar_material("Cabo", (0.02, 0.02, 0.02, 1.0), rugosidade=0.6),
            criar_material("Lâmpada", self.cor_luz, emissao=8.0 if self.potencia else 0.0),
        ]
