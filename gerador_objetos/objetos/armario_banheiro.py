# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular, placa
from ..texturas import PEDRAS, prop_textura

(MADEIRA_X, MADEIRA_Y, MADEIRA_Z, FRENTE, TAMPO, LOUCA, METAL, PRETO, ESPELHO,
 LUZ) = range(10)


def criar_cuba(m, x, yc, z, meio_x, meio_y, cuba):
    """Cuba de louça com o centro em (x, yc), sobre o tampo de altura z."""
    redonda = cuba == 'REDONDA'
    canto = min(meio_x, meio_y) * (0.95 if redonda else 0.3)
    parede = 0.011

    def anel(folga, h):
        return anel_retangular(x, yc, meio_x - folga, meio_y - folga, canto, z + h)

    menor = min(meio_x, meio_y)
    if cuba == 'ENCAIXE':
        # A borda apoia no tampo e a cuba desce pelo furo.
        fundo = -0.13
        m.aneis([anel(max(menor * 0.6, 0.085), fundo - 0.012), anel(0.075, fundo - 0.012),
                 anel(0.05, fundo + 0.01), anel(0.031, -0.04), anel(0.029, -0.001),
                 anel(0.003, -0.001), anel(0.0, 0.002), anel(0.001, 0.009), anel(0.008, 0.013),
                 anel(0.034, 0.013), anel(0.041, 0.007), anel(0.044, -0.03),
                 anel(0.062, fundo + 0.018), anel(0.082, fundo),
                 anel(max(menor * 0.7, 0.095), fundo - 0.002)],
                LOUCA)
    else:
        fundo, alto = 0.014, 0.125
        afina = menor * 0.28 if redonda else menor * 0.08
        fora = [(afina * (1 - t) ** 2, alto * t) for t in (0.12, 0.35, 0.65, 0.92)]
        m.aneis([anel(menor * 0.7, -0.001), anel(afina + 0.012, -0.001), anel(afina + 0.003, 0.004),
                 *(anel(*p) for p in fora), anel(0.002, alto), anel(parede - 0.002, alto),
                 *(anel(f + parede, h) for f, h in reversed(fora) if h > fundo + 0.02),
                 anel(afina + 0.024, fundo + 0.006), anel(afina + 0.045, fundo),
                 anel(menor * 0.75, fundo - 0.002)], LOUCA)
    r = 0.021
    base = z + fundo - 0.003
    m.disco([(r * 0.4, 0.0), (r, 0.0), (r, 0.004), (r * 0.8, 0.0055), (r * 0.4, 0.0055)], x, yc,
            base, METAL, lados=20)


def criar_torneira(m, x, y, z, alto, alcance):
    """Torneira de bancada com bica curva e alavanca."""
    m.disco([(0.01, -0.001), (0.026, -0.001), (0.026, 0.004), (0.019, 0.009), (0.01, 0.009)],
            x, y, z, METAL, lados=24)
    m.haste([(x, y, z + 0.002), (x, y, z + alto * 0.5), (x, y, z + alto * 0.84),
             (x, y - alcance * 0.12, z + alto * 0.97), (x, y - alcance * 0.4, z + alto),
             (x, y - alcance * 0.85, z + alto * 0.97), (x, y - alcance, z + alto * 0.9)],
            (1.0, 0.0, 0.0), 0.025, 0.023, METAL, 4)
    m.haste([(x + 0.006, y, z + alto * 0.42), (x + 0.03, y, z + alto * 0.42),
             (x + 0.044, y, z + alto * 0.42)], (0.0, 1.0, 0.0), 0.018, 0.018, METAL, 2)
    m.haste([(x + 0.038, y, z + alto * 0.41), (x + 0.041, y, z + alto * 0.42 + 0.03),
             (x + 0.047, y, z + alto * 0.42 + 0.062)], (0.0, 1.0, 0.0), 0.011, 0.008, METAL, 2)


def criar_espelho(m, tipo, largura, altura, base, luz):
    meio, z0, z1 = largura / 2, base, base + altura
    if tipo == 'REDONDO':
        r = min(largura, altura) / 2
        zc = (z0 + z1) / 2
        m.disco([(r * 0.5, 0.0), (r - 0.04, 0.0), (r - 0.04, 0.02), (r * 0.5, 0.02)], 0.0, 0.0, zc,
                LUZ if luz else PRETO, True, 40)
        m.disco([(r * 0.5, 0.018), (r, 0.018), (r, 0.03), (r - 0.007, 0.032), (r * 0.5, 0.032)],
                0.0, 0.0, zc, METAL, True, 48)
        m.disco([(r * 0.5, 0.03), (r - 0.009, 0.03), (r - 0.01, 0.0335), (r * 0.5, 0.0335)],
                0.0, 0.0, zc, ESPELHO, True, 48)
    elif tipo == 'RETANGULAR':
        m.caixa((-meio + 0.04, -0.02, z0 + 0.04), (meio - 0.04, 0.0, z1 - 0.04),
                LUZ if luz else PRETO, 0.002)
        m.caixa((-meio, -0.03, z0), (meio, -0.018, z1), METAL, 0.002)
        m.caixa((-meio + 0.006, -0.0325, z0 + 0.006), (meio - 0.006, -0.028, z1 - 0.006), ESPELHO,
                0.0005)
    else:
        # Espelheira: caixa com portas de espelho e um nicho aberto à direita.
        p, e = 0.13, 0.015
        nicho = min(0.16, largura * 0.25)
        xn = meio - nicho
        for x in (-meio, xn - e / 2, meio - e):
            m.caixa((x, -p, z0), (x + e, 0.0, z1), MADEIRA_Z, 0.001)
        for z in (z0, z1 - e):
            m.caixa((-meio + e * 0.9, -p, z), (meio - e * 0.9, 0.0, z + e), MADEIRA_X, 0.001)
        m.caixa((-meio + e / 2, -0.01, z0 + e / 2), (meio - e / 2, -0.002, z1 - e / 2), MADEIRA_X,
                0.001)
        for t in (1 / 3, 2 / 3):
            z = z0 + (z1 - z0) * t
            m.caixa((xn + e / 2 - 0.002, -p + 0.004, z - 0.006),
                    (meio - e + 0.002, -0.006, z + 0.006), MADEIRA_X, 0.001)
        portas = max(1, round((largura - nicho) / 0.4))
        w = (largura - nicho) / portas
        for i in range(portas):
            a = -meio + w * i
            m.caixa((a + 0.0015, -p - 0.018, z0 + 0.0015),
                    (a + w - 0.0015, -p - 0.002, z1 - 0.0015), ESPELHO, 0.001)
        if luz:
            m.caixa((-meio + 0.03, -p + 0.02, z0 - 0.006), (meio - 0.03, -p + 0.04, z0 + 0.002),
                    LUZ, 0.001)


def criar_geometria(largura, altura, profundidade, suspenso, frentes, modulos, cuba, cubas,
                    torneira, espelho, espelho_alt, luz):
    meio, p, h = largura / 2, profundidade, altura
    m = Montagem()
    tampo = 0.025
    z1 = h - tampo
    z0 = max(0.08, h - 0.5) if suspenso else 0.08
    e = 0.016
    frente = -p + 0.03  # frente da caixa; as portas ficam 2 cm adiante

    # Caixa aberta em cima, para a cuba caber.
    if not suspenso:
        m.caixa((-meio + 0.03, frente + 0.04, 0.0), (meio - 0.03, -0.02, z0 + 0.002), PRETO, 0.002)
    for s in (-1, 1):
        a, b = sorted((s * (meio - 0.004), s * (meio - 0.004 - e)))
        m.caixa((a, frente, z0), (b, 0.0, z1 + 0.001), MADEIRA_Z, 0.0015)
    dentro = meio - 0.004 - e * 0.9
    m.caixa((-dentro, frente, z0), (dentro, 0.0, z0 + e), MADEIRA_X, 0.0015)
    m.caixa((-dentro, -0.012, z0 + e / 2), (dentro, -0.002, z1), MADEIRA_X, 0.0015)

    # Portas ou gavetas, com cava em cima para abrir sem puxador.
    cava, folga = 0.022, 0.0015
    m.caixa((-dentro, frente - 0.001, z1 - 0.07), (dentro, frente + 0.012, z1), PRETO, 0.002)
    w = 2 * (meio - 0.004) / modulos
    for i in range(modulos):
        a = -meio + 0.004 + w * i
        gavetas = frentes == 'GAVETAS' or (frentes == 'MISTO' and i == modulos - 1)
        n = 1 if not gavetas else 2 if suspenso or z1 - z0 < 0.55 else 3
        passo = (z1 - z0) / n
        for k in range(n):
            topo = z0 + passo * (k + 1) - cava
            m.caixa((a + folga, -p + 0.01, z0 + passo * k + folga),
                    (a + w - folga, frente - 0.002, topo), FRENTE, 0.002)
            if k < n - 1:
                m.caixa((a + folga, frente - 0.001, topo - 0.03),
                        (a + w - folga, frente + 0.01, topo + cava + 0.03), PRETO, 0.002)

    # Tampo com os furos das cubas de encaixe.
    vao = largura / cubas
    meio_y = min(0.2, (p - 0.13) / 2)
    meio_x = min(meio_y if cuba == 'REDONDA' else 0.24, vao / 2 - 0.03)
    if cuba == 'REDONDA':
        meio_x = meio_y = min(meio_x, meio_y)
    yc = -p + 0.03 + meio_y
    centros = [-meio + vao * (i + 0.5) for i in range(cubas)]
    furos = []
    if cuba == 'ENCAIXE':
        furos = [(x - meio_x + 0.02, yc - meio_y + 0.02, x + meio_x - 0.02, yc + meio_y - 0.02)
                 for x in centros]
    m.partes.append((*placa([(-meio, -p, meio, 0.0)], furos, z1, h, 0.003), TAMPO))
    m.caixa((-meio, -0.015, h - 0.002), (meio, 0.0, h + 0.07), TAMPO, 0.002)
    for x in centros:
        criar_cuba(m, x, yc, h, meio_x, meio_y, cuba)
        if torneira:
            y = -0.052
            alcance = abs(yc - y) * 0.85
            criar_torneira(m, x, y, h, 0.17 if cuba == 'ENCAIXE' else 0.29, alcance)

    if espelho != 'SEM':
        criar_espelho(m, espelho, largura * (0.94 if espelho != 'ARMARIO' else 1.0), espelho_alt,
                      h + 0.33, luz)
    return m.terminar()


class MESH_OT_objetos_armario_banheiro(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona um armário de banheiro, com cuba e espelho, na posição do cursor 3D"""
    bl_idname = "mesh.objetos_armario_banheiro"
    bl_label = "Armário de banheiro"

    icone = 'SNAP_FACE'
    veios = 'XYZZXXXXXX'

    largura: medida("Largura", 0.8, 0.4, 1.8)
    altura: medida("Altura", 0.82, 0.6, 1, "Do chão até em cima do tampo")
    profundidade: medida("Profundidade", 0.46, 0.35, 0.6)
    suspenso: BoolProperty(name="Suspenso", description="Preso na parede, sem tocar o chão",
                           default=True)
    frentes: EnumProperty(name="Frentes", items=(
        ('PORTAS', "Portas", ""), ('GAVETAS', "Gavetas", ""),
        ('MISTO', "Portas e gavetas", "Gavetas no lado direito")))
    modulos: IntProperty(name="Divisões", default=2, min=1, max=6)
    cuba: EnumProperty(name="Cuba", items=(
        ('RETANGULAR', "De apoio retangular", "Em cima do tampo"),
        ('REDONDA', "De apoio redonda", "Em cima do tampo"),
        ('ENCAIXE', "De encaixe", "Dentro do tampo, só com a borda para fora")))
    cubas: IntProperty(name="Quantidade de cubas", default=1, min=1, max=2)
    torneira: BoolProperty(name="Torneira", default=True)
    espelho: EnumProperty(name="Espelho", items=(
        ('ARMARIO', "Espelheira", "Armário com portas de espelho e nicho"),
        ('RETANGULAR', "Retangular", ""), ('REDONDO', "Redondo", ""), ('SEM', "Sem espelho", "")))
    espelho_alt: medida("Altura do espelho", 0.65, 0.3, 1)
    luz: BoolProperty(name="Luz no espelho", default=True)
    acabamento_frentes: EnumProperty(name="Acabamento das frentes", items=(
        ('MADEIRA', "Madeira", "Iguais à caixa"), ('COR', "Pintadas", "Com a cor escolhida")))
    tampo: prop_textura("Tampo", PEDRAS, 'COR')
    metal_preto: BoolProperty(name="Metais pretos", default=False)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_frentes: prop_cor((0.74, 0.72, 0.68, 1.0), "Cor das frentes")
    cor_tampo: prop_cor((0.72, 0.71, 0.69, 1.0), "Cor do tampo")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        espelho = ("espelho_alt", "luz") if self.espelho != 'SEM' else ()
        return (("Medidas", ("largura", "altura", "profundidade", "suspenso")),
                ("Frentes", ("frentes", "modulos")),
                ("Cuba", ("cuba", "cubas", "torneira")),
                ("Espelho", ("espelho", *espelho)))

    @property
    def acabamento(self):
        return (*super().acabamento, "acabamento_frentes",
                *(("cor_frentes",) if self.acabamento_frentes == 'COR' else ()), "tampo",
                *(("cor_tampo",) if self.tampo == 'COR' else ()), "metal_preto")

    def gerar(self):
        # Duas cubas só cabem em armários largos.
        cubas = self.cubas if self.largura >= 0.9 else 1
        return criar_geometria(self.largura, self.altura, self.profundidade, self.suspenso,
                               self.frentes, self.modulos, self.cuba, cubas, self.torneira,
                               self.espelho, self.espelho_alt, self.luz)

    def materiais(self):
        madeiras = self.materiais_de_madeira()
        frente = (madeiras[MADEIRA_Z] if self.acabamento_frentes == 'MADEIRA'
                  else criar_material("Frentes", self.cor_frentes, rugosidade=0.4))
        metal = (criar_material("Metal", (0.015, 0.015, 0.016, 1.0), metalico=0.3, rugosidade=0.42)
                 if self.metal_preto else
                 criar_material("Metal", (0.68, 0.68, 0.68, 1.0), metalico=1.0, rugosidade=0.12))
        return [
            *madeiras, frente,
            self.texturizar(criar_material("Tampo", self.cor_tampo, rugosidade=0.2),
                            self.tampo, 0.35, 0.25),
            criar_material("Louça", (0.86, 0.86, 0.85, 1.0), rugosidade=0.08),
            metal,
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.5),
            criar_material("Espelho", (0.9, 0.9, 0.9, 1.0), metalico=1.0, rugosidade=0.01),
            criar_material("Luz do espelho", (1.0, 0.86, 0.68, 1.0), emissao=6.0),
        ]
