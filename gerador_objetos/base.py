# SPDX-License-Identifier: GPL-3.0-or-later
"""O que todos os objetos têm em comum: operador, painel e material."""

import bpy
from bpy.props import FloatProperty, FloatVectorProperty, IntProperty
from bpy_extras.object_utils import AddObjectHelper, object_data_add

from . import texturas


def medida(nome, padrao, minimo, sugerido, descricao=""):
    """Propriedade de comprimento, em metros."""
    return FloatProperty(name=nome, description=descricao, default=padrao, min=minimo,
                         soft_max=sugerido, max=10, unit='LENGTH')


def prop_cor(padrao, nome="Cor"):
    return FloatVectorProperty(name=nome, subtype='COLOR', size=4, min=0, max=1,
                               default=padrao)


def criar_material(nome, cor, metalico=0.0, rugosidade=0.2, transmissao=0.0,
                   emissao=0.0, ior=1.5):
    material = bpy.data.materials.new(nome)
    if material.node_tree is None:  # antes do Blender 5.0
        material.use_nodes = True
    material.diffuse_color = cor
    material.metallic = metalico
    material.roughness = rugosidade
    if transmissao:
        material.use_raytrace_refraction = True  # vidro no EEVEE
    for no in material.node_tree.nodes:
        if no.type == 'BSDF_PRINCIPLED':
            no.inputs["Base Color"].default_value = cor
            no.inputs["Metallic"].default_value = metalico
            no.inputs["Roughness"].default_value = rugosidade
            no.inputs["Transmission Weight"].default_value = transmissao
            no.inputs["IOR"].default_value = ior
            if emissao:
                no.inputs["Emission Color"].default_value = cor
                no.inputs["Emission Strength"].default_value = emissao
    return material


def criar_madeira(nome, cor, veio='X'):
    """Madeira com veios ao longo do eixo dado."""
    material = criar_material(nome, cor, rugosidade=0.45)
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')

    coordenadas = nos.new('ShaderNodeTexCoord')
    escala = nos.new('ShaderNodeMapping')
    escala.inputs["Scale"].default_value = [1.5 if eixo == veio else 28 for eixo in 'XYZ']
    ruido = nos.new('ShaderNodeTexNoise')
    ruido.inputs["Scale"].default_value = 1.0
    ruido.inputs["Detail"].default_value = 6.0
    ruido.inputs["Distortion"].default_value = 0.6
    cores = nos.new('ShaderNodeValToRGB')
    cores.color_ramp.elements[0].position = 0.35
    cores.color_ramp.elements[0].color = (*(c * 0.45 for c in cor[:3]), 1.0)
    cores.color_ramp.elements[1].position = 0.65
    cores.color_ramp.elements[1].color = cor
    for i, no in enumerate((cores, ruido, escala, coordenadas)):
        no.location = (principal.location.x - 300 - 200 * i, principal.location.y)

    ligar(coordenadas.outputs["Object"], escala.inputs["Vector"])
    ligar(escala.outputs["Vector"], ruido.inputs["Vector"])
    ligar(ruido.outputs[0], cores.inputs[0])
    ligar(cores.outputs["Color"], principal.inputs["Base Color"])
    return material


class ObjetoBase(AddObjectHelper):
    """Base dos operadores. Cada objeto define bl_idname, bl_label, cor,
    grupos e gerar()."""
    bl_options = {'REGISTER', 'UNDO'}

    icone = 'MESH_CUBE'  # ícone no menu
    grupos = ()  # painel: (título, (nomes das propriedades)), ...
    metalico = 0.0
    rugosidade = 0.2
    transmissao = 0.0  # 1 para vidro
    acabamento = ("suavizacao", "cor")  # última parte do painel
    veios = None  # eixo do veio de cada material, nos objetos que usam texturas

    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=2, min=0, max=4)

    def gerar(self):
        """Devolve (vértices, faces) em metros, com o objeto apoiado em Z = 0.

        Um objeto com vários materiais devolve também o índice do material de cada
        face, na ordem de materiais()."""
        raise NotImplementedError

    def materiais(self):
        return [criar_material(self.bl_label, self.cor, self.metalico, self.rugosidade,
                               self.transmissao)]

    def texturizar(self, material, nome, brilho=1.0, relevo=1.0):
        """Aplica uma textura da pasta de texturas; sem ela, o material fica como está."""
        if nome != 'COR' and not texturas.aplicar(material, nome, brilho, relevo):
            self.avisar_sem_textura(nome)
        return material

    def avisar_sem_textura(self, nome):
        self.report({'INFO'}, f"Textura {nome} não encontrada em "
                              f"{texturas.pasta_de_texturas() or 'nenhuma pasta'}; usei só a cor")

    def completar(self, context, objeto):
        """Passo opcional depois de criar o objeto, como acrescentar luzes."""

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        verts, faces, *indices = self.gerar()
        nome = self.bl_label

        malha = bpy.data.meshes.new(nome)
        malha.from_pydata(verts, [], faces)
        malha.polygons.foreach_set("use_smooth", [True] * len(malha.polygons))
        for material in self.materiais():
            malha.materials.append(material)
        if indices:
            malha.polygons.foreach_set("material_index", indices[0])
        malha.update()
        if self.veios:
            texturas.criar_uv(malha, self.veios)

        objeto = object_data_add(context, malha, operator=self)
        if self.suavizacao:
            mod = objeto.modifiers.new("Suavização", 'SUBSURF')
            mod.levels = self.suavizacao
            mod.render_levels = max(self.suavizacao, 2)
        self.completar(context, objeto)
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        for titulo, nomes in (
            *self.grupos,
            ("Acabamento", self.acabamento),
            ("Posição", ("align", "location", "rotation")),
        ):
            coluna = layout.column(align=True)
            coluna.label(text=titulo)
            for nome in nomes:
                coluna.prop(self, nome)


class ObjetoDeMadeira(ObjetoBase):
    """Base dos móveis de madeira, com textura ou só cor."""
    madeira: texturas.prop_textura("Madeira", texturas.MADEIRAS)

    @property
    def acabamento(self):
        return ("madeira", "suavizacao", *(("cor",) if self.madeira == 'COR' else ()))

    def materiais_de_madeira(self):
        """Três materiais, com o veio ao longo de X, de Y e de Z."""
        if self.madeira != 'COR' and texturas.procurar(self.madeira):
            # O mapa UV já segue o veio de cada peça, então um material serve para todas.
            madeira = criar_material("Madeira", self.cor, rugosidade=0.45)
            return [self.texturizar(madeira, self.madeira, 0.8, 0.6)] * 3
        if self.madeira != 'COR':
            self.avisar_sem_textura(self.madeira)
        return [criar_madeira("Madeira", self.cor, veio) for veio in 'XYZ']
