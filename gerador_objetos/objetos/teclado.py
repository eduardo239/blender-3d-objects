# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem
from ..geometria import anel_retangular, caixa

CORPO, TECLA, DESTAQUE, LUZ = range(4)
PASSO = 0.01905  # distância entre teclas de um teclado de verdade

# Cada fileira, de trás para a frente: largura das teclas, em unidades. Negativo é espaço.
FILEIRAS = (
    (1, -1, 1, 1, 1, 1, -0.5, 1, 1, 1, 1, -0.5, 1, 1, 1, 1),
    (1,) * 13 + (2,),
    (1.5, *(1,) * 12, 1.5),
    (1.75, *(1,) * 11, 2.25),
    (1.25, *(1,) * 11, 2.75),
    (1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25),
)
SETAS = ((1, 1, 1), (1, 1, 1), (1, 1, 1), (), (-1, 1), (1, 1, 1))
NUMEROS = ((), (1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1), (2, 1, 1))


def dispor(completo):
    """Teclas como (x, linha, largura, destaque), em unidades, e a largura total."""
    teclas = []
    blocos = [(0.0, FILEIRAS)]
    total = 15.0
    if completo:
        blocos += [(15.25, SETAS), (18.5, NUMEROS)]
        total = 22.5
    for inicio, fileiras in blocos:
        for linha, larguras in enumerate(fileiras):
            x = inicio
            for i, w in enumerate(larguras):
                if w > 0:
                    # Esc e Enter ganham a cor de destaque.
                    destaque = inicio == 0 and ((linha == 0 and i == 0)
                                                or (linha == 3 and i == len(larguras) - 1))
                    teclas.append((x, linha, w, destaque))
                x += abs(w)
    return teclas, total


def criar_geometria(completo, escala, perfil, fio, comprimento_fio):
    passo = PASSO * escala
    teclas, total = dispor(completo)
    borda = 0.007 * escala
    larg, prof = total * passo + 2 * borda, 6.25 * passo + 2 * borda
    alta = perfil == 'MECANICO'
    base = (0.018 if alta else 0.007) * escala
    alto = (0.0095 if alta else 0.0025) * escala
    m = Montagem()

    # Corpo, um pouco mais alto atrás.
    inclina = 0.06

    def subir(y):
        return (y + prof / 2) * inclina

    def corpo(folga, z, em_cima):
        pontos = anel_retangular(0.0, 0.0, larg / 2 - folga, prof / 2 - folga, 0.006 * escala, 0.0)
        return [(x, y, z + (subir(y) if em_cima else 0.0)) for x, y, _ in pontos]

    c = 0.0012 * escala
    m.aneis([corpo(prof * 0.3, 0.0, False), corpo(c, 0.0, False), corpo(0.0, c, False),
             corpo(0.0, base - c, True), corpo(c, base, True),
             corpo(prof * 0.3, base, True)], CORPO)

    # Teclas: mais estreitas em cima.
    folga = 0.0009 * escala
    for x, linha, w, destaque in teclas:
        x0 = -larg / 2 + borda + x * passo + folga
        x1 = x0 + w * passo - 2 * folga
        y1 = prof / 2 - borda - linha * passo - (0.25 * passo if linha else 0.0) - folga
        y0 = y1 - passo + 2 * folga
        z0 = base + subir((y0 + y1) / 2) - 0.0008 * escala
        verts, faces = caixa((x0, y0, z0), (x1, y1, z0 + alto), 0.0011 * escala)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        aperta = (0.0022 if alta else 0.0003) * escala
        fx, fy = aperta / ((x1 - x0) / 2), aperta / ((y1 - y0) / 2)
        novos = []
        for a, b, h in verts:
            t = (h - z0) / alto
            novos.append((a - (a - cx) * fx * t, b - (b - cy) * fy * t, h + (b - cy) * inclina))
        m.partes.append((novos, faces, DESTAQUE if destaque else TECLA))

    # Luzinhas no canto direito, atrás, só no completo.
    if completo:
        for i in range(3):
            x = larg / 2 - borda - passo * (0.8 + i * 1.1)
            y = prof / 2 - borda - passo * 0.5
            m.disco([(0.0004, -0.0003), (0.0011, -0.0003), (0.0011, 0.0004), (0.0004, 0.0004)], x,
                    y, base + subir(y), LUZ, lados=12)
    if fio:
        r = 0.0018
        n = comprimento_fio
        y = prof / 2 - 0.003
        m.haste([(0.0, y, r), (0.004, y + n * 0.3, r), (-0.012, y + n * 0.65, r), (0.0, y + n, r)],
                (0.0, 0.0, 1.0), r * 2, r * 2, CORPO, 6)
    return m.terminar()


class MESH_OT_objetos_teclado(ObjetoBase, bpy.types.Operator):
    """Adiciona um teclado, com a frente virada para -Y"""
    bl_idname = "mesh.objetos_teclado"
    bl_label = "Teclado"

    icone = 'MESH_GRID'
    acabamento = ("cor", "cor_teclas", "cor_destaque", "suavizacao")

    formato: EnumProperty(name="Formato", items=(
        ('COMPLETO', "Completo", "Com setas e teclado numérico"),
        ('COMPACTO', "Compacto", "Só as letras e os números de cima")))
    perfil: EnumProperty(name="Teclas", items=(
        ('MECANICO', "Altas", "Como em um teclado mecânico"),
        ('BAIXO', "Baixas", "Como em um teclado fino")))
    escala: FloatProperty(name="Escala", default=1.0, min=0.5, max=2.0)
    fio: BoolProperty(name="Com fio", default=False)
    comprimento_fio: medida("Comprimento do fio", 0.25, 0.05, 1)
    cor: prop_cor((0.035, 0.036, 0.04, 1.0), "Cor do corpo")
    cor_teclas: prop_cor((0.11, 0.115, 0.125, 1.0), "Cor das teclas")
    cor_destaque: prop_cor((0.75, 0.2, 0.05, 1.0), "Cor do Esc e do Enter")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)

    @property
    def grupos(self):
        return (("Teclado", ("formato", "perfil", "escala", "fio",
                             *(("comprimento_fio",) if self.fio else ()))),)

    def gerar(self):
        return criar_geometria(self.formato == 'COMPLETO', self.escala, self.perfil, self.fio,
                               self.comprimento_fio)

    def materiais(self):
        return [
            criar_material("Corpo do teclado", self.cor, rugosidade=0.45),
            criar_material("Teclas", self.cor_teclas, rugosidade=0.55),
            criar_material("Teclas de destaque", self.cor_destaque, rugosidade=0.55),
            criar_material("Luz do teclado", (0.3, 1.0, 0.4, 1.0), emissao=2.0),
        ]
