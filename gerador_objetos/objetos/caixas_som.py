# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, criar_tecido, medida, prop_cor
from ..eletro import Montagem
from ..rotacao import girar_anel

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, CORPO, PRETO, CONE, METAL, TECIDO, LUZ = range(9)


def criar_anel(m, x, y, z, contorno, material):
    """Anel virado para a frente. O contorno é (raio, avanço)."""
    verts, faces = girar_anel(contorno, 40)
    m.partes.append(([(x + a, y - h, z + b) for a, b, h in verts], faces, material))


def alto_falante(m, x, y, z, raio):
    """Alto-falante com aro de metal, borda de borracha, cone e calota."""
    r = raio
    m.disco([(r * 0.4, -0.002), (r * 0.95, -0.002), (r * 0.95, 0.0035), (r * 0.8, 0.004),
             (r * 0.55, 0.0025), (r * 0.3, 0.0012), (r * 0.12, 0.001)], x, y, z, CONE, True, 40)
    e = r * 0.05
    criar_anel(m, x, y, z, [(r * 0.93, -0.001), (r, -0.001), (r, 0.004), (r - e * 0.4, 0.0062),
                            (r * 0.93, 0.0062)], METAL)
    g = r * 0.075
    criar_anel(m, x, y, z, [(r * 0.85 + g * cos(a), 0.0035 + g * 0.7 * sin(a))
                            for a in (2 * pi * k / 8 for k in range(8))], PRETO)
    q = r * 0.3
    m.disco([(q * 0.4, 0.0), (q, 0.0005), (q * 0.93, q * 0.22), (q * 0.65, q * 0.42),
             (q * 0.25, q * 0.5)], x, y, z, PRETO, True, 28)


def tweeter(m, x, y, z, raio):
    r = raio
    m.disco([(r * 0.4, -0.002), (r, -0.002), (r, 0.002), (r * 0.94, 0.0032), (r * 0.6, 0.0015),
             (r * 0.3, 0.0012)], x, y, z, PRETO, True, 32)
    q = r * 0.42
    m.disco([(q * 0.4, 0.001), (q, 0.001), (q * 0.92, q * 0.35), (q * 0.6, q * 0.68),
             (q * 0.2, q * 0.8)], x, y, z, METAL, True, 28)


def criar_caixa(m, x, largura, altura, fundo, z0, falantes, grade):
    """Uma caixa com o fundo em y = 0 e os alto-falantes em coluna."""
    meio, y = largura / 2, -fundo
    m.caixa((x - meio, y, z0), (x + meio, 0.0, z0 + altura), CORPO, 0.004)
    m.caixa((x - meio + 0.004, y - 0.003, z0 + 0.004), (x + meio - 0.004, y + 0.002,
                                                       z0 + altura - 0.004), PRETO, 0.0015)
    f = y - 0.003
    if grade:
        m.caixa((x - meio + 0.008, f - 0.01, z0 + 0.012), (x + meio - 0.008, f + 0.001,
                                                         z0 + altura - 0.012), TECIDO, 0.004)
        return
    r = meio * 0.8
    rt = r * 0.42
    topo = z0 + altura - meio * 0.3
    zt = topo - rt
    tweeter(m, x, f, zt, rt)
    livre = zt - rt - (z0 + meio * 0.25)
    r = min(r, livre / falantes / 2 * 0.95)
    for i in range(falantes):
        alto_falante(m, x, f, zt - rt - r * 1.08 - i * r * 2.1, r)
    # Saída de ar embaixo, quando sobra lugar.
    sobra = zt - rt - falantes * r * 2.1 - z0
    if sobra > meio * 0.45:
        q = min(meio * 0.28, sobra * 0.3)
        criar_anel(m, x, f, z0 + sobra * 0.5, [(q * 0.82, -0.001), (q, -0.001), (q, 0.002),
                                               (q * 0.82, 0.003)], METAL)


def criar_geometria(tipo, largura, altura, fundo, espaco, grade, subwoofer):
    m = Montagem()
    if tipo == 'BARRA':
        w = largura * 6
        h = min(0.075, altura * 0.3)
        m.almofada((-w / 2, -fundo * 0.5, 0.006), (w / 2, 0.0, h), 0.014, CORPO)
        m.caixa((-w / 2 + 0.03, -fundo * 0.5 - 0.0025, 0.014), (w / 2 - 0.03, -fundo * 0.5 + 0.004,
                                                               h - 0.008), TECIDO, 0.002)
        for i in range(3):
            m.disco([(0.0008, 0.002), (0.002, 0.002), (0.002, 0.0034), (0.0008, 0.0034)],
                    w / 2 - 0.05 - 0.012 * i, -fundo * 0.5, h / 2, LUZ if i == 0 else PRETO, True,
                    10)
        for s in (-1, 1):
            m.caixa((s * w * 0.38 - 0.03, -fundo * 0.42, 0.0), (s * w * 0.38 + 0.03, -0.01, 0.01),
                    PRETO, 0.002)
        lado = w / 2 + 0.2
    elif tipo == 'PORTATIL':
        # Cilindro deitado, coberto de tecido, com as pontas de borracha.
        r, w = min(altura * 0.2, 0.09), max(altura * 0.85, 0.12)
        c = Montagem()
        c.disco([(r * 0.4, 0.0), (r * 0.97, 0.0), (r, 0.004), (r, w - 0.004), (r * 0.97, w),
                 (r * 0.4, w)], 0.0, 0.0, 0.0, TECIDO, lados=40)
        for a, s in ((0.0, 1), (w, -1)):
            perfil = [(r * 0.3, -0.004), (r * 0.7, -0.006), (r * 0.98, -0.012), (r * 1.05, -0.006),
                      (r * 1.05, 0.016), (r * 0.99, 0.02), (r * 0.3, 0.02)]
            verts_z = [(q, a + s * h) for q, h in perfil]
            c.disco(verts_z if s > 0 else verts_z[::-1], 0.0, 0.0, 0.0, PRETO, lados=40)
        for verts, faces, material in c.partes:
            m.partes.append(([(z - w / 2, -r * 1.05 + y, r * 1.05 - x) for x, y, z in verts], faces,
                             material))
        # Botões em cima.
        m.caixa((-0.05, -r * 1.05 - 0.013, r * 2.02), (0.05, -r * 1.05 + 0.013, r * 2.05 + 0.004),
                PRETO, 0.002)
        for i in range(3):
            m.disco([(0.002, 0.0), (0.006, 0.0), (0.006, 0.0025), (0.002, 0.003)],
                    -0.03 + 0.03 * i, -r * 1.05, r * 2.05 + 0.0035, LUZ if i == 0 else METAL,
                    lados=16)
        return m.terminar()
    else:
        torre = tipo == 'TORRE'
        k = 1.35 if torre else 1.0
        w, h, f = largura * k, altura * (3.8 if torre else 1.0), fundo * (1.5 if torre else 1.0)
        x = max(espaco, w + 0.02) / 2
        for s in (-1, 1):
            if torre:
                m.caixa((s * x - w / 2 - 0.02, -f - 0.02, 0.0), (s * x + w / 2 + 0.02, 0.02, 0.02),
                        PRETO, 0.004)
            else:
                m.caixa((s * x - w / 2 + 0.01, -f + 0.01, 0.0), 
                        (s * x + w / 2 - 0.01, -0.01, 0.006), PRETO, 0.002)
            criar_caixa(m, s * x, w, h, f, 0.019 if torre else 0.005, 3 if torre else 1, grade)
        lado = x + w / 2 + 0.2
    if subwoofer:
        # Cubo com um alto-falante grande, no chão ou ao lado.
        q = min(0.3, altura * 1.15)
        xs = lado + q / 2
        for dx in (-q * 0.38, q * 0.38):
            for y in (-q * 0.85, -q * 0.15):
                m.disco([(0.004, 0.0), (0.014, 0.0), (0.012, 0.017), (0.004, 0.017)], xs + dx, y,
                        0.0, PRETO, lados=16)
        m.caixa((xs - q / 2, -q, 0.015), (xs + q / 2, 0.0, 0.015 + q), CORPO, 0.005)
        m.caixa((xs - q / 2 + 0.004, -q - 0.003, 0.019), 
                (xs + q / 2 - 0.004, -q + 0.002, 0.011 + q), PRETO, 0.0015)
        if grade:
            m.caixa((xs - q / 2 + 0.01, -q - 0.013, 0.027), 
                    (xs + q / 2 - 0.01, -q - 0.002, 0.003 + q), TECIDO, 0.004)
        else:
            alto_falante(m, xs, -q - 0.003, 0.015 + q / 2, q * 0.42)
    return m.terminar()


class MESH_OT_objetos_caixas_som(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona caixas de som na posição do cursor 3D"""
    bl_idname = "mesh.objetos_caixas_som"
    bl_label = "Caixas de som"

    icone = 'SPEAKER'
    veios = 'XYZZXXXXX'

    tipo: EnumProperty(name="Tipo", items=(
        ('MESA', "Par de mesa", "Duas caixas pequenas"),
        ('TORRE', "Par de torres", "Duas caixas altas, para o chão"),
        ('BARRA', "Barra de som", "Para a frente da TV"),
        ('PORTATIL', "Portátil", "Cilindro de tecido")))
    largura: medida("Largura", 0.15, 0.09, 0.25, "De cada caixa")
    altura: medida("Altura", 0.24, 0.14, 0.4, "Da caixa de mesa; as torres seguem a proporção")
    fundo: medida("Profundidade", 0.18, 0.1, 0.3)
    espaco: medida("Distância entre elas", 0.8, 0.2, 3, "De centro a centro")
    grade: BoolProperty(name="Tela na frente", description="Cobre os alto-falantes", default=False)
    subwoofer: BoolProperty(name="Subwoofer", default=False)
    caixa: EnumProperty(name="Caixa", items=(
        ('MADEIRA', "Madeira", ""), ('COR', "Pintada", "Com a cor escolhida")))
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_caixa: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor da caixa")
    cor_cone: prop_cor((0.6, 0.42, 0.16, 1.0), "Cor do cone")
    cor_tecido: prop_cor((0.06, 0.065, 0.07, 1.0), "Cor do tecido")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        par = self.tipo in {'MESA', 'TORRE'}
        medidas = {'PORTATIL': ("altura",)}.get(self.tipo, ("largura", "altura", "fundo"))
        partes = (*(("espaco", "grade") if par else ()),
                  *(("subwoofer",) if self.tipo != 'PORTATIL' else ()))
        return (("Caixas", ("tipo", *medidas)), *((("Partes", partes),) if partes else ()))

    @property
    def acabamento(self):
        if self.tipo == 'PORTATIL':
            return ("cor_tecido", "suavizacao")
        return ("caixa", *(super().acabamento if self.caixa == 'MADEIRA'
                           else ("cor_caixa", "suavizacao")), "cor_cone", "cor_tecido")

    def gerar(self):
        return criar_geometria(self.tipo, self.largura, self.altura, self.fundo, self.espaco,
                               self.grade, self.subwoofer)

    def materiais(self):
        if self.caixa == 'MADEIRA' and self.tipo != 'PORTATIL':
            madeiras = self.materiais_de_madeira()
            corpo = madeiras[MADEIRA_Z]
        else:
            corpo = criar_material("Caixa", self.cor_caixa, rugosidade=0.35)
            madeiras = [corpo] * 3
        return [
            *madeiras, corpo,
            criar_material("Preto", (0.018, 0.018, 0.02, 1.0), rugosidade=0.5),
            criar_material("Cone", self.cor_cone, rugosidade=0.55),
            criar_material("Metal", (0.5, 0.5, 0.5, 1.0), metalico=1.0, rugosidade=0.3),
            criar_tecido("Tela", self.cor_tecido, 1200.0),
            criar_material("Luz", (0.3, 0.75, 1.0, 1.0), emissao=3.0),
        ]
