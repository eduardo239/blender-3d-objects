# SPDX-License-Identifier: GPL-3.0-or-later
"""Texturas do Poly Haven, lidas de uma pasta do computador.

As imagens não fazem parte do plugin. A pasta é escolhida nas preferências dele e pode
ter subpastas. Os arquivos são reconhecidos pelo nome que têm no Poly Haven, como
coated_pine_diff_1k.jpg. Quando a textura não é encontrada, o objeto fica só com a cor."""

import os
import re
from math import pi

import bpy
from bpy.props import EnumProperty, StringProperty

PASTA_PADRAO = "D:\\textures"

# Nome no Poly Haven, nome no painel e lado da imagem, em metros. Os veios da madeira
# correm na horizontal da imagem.
MADEIRAS = (
    ("plywood", "Madeira mel", 1.2),
    ("coated_pine", "Pinho com nós", 1.2),
    ("silver_oak_veneer_01", "Carvalho claro", 1.2),
    ("bamboo_veneer", "Bambu", 1.0),
    ("white_maple_veneer", "Bordo claro", 1.2),
    ("angli_veneer", "Angelim rosado", 1.2),
    ("wood_table", "Rústica escura", 1.2),
)
PEDRAS = (
    ("gravel_embedded_concrete_02", "Pedra salpicada", 0.9),
    ("granular_concrete", "Pedra cinza", 0.9),
    ("gravel_concrete", "Cimento claro", 1.5),
    ("gravel_concrete_03", "Cimento escuro", 1.8),
    ("marble_01", "Mármore em placas", 1.6),
    ("granite_tile", "Granito em placas", 3.0),
)
PISOS = (
    ("laminate_floor_02", "Laminado claro", 1.3),
    ("laminate_floor_03", "Laminado mel", 2.0),
    ("wood_floor", "Assoalho escuro", 1.6),
    ("laminate_floor", "Taquinhos", 2.0),
    ("interior_tiles", "Cerâmica na diagonal", 1.8),
    ("floor_tiles_06", "Xadrez", 1.6),
    ("floor_tiles_04", "Pedra bege", 2.0),
    ("tiled_floor_001", "Cerâmica ferrugem", 2.0),
    ("square_tiles_03", "Pastilha", 0.9),
    ("patterned_terracotta_tiling", "Ladrilho terracota", 1.4),
    ("marble_01", "Mármore em placas", 1.6),
    ("granite_tile", "Granito em placas", 3.0),
)
PAREDES = (
    ("painted_plaster_wall", "Reboco claro", 2.0),
    ("white_stucco_02", "Grafiato branco", 1.5),
    ("blue_plaster_wall", "Massa azul", 2.0),
    ("red_brick", "Tijolo à vista", 1.35),
    ("brick_wall_10", "Tijolo escuro", 1.4),
    ("long_white_tiles", "Azulejo branco", 1.5),
    ("rounded_square_tiled_wall", "Pastilha", 1.0),
)
TETOS = (
    ("painted_plaster_wall", "Reboco claro", 2.0),
    ("white_stucco_02", "Grafiato branco", 1.5),
    ("hinoki_planks", "Forro de madeira", 1.6),
)
TAMANHOS = {nome: tamanho
            for nome, _, tamanho in MADEIRAS + PEDRAS + PISOS + PAREDES + TETOS}
# Imagens em que as tábuas correm na vertical.
EM_PE = {"laminate_floor_03", "wood_floor"}

ARQUIVO = re.compile(r"(.+)_(diff|diffuse|rough|nor_gl)_\d+k\.(jpg|jpeg|png|exr)$", re.I)
_indices = {}  # pasta: {nome: {tipo: caminho}}


def prop_textura(nome, texturas, padrao=None):
    itens = [(t, rotulo, f"Textura {t}, do Poly Haven") for t, rotulo, _ in texturas]
    itens.append(('COR', "Só cor", "Sem imagem, com a cor escolhida"))
    return EnumProperty(name=nome, items=itens, default=padrao or itens[0][0])


def pasta_de_texturas():
    addon = bpy.context.preferences.addons.get(__package__)
    pasta = addon.preferences.pasta_texturas if addon else PASTA_PADRAO
    return bpy.path.abspath(pasta) if pasta else ""


def procurar(nome):
    """Imagens de uma textura: {'diff': caminho, 'rough': ..., 'nor_gl': ...}."""
    pasta = pasta_de_texturas()
    if nome not in _indices.get(pasta, {}):
        # Lê a pasta de novo quando algo falta, pois ela pode ter mudado.
        indice = _indices[pasta] = {}
        for raiz, _, arquivos in os.walk(pasta) if pasta else ():
            for arquivo in arquivos:
                partes = ARQUIVO.match(arquivo)
                if partes:
                    tipo = partes[2].lower().replace("diffuse", "diff")
                    indice.setdefault(partes[1].lower(), {})[tipo] = os.path.join(raiz, arquivo)
    imagens = _indices[pasta].get(nome, {})
    if "diff" in imagens and all(os.path.isfile(caminho) for caminho in imagens.values()):
        return imagens
    _indices[pasta].pop(nome, None)
    return {}


def aplicar(material, nome, brilho=1.0, relevo=1.0):
    """Liga as imagens ao material, usando o mapa UV em metros. Diz se conseguiu.

    brilho multiplica a rugosidade: abaixo de 1, a superfície fica mais polida."""
    imagens = procurar(nome)
    if not imagens:
        return False
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')
    x, y = principal.location

    def novo(tipo, dx, dy):
        no = nos.new(tipo)
        no.location = (x + dx, y + dy)
        return no

    uv = novo('ShaderNodeUVMap', -1100, 0)
    escala = novo('ShaderNodeMapping', -900, 0)
    escala.inputs["Scale"].default_value = [1 / TAMANHOS[nome]] * 3
    if nome in EM_PE:
        escala.inputs["Rotation"].default_value[2] = pi / 2
    ligar(uv.outputs["UV"], escala.inputs["Vector"])

    def imagem(tipo, dy):
        no = novo('ShaderNodeTexImage', -650, dy)
        no.image = bpy.data.images.load(imagens[tipo], check_existing=True)
        if tipo != "diff":
            no.image.colorspace_settings.name = 'Non-Color'
        ligar(escala.outputs["Vector"], no.inputs["Vector"])
        return no.outputs["Color"]

    ligar(imagem("diff", 200), principal.inputs["Base Color"])
    if "rough" in imagens:
        conta = novo('ShaderNodeMath', -300, -100)
        conta.operation = 'MULTIPLY'
        conta.inputs[1].default_value = brilho
        ligar(imagem("rough", -100), conta.inputs[0])
        ligar(conta.outputs[0], principal.inputs["Roughness"])
    if "nor_gl" in imagens:
        normal = novo('ShaderNodeNormalMap', -300, -400)
        normal.inputs["Strength"].default_value = relevo
        ligar(imagem("nor_gl", -400), normal.inputs["Color"])
        ligar(normal.outputs["Normal"], principal.inputs["Normal"])
    return True


def criar_uv(malha, veios):
    """Mapa UV em metros, visto de frente em cada face, com U ao longo do veio.

    veios dá o eixo ('X', 'Y' ou 'Z') de cada material da malha."""
    camada = malha.uv_layers.new(name="UVMap")
    coordenadas = [tuple(vertice.co) for vertice in malha.vertices]
    uvs = [0.0] * (2 * len(malha.loops))
    for face in malha.polygons:
        normal = [abs(n) for n in face.normal]
        lado = normal.index(max(normal))
        u, v = (eixo for eixo in range(3) if eixo != lado)
        if veios[face.material_index] == 'XYZ'[v]:
            u, v = v, u
        for laco, vertice in zip(face.loop_indices, face.vertices):
            uvs[2 * laco] = coordenadas[vertice][u]
            uvs[2 * laco + 1] = coordenadas[vertice][v]
    camada.data.foreach_set("uv", uvs)


class GeradorPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    pasta_texturas: StringProperty(
        name="Pasta de texturas", subtype='DIR_PATH', default=PASTA_PADRAO,
        description="Onde estão as texturas baixadas do Poly Haven, com ou sem subpastas")

    def draw(self, context):
        self.layout.prop(self, "pasta_texturas")
