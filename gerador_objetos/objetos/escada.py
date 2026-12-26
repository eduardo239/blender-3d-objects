# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoDeMadeira, criar_material, criar_vidro_plano, medida, prop_cor
from ..eletro import Montagem
from ..pecas import corda, prisma, regua

DEGRAU, CORPO, METAL, VIDRO, BORRACHA = range(5)


def criar_reta(m, estrutura, desnivel, degraus, piso, largura, guarda, lados):
    """Sobe de -Y para y = 0, onde fica o andar de cima."""
    e = desnivel / degraus  # altura de cada degrau
    w = largura / 2
    total = degraus * piso
    grossa = 0.035
    if estrutura == 'MACICA':
        m.perfil_lateral([(-total + i * piso, 0.0, 0.0,
                           (i + 1) * e - grossa) for i in range(degraus)],
                         w - 0.01, CORPO, 0.004)
    else:
        # Duas vigas por baixo dos degraus.
        sobe = e / piso
        n = (1 + sobe * sobe) ** 0.5

        def viga(y):
            return e + (y + total - piso / 2) * sobe - grossa - 0.04 - 0.05 * n

        y0 = -total + piso / 2 + (0.05 - viga(-total + piso / 2)) / sobe
        for s in (-1, 1):
            x = s * w * 0.62
            regua(m, (y0, 0.05), (-piso * 0.35, viga(-piso * 0.35)), 0.1, x - 0.03, x + 0.03,
                  METAL, 0.004)
            m.caixa((x - 0.055, y0 - 0.09, 0.0), (x + 0.055, y0 + 0.09, 0.012), METAL, 0.002)
    for i in range(degraus):
        y, z = -total + i * piso, (i + 1) * e
        nariz = 0.025
        fim = y + piso + (-0.001 if estrutura == 'MACICA' else 0.01)
        m.caixa((-w, y - nariz, z - grossa), (w, fim, z), DEGRAU, 0.005)
        if estrutura != 'MACICA':
            for s in (-1, 1):
                x = s * w * 0.62
                meio, z1 = y + piso / 2, z - grossa
                m.caixa((x - 0.045, meio - 0.07, z1 - 0.012), (x + 0.045, meio + 0.07, z1 + 0.001),
                        METAL, 0.003)
                m.caixa((x - 0.024, meio - 0.035, z1 - 0.09), (x + 0.024, meio + 0.035, z1 - 0.01),
                        METAL, 0.003)
    if guarda == 'SEM':
        return
    alto = 0.9
    for s in {'DIREITA': (1,), 'ESQUERDA': (-1,), 'DOIS': (-1, 1)}[lados]:
        x = s * (w - 0.045)
        y0, y1 = -total + piso * 0.4, -piso * 0.6
        z0, z1 = e, e * degraus

        def corrimao(y):
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0) + alto

        corda(m, [(x, y0 - 0.12, corrimao(y0 - 0.12)), (x, y0, corrimao(y0)),
                  (x, (y0 + y1) / 2, corrimao((y0 + y1) / 2)), (x, y1, corrimao(y1)),
                  (x, y1 + 0.12, corrimao(y1 + 0.12))], 0.022,
              DEGRAU if estrutura == 'MACICA' else METAL, 14)
        for i in range(degraus):
            y, z = y0 + (y1 - y0) * i / max(1, degraus - 1), (i + 1) * e
            poste = i in (0, degraus - 1) or (guarda == 'VIDRO' and i % 4 == 0)
            if guarda == 'BARRAS' or poste:
                corda(m, [(x, y, z - 0.01), (x, y, z + alto / 2), (x, y, corrimao(y))],
                      0.016 if poste else 0.0085, METAL, 10)
        if guarda == 'VIDRO':
            # O vidro acompanha a inclinação, um pouco acima dos degraus.
            sobe = (z1 - z0) / (y1 - y0)
            v = Montagem()
            v.caixa((x - 0.005, y0 + 0.02, z0 + 0.1), (x + 0.005, y1 - 0.02, z0 + alto - 0.045),
                    VIDRO, 0.0015)
            verts, faces, mat = v.partes[0]
            m.partes.append(([(a, b, c + (b - y0) * sobe) for a, b, c in verts], faces, mat))


def criar_caracol(m, desnivel, degraus, raio, voltas, guarda):
    """Escada em volta de uma coluna."""
    e = desnivel / degraus
    c = 0.055
    alto = 0.9
    m.disco([(c * 0.4, 0.0), (c * 2.4, 0.0), (c * 2.4, 0.01), (c * 1.02, 0.018), (c, 0.03),
             (c, desnivel * 0.5), (c, desnivel + alto * 0.92), (c * 0.92, desnivel + alto * 0.95),
             (c * 0.4, desnivel + alto * 0.96)], 0.0, 0.0, 0.0, METAL, lados=32)
    passo = 2 * pi * voltas / degraus
    abre = passo * 1.12
    for i in range(degraus):
        a, z = passo * i, (i + 1) * e
        contorno = [(c * 0.8 * cos(a + g), c * 0.8 * sin(a + g)) for g in (abre * 0.5, -abre * 0.5)]
        for r, g in ((0.35, -0.5), (0.7, -0.5), (0.97, -0.5), (1.0, -0.47), (1.0, -0.25),
                     (1.0, 0.0), (1.0, 0.25), (1.0, 0.47), (0.97, 0.5), (0.7, 0.5), (0.35, 0.5)):
            # Perto da coluna o degrau tem uma largura mínima.
            gira = abre * g if r > 0.5 else abre * g * 1.25
            contorno.append((raio * r * cos(a + gira), raio * r * sin(a + gira)))
        prisma(m, contorno, z - 0.04, z, 0.006, DEGRAU)
        m.disco([(c * 0.9, z - e * 0.45), (c * 1.35, z - e * 0.45), (c * 1.35, z - 0.036),
                 (c * 0.9, z - 0.036)], 0.0, 0.0, 0.0, METAL, lados=28)
        if guarda != 'SEM':
            r = raio - 0.035
            for g in ((0.0,) if guarda == 'VIDRO' else (-0.25, 0.25)):
                b = a + passo * g
                topo = e * (b / passo + 1) + alto
                corda(m, [(r * cos(b), r * sin(b), z - 0.02),
                          (r * cos(b), r * sin(b), (z + topo) / 2),
                          (r * cos(b), r * sin(b), topo)], 0.0095, METAL, 10)
    if guarda != 'SEM':
        r = raio - 0.035
        n = degraus * 3
        voltas_h = [-0.6 + (degraus + 0.2) * k / n for k in range(n + 1)]
        corda(m, [(r * cos(passo * t), r * sin(passo * t), e * (t + 1) + alto) for t in voltas_h],
              0.021, METAL, 14)


def criar_de_abrir(m, altura, degraus, largura):
    """Escada doméstica de abrir, com plataforma em cima."""
    w, h = largura / 2, altura
    frente, tras = -h * 0.36, h * 0.2
    e = h / degraus

    def perna(z, base, topo):
        return base + (topo - base) * z / h

    for s in (-1, 1):
        def x(z):
            return s * (w - 0.05 * z / h)
        corda(m, [(x(0), frente, 0.02), (x(h * 0.5), perna(h * 0.5, frente, -0.05), h * 0.5),
                  (x(h), -0.05, h - 0.02)], 0.017, METAL, 10)
        corda(m, [(x(0) * 0.94, tras, 0.02), (x(h * 0.5) * 0.94, perna(h * 0.5, tras, 0.02),
                                              h * 0.5),
                  (x(h) * 0.94, 0.02, h - 0.03)], 0.014, METAL, 10)
        for y, k in ((frente, 1.0), (tras, 0.94)):
            m.disco([(0.008, 0.0), (0.024, 0.0), (0.024, 0.02), (0.019, 0.04), (0.008, 0.042)],
                    x(0) * k, y, 0.0, BORRACHA, lados=16)
        # Trava que impede de abrir demais.
        z = h * 0.55
        y0, y1 = perna(z, frente, -0.05), perna(z, tras, 0.02)
        corda(m, [(x(z), y0, z), (x(z) * 0.97, (y0 + y1) / 2, z), (x(z) * 0.94, y1, z)], 0.006,
              METAL, 8)
    # Arco de apoio acima da plataforma.
    a = w - 0.05
    corda(m, [(-a, -0.045, h - 0.05), (-a, -0.02, h + 0.2), (-a * 0.96, -0.002, h + 0.36),
              (-a * 0.75, 0.004, h + 0.42), (0.0, 0.005, h + 0.43), (a * 0.75, 0.004, h + 0.42),
              (a * 0.96, -0.002, h + 0.36), (a, -0.02, h + 0.2), (a, -0.045, h - 0.05)], 0.0145,
              METAL, 12)
    for i in range(1, degraus):
        z = e * i
        y = perna(z, frente, -0.05)
        b = w - 0.05 * z / h
        m.caixa((-b, y - 0.035, z - 0.022), (b, y + 0.05, z), CORPO, 0.004)
        for k in range(4):
            m.caixa((-b + 0.03, y - 0.024 + 0.018 * k, z - 0.001), (b - 0.03, y - 0.017 + 0.018 * k,
                                                                 z + 0.0015), BORRACHA, 0.0005)
    m.caixa((-a - 0.012, -0.12, h - 0.03), (a + 0.012, 0.1, h), CORPO, 0.006)
    for k in range(9):
        m.caixa((-a + 0.02, -0.104 + 0.022 * k, h - 0.001),
                (a - 0.02, -0.096 + 0.022 * k, h + 0.0015), BORRACHA, 0.0005)
    z = e * 0.9
    y = perna(z, tras, 0.02)
    b = (w - 0.05 * z / h) * 0.94
    corda(m, [(-b, y, z), (0.0, y, z), (b, y, z)], 0.011, METAL, 10)


class MESH_OT_objetos_escada(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma escada na posição do cursor 3D"""
    bl_idname = "mesh.objetos_escada"
    bl_label = "Escada"

    icone = 'MOD_ARRAY'
    veios = 'XXXXX'

    tipo: EnumProperty(name="Tipo", items=(
        ('RETA', "Reta", "Escada da casa, de um andar para o outro"),
        ('CARACOL', "Caracol", "Em volta de uma coluna"),
        ('ABRIR', "De abrir", "Escada doméstica, com plataforma")))
    desnivel: medida("Altura entre os andares", 2.8, 0.5, 4)
    degraus: IntProperty(name="Degraus", default=16, min=3, max=30)
    piso: medida("Profundidade do degrau", 0.28, 0.2, 0.4)
    largura: medida("Largura", 0.9, 0.6, 1.6)
    raio: medida("Raio", 0.8, 0.6, 1.4)
    voltas: FloatProperty(name="Voltas", default=1.0, min=0.4, max=1.5)
    estrutura: EnumProperty(name="Estrutura", items=(
        ('VAZADA', "Vazada", "Degraus sobre vigas de metal"), ('MACICA', "Maciça", "De alvenaria")))
    guarda: EnumProperty(name="Guarda-corpo", items=(
        ('BARRAS', "Barras", ""), ('VIDRO', "Vidro", ""), ('SEM', "Sem", "")))
    lados: EnumProperty(name="Lado", items=(
        ('DIREITA', "Direito", ""), ('ESQUERDA', "Esquerdo", ""), ('DOIS', "Os dois", "")))
    altura: medida("Altura da plataforma", 1.0, 0.5, 2.0)
    degraus_abrir: IntProperty(name="Degraus", default=4, min=2, max=8)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_corpo: prop_cor((0.72, 0.71, 0.68, 1.0), "Cor da alvenaria")
    cor_metal: prop_cor((0.03, 0.03, 0.033, 1.0), "Cor do metal")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        if self.tipo == 'ABRIR':
            return (("Escada", ("tipo", "altura", "degraus_abrir")),)
        if self.tipo == 'CARACOL':
            return (("Escada", ("tipo", "desnivel", "degraus", "raio", "voltas")),
                    ("Guarda-corpo", ("guarda",)))
        lados = ("lados",) if self.guarda != 'SEM' else ()
        return (("Escada", ("tipo", "estrutura", "desnivel", "degraus", "piso", "largura")),
                ("Guarda-corpo", ("guarda", *lados)))

    @property
    def acabamento(self):
        if self.tipo == 'ABRIR':
            return ("suavizacao",)
        corpo = ("cor_corpo",) if self.tipo == 'RETA' and self.estrutura == 'MACICA' else ()
        return (*super().acabamento, *corpo, "cor_metal")

    def gerar(self):
        m = Montagem()
        if self.tipo == 'RETA':
            criar_reta(m, self.estrutura, self.desnivel, self.degraus, self.piso, self.largura,
                       self.guarda, self.lados)
        elif self.tipo == 'CARACOL':
            criar_caracol(m, self.desnivel, self.degraus, self.raio, self.voltas, self.guarda)
        else:
            criar_de_abrir(m, self.altura, self.degraus_abrir, 0.46)
        return m.terminar()

    def materiais(self):
        borracha = criar_material("Borracha", (0.02, 0.02, 0.022, 1.0), rugosidade=0.8)
        if self.tipo == 'ABRIR':
            metal = criar_material("Alumínio", (0.7, 0.7, 0.71, 1.0), metalico=1.0, rugosidade=0.35)
            return [metal, metal, metal, metal, borracha]
        return [self.materiais_de_madeira()[0],
                criar_material("Alvenaria", self.cor_corpo, rugosidade=0.85),
                criar_material("Metal", self.cor_metal, metalico=0.5, rugosidade=0.4),
                criar_vidro_plano("Vidro"), borracha]
