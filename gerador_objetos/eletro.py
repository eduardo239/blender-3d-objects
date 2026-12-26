# SPDX-License-Identifier: GPL-3.0-or-later
"""O que os eletrodomésticos têm em comum: materiais e montagem por peças.

Todos têm a frente virada para -Y e o fundo em y = 0, como o gabinete de cozinha."""

from bpy.props import BoolProperty, EnumProperty, IntProperty

from .base import ObjetoBase, criar_material, prop_cor
from .geometria import (
    almofada, caixa, haste, juntar, ligar_aneis, placa, placa_em_pe, suavizar_caminho)
from .rotacao import girar

CORPO, PRETO, VIDRO, METAL, LUZ = range(5)


def criar_inox(nome, cor, vertical=False):
    """Inox escovado feito só com nós, sem imagem, com riscos horizontais ou verticais."""
    material = criar_material(nome, cor, metalico=1.0, rugosidade=0.32)
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')
    x, y = principal.location

    def novo(tipo, dx, dy, operacao=None):
        no = nos.new(tipo)
        no.location = (x + dx, y + dy)
        if operacao:
            no.operation = operacao
        return no

    # Os riscos são um ruído esticado: varia pouco ao longo do risco e muito de um risco
    # para outro. Nas faces deitadas (tampos) eles acompanham X.
    longo, fino = 4.0, 700.0
    em_pe = (fino, fino, longo) if vertical else (longo, longo, fino)
    deitada = (longo, fino, longo)
    coordenadas = novo('ShaderNodeTexCoord', -1700, 0)
    normal = novo('ShaderNodeSeparateXYZ', -1500, -250)
    modulo = novo('ShaderNodeMath', -1300, -250, 'ABSOLUTE')
    virada = novo('ShaderNodeMath', -1100, -250, 'GREATER_THAN')
    virada.inputs[1].default_value = 0.9
    troca = novo('ShaderNodeVectorMath', -900, -250, 'SCALE')
    troca.inputs[0].default_value = [b - a for a, b in zip(em_pe, deitada)]
    escala = novo('ShaderNodeVectorMath', -700, -250, 'ADD')
    escala.inputs[1].default_value = em_pe
    esticar = novo('ShaderNodeVectorMath', -700, 0, 'MULTIPLY')
    ruido = novo('ShaderNodeTexNoise', -500, 0)
    ruido.inputs["Scale"].default_value = 1.0
    ruido.inputs["Detail"].default_value = 3.0
    ligar(coordenadas.outputs["Normal"], normal.inputs[0])
    ligar(normal.outputs["Z"], modulo.inputs[0])
    ligar(modulo.outputs[0], virada.inputs[0])
    ligar(virada.outputs[0], troca.inputs["Scale"])
    ligar(troca.outputs["Vector"], escala.inputs[0])
    ligar(coordenadas.outputs["Object"], esticar.inputs[0])
    ligar(escala.outputs["Vector"], esticar.inputs[1])
    ligar(esticar.outputs["Vector"], ruido.inputs["Vector"])

    cores = novo('ShaderNodeValToRGB', -300, 200)
    for ponto, posicao, brilho in zip(cores.color_ramp.elements, (0.3, 0.7), (0.9, 1.05)):
        ponto.position = posicao
        ponto.color = (*(min(c * brilho, 1.0) for c in cor[:3]), 1.0)
    ligar(ruido.outputs[0], cores.inputs[0])
    ligar(cores.outputs["Color"], principal.inputs["Base Color"])

    rugosidade = novo('ShaderNodeMapRange', -300, -100)
    for entrada, valor in (("From Min", 0.3), ("From Max", 0.7),
                           ("To Min", 0.28), ("To Max", 0.37)):
        rugosidade.inputs[entrada].default_value = valor
    ligar(ruido.outputs[0], rugosidade.inputs["Value"])
    ligar(rugosidade.outputs[0], principal.inputs["Roughness"])

    # O reflexo se espalha atravessado aos riscos (só no Cycles; o EEVEE ignora).
    tangente = novo('ShaderNodeTangent', -300, -400)
    tangente.direction_type = 'RADIAL'
    tangente.axis = 'Z'
    ligar(tangente.outputs[0], principal.inputs["Tangent"])
    principal.inputs["Anisotropic"].default_value = 0.5
    principal.inputs["Anisotropic Rotation"].default_value = 0.0 if vertical else 0.25
    return material


class Montagem:
    """Junta as peças de um aparelho."""

    def __init__(self):
        self.partes = []

    def caixa(self, minimo, maximo, material, canto=0.002):
        self.partes.append((*caixa(minimo, maximo, canto), material))

    def disco(self, perfil, x, y, z, material, de_frente=False, lados=20):
        """Peça redonda de perfil (raio, altura), em pé ou virada para a frente."""
        verts, faces = girar(perfil, lados)
        if de_frente:
            verts = [(x + a, y - h, z + b) for a, b, h in verts]
        else:
            verts = [(x + a, y + b, z + h) for a, b, h in verts]
        self.partes.append((verts, faces, material))

    def aneis(self, aneis, material):
        """Sólido que liga anéis com o mesmo número de pontos."""
        self.partes.append((*ligar_aneis(aneis), material))

    def haste(self, pontos, lado, largura, grossura, material, passos=5):
        """Barra oval que passa suavemente pelos pontos. Veja geometria.haste()."""
        caminho = suavizar_caminho(pontos, passos)
        self.partes.append((*haste(caminho, lado, largura, grossura), material))

    def perfil_lateral(self, retangulos, meio_x, material, canto=0.004):
        """Corpo com o contorno de perfil dado por retângulos (y0, z0, y1, z1)."""
        verts, faces = placa(retangulos, [], -meio_x, meio_x, canto)
        self.partes.append(([(x, y, z) for y, z, x in verts], faces, material))

    def botao(self, x, y, z, raio, altura, material=METAL):
        """Botão giratório saindo da frente do aparelho."""
        self.disco([(raio * 0.5, -0.002), (raio * 1.15, -0.002), (raio * 1.15, altura * 0.15),
                    (raio, altura * 0.25), (raio * 0.92, altura * 0.95), (raio * 0.85, altura),
                    (raio * 0.4, altura)], x, y, z, material, de_frente=True)

    def puxador(self, x, y, z, tamanho, vertical, grossura=0.016, afastar=0.04,
                material=METAL):
        """Barra presa por dois apoios, centrada em (x, z) na face da frente y."""
        g, meio = grossura / 2, tamanho / 2
        y0, y1 = y - afastar - g, y - afastar + g
        if vertical:
            self.caixa((x - g, y0, z - meio), (x + g, y1, z + meio), material, g * 0.6)
        else:
            self.caixa((x - meio, y0, z - g), (x + meio, y1, z + g), material, g * 0.6)
        for s in (-1, 1):
            px, pz = (x, z + s * meio * 0.82) if vertical else (x + s * meio * 0.82, z)
            self.caixa((px - g * 0.7, y1 - g * 0.5, pz - g * 0.7),
                       (px + g * 0.7, y + 0.002, pz + g * 0.7), material, g * 0.2)

    def almofada(self, minimo, maximo, raio, material, estufa=0.0, eixo=2):
        self.partes.append((*almofada(minimo, maximo, raio, estufa, eixo), material))

    def em_pe(self, retangulos, furos, y0, y1, material, canto=0.003):
        """Chapa em pé, com furos. Os retângulos são (x0, z0, x1, z1)."""
        self.partes.append((*placa_em_pe(retangulos, furos, y0, y1, canto), material))

    def terminar(self):
        return juntar(self.partes)


class Eletrodomestico(ObjetoBase):
    """Base dos operadores de eletrodomésticos."""
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)
    inox: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=True)
    escovado: EnumProperty(
        name="Escovado", description="Direção dos riscos do inox",
        items=(('HORIZONTAL', "Horizontal", "Riscos deitados"),
               ('VERTICAL', "Vertical", "Riscos em pé"),
               ('LISO', "Liso", "Metal sem riscos")))
    cor: prop_cor((0.5, 0.51, 0.52, 1.0))

    @property
    def acabamento(self):
        return (*(("escovado",) if self.inox else ()), "suavizacao", "cor")

    def criar_corpo(self):
        if self.inox and self.escovado != 'LISO':
            return criar_inox("Inox escovado", self.cor, self.escovado == 'VERTICAL')
        return criar_material("Corpo", self.cor, metalico=1.0 if self.inox else 0.0,
                              rugosidade=0.32 if self.inox else 0.25)

    def materiais(self):
        return [
            self.criar_corpo(),
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.45),
            criar_material("Vidro escuro", (0.008, 0.008, 0.01, 1.0), rugosidade=0.04),
            criar_material("Metal", (0.62, 0.62, 0.62, 1.0), metalico=1.0, rugosidade=0.22),
            criar_material("Luz do painel", (0.35, 0.8, 1.0, 1.0), emissao=2.0),
        ]
