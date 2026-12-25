# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular

LOUCA, METAL, PRETO, ARMARIO = range(4)


def criar_geometria(largura, profundidade, altura, fundura, apoio, torneira):
    meio, p = largura / 2, profundidade
    menor = min(largura, p)
    fundura = min(fundura, altura * 0.6, menor * 0.9)
    parede = menor * 0.045
    canto = menor * 0.1
    aba = menor * 0.03
    m = Montagem()

    # Cuba: sobe por fora, dobra na borda e desce por dentro.
    embaixo = altura - fundura - parede

    def fora(z, folga=0.0):
        t = (z - embaixo) / (altura - embaixo)
        recuo = menor * 0.09 * (1 - t) ** 1.5 + folga
        return anel_retangular(0.0, -p / 2, meio - recuo, p / 2 - recuo, canto, z)

    # Por dentro, a frente desce inclinada: é o esfregador.
    atras, frente = -parede * 2.2, -p + parede

    def dentro(t, folga=0.0):
        z = altura - fundura * t
        yf = frente + p * 0.3 * t
        x = meio - parede - menor * 0.05 * t - folga
        return anel_retangular(0.0, (atras + yf) / 2, x, (atras - yf) / 2 - folga,
                               canto * 0.9, z)

    c = parede * 0.2
    m.aneis([fora(embaixo, menor * 0.25), fora(embaixo, c * 2), fora(embaixo + c, c * 0.5),
             *(fora(embaixo + (altura - embaixo) * t) for t in (0.15, 0.4, 0.7, 0.88)),
             fora(altura - aba, -0.001), fora(altura - c, 0.0), fora(altura, c),
             dentro(0.0, -c * 0.5), dentro(0.01), *(dentro(t) for t in (0.1, 0.35, 0.65, 0.88)),
             dentro(0.97, c), dentro(1.0, c * 4), dentro(1.0, menor * 0.2)], LOUCA)

    # Ondas do esfregador, na parte inclinada da frente.
    for i in range(7):
        t = 0.16 + 0.1 * i
        z = altura - fundura * t
        yf = frente + p * 0.3 * t
        x = (meio - parede - menor * 0.05 * t) * 0.72
        g = min(fundura * 0.035, menor * 0.018)
        m.haste([(-x, yf, z), (-x * 0.4, yf, z), (x * 0.4, yf, z), (x, yf, z)], (0.0, 0.0, 1.0),
                g * 1.6, g * 1.6, LOUCA, 1)

    # Ralo.
    r = menor * 0.055
    yr = (atras + frente + p * 0.3) / 2
    z = altura - fundura
    m.disco([(r * 0.4, -0.001), (r, -0.001), (r, 0.002), (r * 0.85, 0.003), (r * 0.4, 0.002)],
            0.0, yr, z, METAL, lados=24)
    m.disco([(r * 0.25, 0.0), (r * 0.6, 0.0), (r * 0.6, 0.0036), (r * 0.25, 0.0036)],
            0.0, yr, z, PRETO, lados=20)

    if apoio == 'COLUNA':
        a, b = min(meio * 0.42, 0.13), min(p * 0.24, 0.12)
        yc = -p * 0.42
        m.aneis([anel_retangular(0.0, yc, a * k, b * k, min(a, b) * 0.5 * k, h)
                 for k, h in ((0.5, 0.0), (1.12, 0.0), (1.15, embaixo * 0.015),
                              (1.08, embaixo * 0.06), (0.92, embaixo * 0.4), (0.95, embaixo * 0.75),
                              (1.15, embaixo * 0.96), (1.2, embaixo + parede * 0.4),
                              (0.5, embaixo + parede * 0.4))], LOUCA)
    elif apoio == 'ARMARIO':
        pe = min(0.08, embaixo * 0.2)
        topo = embaixo + parede * 0.6
        x, y0 = meio * 0.9, -p * 0.9
        m.caixa((-x, y0 + 0.02, pe), (x, -0.005, topo), ARMARIO, 0.003)
        m.caixa((-x + 0.02, y0 + 0.06, 0.0), (x - 0.02, -0.02, pe + 0.002), PRETO, 0.003)
        for s in (-1, 1):
            a, b = sorted((s * 0.0015, s * x))
            m.caixa((a, y0, pe), (b, y0 + 0.021, embaixo * 0.985), ARMARIO, 0.003)
            h = min(0.14, embaixo * 0.25)
            m.caixa((s * 0.035 - 0.005, y0 - 0.025, embaixo * 0.78 - h / 2),
                    (s * 0.035 + 0.005, y0 - 0.015, embaixo * 0.78 + h / 2), METAL, 0.002)
            for k in (-0.35, 0.35):
                m.caixa((s * 0.035 - 0.004, y0 - 0.017, embaixo * 0.78 + h * k - 0.004),
                        (s * 0.035 + 0.004, y0 + 0.002, embaixo * 0.78 + h * k + 0.004), METAL,
                        0.001)

    if torneira:
        # Torneira de parede, com registro em cima.
        zt = altura + 0.22
        m.disco([(0.012, -0.001), (0.026, -0.001), (0.026, 0.004), (0.02, 0.01), (0.012, 0.01)],
                0.0, 0.0, zt, METAL, True, 24)
        fim = max(-0.17, -p * 0.45)
        m.haste([(0.0, -0.002, zt), (0.0, -0.05, zt), (0.0, fim + 0.03, zt + 0.004),
                 (0.0, fim, zt - 0.015), (0.0, fim - 0.004, zt - 0.05)], (1.0, 0.0, 0.0),
                0.021, 0.021, METAL, 4)
        m.disco([(0.004, 0.0), (0.009, 0.0), (0.008, 0.03), (0.016, 0.034), (0.017, 0.046),
                 (0.013, 0.05), (0.005, 0.05)], 0.0, -0.055, zt + 0.004, METAL, lados=20)
        m.caixa((-0.032, -0.061, zt + 0.042), (0.032, -0.049, zt + 0.052), METAL, 0.003)
    return m.terminar()


class MESH_OT_objetos_tanque(ObjetoBase, bpy.types.Operator):
    """Adiciona um tanque de lavanderia na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tanque"
    bl_label = "Tanque de lavanderia"

    icone = 'MOD_FLUIDSIM'
    grupos = (
        ("Tanque", ("largura", "profundidade", "altura", "fundura")),
        ("Partes", ("apoio", "torneira")),
    )

    largura: medida("Largura", 0.55, 0.3, 1)
    profundidade: medida("Profundidade", 0.5, 0.3, 0.8)
    altura: medida("Altura", 0.86, 0.5, 1.2)
    fundura: medida("Fundura da cuba", 0.27, 0.1, 0.45)
    apoio: EnumProperty(name="Apoio", items=(
        ('COLUNA', "Coluna", "Coluna de louça"),
        ('ARMARIO', "Armário", "Armário com duas portas"),
        ('PAREDE', "Só na parede", "Sem nada embaixo")))
    torneira: BoolProperty(name="Torneira", default=True)
    inox: BoolProperty(name="Cuba de inox", description="Desligado, a cuba é de louça",
                       default=False)
    cor: prop_cor((0.82, 0.82, 0.81, 1.0), "Cor da louça")
    cor_armario: prop_cor((0.7, 0.7, 0.68, 1.0), "Cor do armário")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def acabamento(self):
        return ("inox", *(() if self.inox else ("cor",)),
                *(("cor_armario",) if self.apoio == 'ARMARIO' else ()), "suavizacao")

    def gerar(self):
        return criar_geometria(self.largura, self.profundidade, self.altura, self.fundura,
                               self.apoio, self.torneira)

    def materiais(self):
        if self.inox:
            louca = criar_material("Inox", (0.6, 0.6, 0.6, 1.0), metalico=1.0, rugosidade=0.28)
        else:
            louca = criar_material("Louça", self.cor, rugosidade=0.12)
        return [
            louca,
            criar_material("Metal", (0.65, 0.65, 0.65, 1.0), metalico=1.0, rugosidade=0.18),
            criar_material("Preto", (0.02, 0.02, 0.022, 1.0), rugosidade=0.45),
            criar_material("Armário", self.cor_armario, rugosidade=0.4),
        ]
