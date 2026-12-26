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


def criar_tecido(nome, cor, trama=900.0):
    """Tecido fosco, com a trama em relevo."""
    material = criar_material(nome, cor, rugosidade=0.95)
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')
    principal.inputs["Sheen Weight"].default_value = 0.25
    coordenadas = nos.new('ShaderNodeTexCoord')
    ruido = nos.new('ShaderNodeTexNoise')
    ruido.inputs["Scale"].default_value = trama
    ruido.inputs["Detail"].default_value = 2.0
    relevo = nos.new('ShaderNodeBump')
    relevo.inputs["Strength"].default_value = 0.5
    relevo.inputs["Distance"].default_value = 0.6 / trama
    cores = nos.new('ShaderNodeValToRGB')
    for ponto, posicao, brilho in zip(cores.color_ramp.elements, (0.3, 0.7), (0.75, 1.15)):
        ponto.position = posicao
        ponto.color = (*(min(c * brilho, 1.0) for c in cor[:3]), 1.0)
    x, y = principal.location
    for no, dx, dy in ((coordenadas, -900, 0), (ruido, -700, 0), (cores, -400, 100),
                       (relevo, -300, -300)):
        no.location = (x + dx, y + dy)
    ligar(coordenadas.outputs["Object"], ruido.inputs["Vector"])
    ligar(ruido.outputs[0], cores.inputs[0])
    ligar(cores.outputs["Color"], principal.inputs["Base Color"])
    ligar(ruido.outputs[0], relevo.inputs["Height"])
    ligar(relevo.outputs["Normal"], principal.inputs["Normal"])
    return material


def criar_tecido_fino(nome, cor, passa=0.5, furos=0.0):
    """Tecido que deixa a luz atravessar, como o de cortina e de cúpula de abajur.

    passa é quanto de luz atravessa e furos é quanto dá para ver do outro lado."""
    material = criar_tecido(nome, cor)
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')
    saida = next(no for no in nos if no.type == 'OUTPUT_MATERIAL')
    x, y = saida.location
    ultimo = principal.outputs[0]
    for tipo, quanto, tom in (('ShaderNodeBsdfTranslucent', passa, cor),
                              ('ShaderNodeBsdfTransparent', furos, (1.0, 1.0, 1.0, 1.0))):
        if not quanto:
            continue
        luz, mistura = nos.new(tipo), nos.new('ShaderNodeMixShader')
        luz.inputs[0].default_value = tom
        luz.location, mistura.location = (x - 200, y - 200), (x, y)
        mistura.inputs[0].default_value = quanto
        ligar(ultimo, mistura.inputs[1])
        ligar(luz.outputs[0], mistura.inputs[2])
        ultimo = mistura.outputs[0]
        x += 200
    saida.location = (x, y)
    ligar(ultimo, saida.inputs["Surface"])
    return material


def criar_vidro_plano(nome, cor=(1.0, 1.0, 1.0, 1.0)):
    """Vidro de porta e janela, que deixa a luz passar sem fazer sombra."""
    material = criar_material(nome, cor, rugosidade=0.0, transmissao=1.0, ior=1.45)
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')
    saida = next(no for no in nos if no.type == 'OUTPUT_MATERIAL')
    raio = nos.new('ShaderNodeLightPath')
    livre = nos.new('ShaderNodeBsdfTransparent')
    mistura = nos.new('ShaderNodeMixShader')
    x, y = saida.location
    raio.location, livre.location, mistura.location = (x - 200, y + 400), (x - 200, y - 200), (x, y)
    saida.location = (x + 200, y)
    ligar(raio.outputs["Is Shadow Ray"], mistura.inputs[0])
    ligar(principal.outputs[0], mistura.inputs[1])
    ligar(livre.outputs[0], mistura.inputs[2])
    ligar(mistura.outputs[0], saida.inputs["Surface"])
    return material


def criar_arte(nome, paleta, semente, escala=3.0, emissao=0.0):
    """Pintura abstrata: manchas de cor chapada, diferentes para cada semente."""
    material = criar_material(nome, paleta[0], rugosidade=0.8)
    nos, ligar = material.node_tree.nodes, material.node_tree.links.new
    principal = next(no for no in nos if no.type == 'BSDF_PRINCIPLED')
    coordenadas = nos.new('ShaderNodeTexCoord')
    mapa = nos.new('ShaderNodeMapping')
    mapa.inputs["Location"].default_value = (semente * 7.3, semente * 3.1, semente * 5.7)
    ruido = nos.new('ShaderNodeTexNoise')
    ruido.inputs["Scale"].default_value = escala
    ruido.inputs["Detail"].default_value = 0.0
    ruido.inputs["Distortion"].default_value = 0.8
    cores = nos.new('ShaderNodeValToRGB')
    rampa = cores.color_ramp
    rampa.interpolation = 'CONSTANT'
    while len(rampa.elements) < len(paleta):
        rampa.elements.new(0.5)
    for i, cor in enumerate(paleta):
        rampa.elements[i].position = 0.0 if i == 0 else 0.3 + 0.4 * i / len(paleta)
        rampa.elements[i].color = cor
    x, y = principal.location
    for i, no in enumerate((cores, ruido, mapa, coordenadas)):
        no.location = (x - 300 - 200 * i, y)
    ligar(coordenadas.outputs["Object"], mapa.inputs["Vector"])
    ligar(mapa.outputs["Vector"], ruido.inputs["Vector"])
    ligar(ruido.outputs[0], cores.inputs[0])
    ligar(cores.outputs["Color"], principal.inputs["Base Color"])
    if emissao:
        ligar(cores.outputs["Color"], principal.inputs["Emission Color"])
        principal.inputs["Emission Strength"].default_value = emissao
    return material


def criar_malha(nome, geometria, materiais, veios=None):
    """Malha do Blender a partir de (vértices, faces[, material de cada face])."""
    verts, faces, *indices = geometria
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(verts, [], faces)
    malha.polygons.foreach_set("use_smooth", [True] * len(malha.polygons))
    for material in materiais:
        malha.materials.append(material)
    if indices:
        malha.polygons.foreach_set("material_index", indices[0])
    malha.update()
    if veios:
        texturas.criar_uv(malha, veios)
    return malha


def prender(objeto, novo, local, giro=0.0):
    """Coloca um objeto novo na cena, preso a outro."""
    for colecao in objeto.users_collection:
        colecao.objects.link(novo)
    novo.parent = objeto
    novo.location = local
    novo.rotation_euler.z = giro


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
        geometria = self.gerar()
        malha = criar_malha(self.bl_label, geometria, self.materiais(), self.veios)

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
