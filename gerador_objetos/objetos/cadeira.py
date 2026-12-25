# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from bpy.props import FloatProperty, IntProperty

from ..base import ObjetoBase, criar_madeira, criar_material, medida, prop_cor
from ..geometria import caixa, juntar

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, ESTOFADO = range(4)


def criar_geometria(largura, profundidade, assento_alt, encosto_alt, perna, estofado,
                    travessas, inclinacao):
    """A cadeira olha para -Y, com o encosto do lado +Y."""
    meio_x, meio_y = largura / 2, profundidade / 2
    perna = min(perna, min(meio_x, meio_y) * 0.35)
    estofado = min(estofado, assento_alt * 0.3)
    quadro = min(perna * 1.6, assento_alt * 0.25)  # altura das tábuas do assento
    topo_quadro = assento_alt - estofado
    total = assento_alt + encosto_alt
    canto = min(0.004, perna * 0.2)
    partes = []

    def inclinar(verts):
        """Joga para trás o que passa do assento e abre um pouco os pés de trás."""
        novos = []
        for x, y, z in verts:
            if z > assento_alt:
                y += inclinacao * (z - assento_alt) ** 1.2 * encosto_alt ** -0.2
            elif z < topo_quadro - quadro:
                y += 0.06 * (topo_quadro - quadro - z)
            novos.append((x, y, z))
        return novos

    for s in (-1, 1):
        x0, x1 = sorted((s * meio_x, s * (meio_x - perna)))
        partes.append((*caixa((x0, -meio_y, 0), (x1, -meio_y + perna, topo_quadro), canto),
                       MADEIRA_Z))
        cortes = [topo_quadro - quadro] + [assento_alt + encosto_alt * i / 6 for i in range(6)]
        verts, faces = caixa((x0, meio_y - perna, 0), (x1, meio_y, total), canto, cortes)
        partes.append((inclinar(verts), faces, MADEIRA_Z))

    # Quadro do assento, com as pontas dentro das pernas.
    tabua = perna * 0.5
    x, y = meio_x - perna / 2, meio_y - perna / 2
    z0, z1 = topo_quadro - quadro, topo_quadro - canto
    for s in (-1, 1):
        partes.append((*caixa((-x, s * y - tabua / 2, z0), (x, s * y + tabua / 2, z1), canto),
                       MADEIRA_X))
        partes.append((*caixa((s * x - tabua / 2, -y, z0), (s * x + tabua / 2, y, z1), canto),
                       MADEIRA_Y))

    # Assento estofado, apoiado no quadro e encostado nos pés de trás.
    partes.append((*caixa((-meio_x, -meio_y - perna * 0.2, topo_quadro - canto * 2),
                          (meio_x, meio_y - perna * 1.05, assento_alt), estofado * 0.45),
                   ESTOFADO))

    # Travessas do encosto; a de cima é mais alta.
    passo = encosto_alt / (travessas + 0.5)
    for i in range(travessas):
        z1 = total - perna * 0.4 - passo * i
        z0 = z1 - passo * (0.62 if i == 0 else 0.45)
        meio = meio_y - perna / 2
        verts, faces = caixa((-x, meio - tabua / 2, z0), (x, meio + tabua / 2, z1), canto,
                             ((z0 + z1) / 2,))
        partes.append((inclinar(verts), faces, MADEIRA_X))
    return juntar(partes)


class MESH_OT_objetos_cadeira(ObjetoBase, bpy.types.Operator):
    """Adiciona uma cadeira na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cadeira"
    bl_label = "Cadeira"

    grupos = (
        ("Assento", ("largura", "profundidade", "assento_alt", "estofado", "cor_estofado")),
        ("Encosto", ("encosto_alt", "travessas", "inclinacao")),
        ("Pernas", ("perna",)),
    )

    largura: medida("Largura", 0.44, 0.15, 1)
    profundidade: medida("Profundidade", 0.44, 0.15, 1)
    assento_alt: medida("Altura do assento", 0.46, 0.1, 0.9)
    estofado: medida("Espessura do estofado", 0.045, 0.01, 0.15)
    encosto_alt: medida("Altura do encosto", 0.46, 0.1, 1)
    travessas: IntProperty(
        name="Travessas", description="Tábuas do encosto", default=3, min=1, max=8)
    inclinacao: FloatProperty(
        name="Inclinação", description="Quanto o encosto vai para trás",
        default=0.16, min=0, max=0.5, subtype='FACTOR')
    perna: medida("Largura da perna", 0.036, 0.01, 0.1)
    cor_estofado: prop_cor((0.62, 0.56, 0.46, 1.0), "Cor do estofado")
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")

    def gerar(self):
        return criar_geometria(
            self.largura, self.profundidade, self.assento_alt, self.encosto_alt, self.perna,
            self.estofado, self.travessas, self.inclinacao)

    def materiais(self):
        return [*(criar_madeira("Madeira", self.cor, veio) for veio in 'XYZ'),
                criar_material("Estofado", self.cor_estofado, rugosidade=0.9)]
