# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_tecido, medida, prop_cor
from ..geometria import caixa, caixa_dividida, juntar
from ..rotacao import girar

FUNDO, DESENHO = range(2)


def dividir(meio, cortes, canto):
    """Posições de -meio a meio, com linhas de apoio perto das pontas."""
    pontos = {-meio, -meio + canto, meio - canto, meio}
    pontos.update(c for c in cortes if abs(c) < meio - canto * 1.5)
    return sorted(pontos)


def retangular(comprimento, largura, esp, estilo, faixa, franja):
    mx, my = comprimento / 2, largura / 2
    canto = min(esp * 0.4, my * 0.1)
    faixa = min(faixa, my * 0.3)
    if estilo == 'LISTRAS':
        n = max(1, round(comprimento / faixa / 2)) * 2 + 1
        cortes_x, cortes_y = [-mx + comprimento * i / n for i in range(1, n)], []
    else:
        cortes_x = [s * (mx - faixa * k) for s in (-1, 1) for k in (0.6, 1.6, 2.0, 2.3)]
        cortes_y = [s * (my - faixa * k) for s in (-1, 1) for k in (0.6, 1.6, 2.0, 2.3)]

    def desenho(x, y):
        if estilo == 'LISTRAS':
            return int((x + mx) / comprimento * n) % 2
        d = min(mx - abs(x), my - abs(y)) / faixa  # distância até a beira
        return int(estilo == 'BORDA' and (0.6 < d < 1.6 or 2.0 < d < 2.3))

    verts, faces = caixa_dividida([dividir(mx, cortes_x, canto), dividir(my, cortes_y, canto),
                                   [0.0, esp * 0.3, esp * 0.7, esp]])
    cores = []
    for face in faces:
        x, y = (sum(verts[i][k] for i in face) / 4 for k in (0, 1))
        cores.append(desenho(x, y))
    partes = [(verts, faces, cores)]
    if franja > 0:
        n = max(4, min(150, round(largura / 0.022)))
        passo = largura / n
        for s in (-1, 1):
            for i in range(n):
                y = -my + passo * (i + 0.5)
                # Cada fio tem um comprimento um pouco diferente.
                x = mx + franja * (0.88 + 0.12 * ((i * 7 + s) % 5) / 4)
                a, b = sorted((s * (mx - canto), s * x))
                partes.append((*caixa((a, y - passo * 0.3, 0.0), (b, y + passo * 0.3, esp * 0.45),
                                      esp * 0.1), FUNDO))
    return juntar(partes)


def redondo(diametro, esp, estilo, faixa):
    raio = diametro / 2
    canto = min(esp * 0.4, raio * 0.05)
    faixa = min(faixa, raio * 0.3)
    if estilo == 'LISTRAS':
        n = max(2, round(raio / faixa))
        cortes = [raio * i / n for i in range(1, n)]
    else:
        cortes = [raio - faixa * k for k in (2.3, 2.0, 1.6, 0.6)]
    cortes = [c for c in cortes if raio * 0.12 < c < raio - canto * 2.5]
    perfil = [(raio * 0.1, 0.0), (raio - canto, 0.0), (raio, canto), (raio, esp - canto),
              (raio - canto, esp), *((c, esp) for c in reversed(cortes)), (raio * 0.1, esp)]
    lados = 72
    verts, faces = girar(perfil, lados)
    cores = []
    for i in range(len(faces) - 2):
        linha = i // lados
        r = (perfil[linha][0] + perfil[linha + 1][0]) / 2
        if linha == 0:
            cores.append(FUNDO)
        elif estilo == 'LISTRAS':
            cores.append(int(r / raio * n) % 2)
        else:
            d = (raio - r) / faixa
            cores.append(int(estilo == 'BORDA' and (0.6 < d < 1.6 or 2.0 < d < 2.3)))
    return verts, faces, [*cores, FUNDO, FUNDO]


class MESH_OT_objetos_tapete(ObjetoBase, bpy.types.Operator):
    """Adiciona um tapete na posição do cursor 3D"""
    bl_idname = "mesh.objetos_tapete"
    bl_label = "Tapete"

    icone = 'MESH_PLANE'

    formato: EnumProperty(name="Formato", items=(
        ('RETANGULAR', "Retangular", ""), ('REDONDO', "Redondo", "")))
    estilo: EnumProperty(name="Desenho", items=(
        ('BORDA', "Com borda", "Faixas acompanhando a beira"),
        ('LISTRAS', "Listrado", ""), ('LISO', "Liso", "")))
    comprimento: medida("Comprimento", 2.4, 0.3, 4)
    largura: medida("Largura", 1.7, 0.3, 3)
    diametro: medida("Diâmetro", 2.0, 0.3, 4)
    espessura: medida("Espessura", 0.012, 0.003, 0.05)
    faixa: medida("Largura das faixas", 0.1, 0.02, 0.4)
    franja: BoolProperty(name="Franja", description="Fios nas duas pontas", default=True)
    cor: prop_cor((0.6, 0.55, 0.46, 1.0))
    cor_desenho: prop_cor((0.1, 0.16, 0.2, 1.0), "Cor do desenho")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=0, min=0, max=3)

    @property
    def grupos(self):
        medidas = ["formato"]
        medidas += ["diametro"] if self.formato == 'REDONDO' else ["comprimento", "largura"]
        desenho = ["estilo"] + (["faixa"] if self.estilo != 'LISO' else [])
        if self.formato == 'RETANGULAR':
            desenho.append("franja")
        return (("Tapete", (*medidas, "espessura")), ("Desenho", desenho))

    @property
    def acabamento(self):
        return ("cor", *(("cor_desenho",) if self.estilo != 'LISO' else ()), "suavizacao")

    def gerar(self):
        if self.formato == 'REDONDO':
            return redondo(self.diametro, self.espessura, self.estilo, self.faixa)
        return retangular(self.comprimento, self.largura, self.espessura, self.estilo, self.faixa,
                          0.06 if self.franja else 0.0)

    def materiais(self):
        return [criar_tecido("Tapete", self.cor, 220.0),
                criar_tecido("Desenho do tapete", self.cor_desenho, 220.0)]
