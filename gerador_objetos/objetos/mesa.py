# SPDX-License-Identifier: GPL-3.0-or-later
import bpy

from ..base import ObjetoBase, criar_madeira, medida, prop_cor
from ..geometria import caixa, juntar

# Os veios seguem o comprimento de cada peça.
MADEIRA_X, MADEIRA_Y, MADEIRA_Z = range(3)


def criar_geometria(comprimento, largura, altura, tampo_esp, perna, recuo, saia):
    meio_x, meio_y = comprimento / 2, largura / 2
    menor = min(meio_x, meio_y)
    tampo_esp = min(tampo_esp, altura * 0.2)
    perna = min(perna, menor * 0.4)
    recuo = min(recuo, menor * 0.4)
    baixo_tampo = altura - tampo_esp
    saia = min(saia, baixo_tampo * 0.4)
    canto = 0.004

    partes = [(*caixa((-meio_x, -meio_y, baixo_tampo), (meio_x, meio_y, altura),
                      min(tampo_esp * 0.25, 0.01)), MADEIRA_X)]

    # Pernas: o lado de fora é reto e o de dentro afina até o chão.
    fora_x, fora_y = meio_x - recuo, meio_y - recuo
    encaixe = tampo_esp * 0.3  # quanto as pernas entram no tampo
    for sx in (-1, 1):
        for sy in (-1, 1):
            verts, faces = caixa((-perna, -perna, 0), (0, 0, baixo_tampo + encaixe), canto,
                                 (baixo_tampo - saia,))
            novos = []
            for x, y, z in verts:
                afina = 0.6 + 0.4 * min(1.0, z / (baixo_tampo - saia))
                novos.append((sx * (fora_x + x * afina), sy * (fora_y + y * afina), z))
            if sx * sy < 0:  # o espelhamento inverte as faces
                faces = [tuple(reversed(face)) for face in faces]
            partes.append((novos, faces, MADEIRA_Z))

    # Saia: as quatro tábuas embaixo do tampo, com as pontas dentro das pernas.
    if saia > 0:
        tabua = perna * 0.35
        x, y = fora_x - perna * 0.5, fora_y - perna * 0.5
        z0, z1 = baixo_tampo - saia, baixo_tampo + encaixe * 0.5
        for s in (-1, 1):
            meio = s * y
            partes.append((*caixa((-x, meio - tabua / 2, z0), (x, meio + tabua / 2, z1),
                                  canto), MADEIRA_X))
            meio = s * x
            partes.append((*caixa((meio - tabua / 2, -y, z0), (meio + tabua / 2, y, z1),
                                  canto), MADEIRA_Y))
    return juntar(partes)


class MESH_OT_objetos_mesa(ObjetoBase, bpy.types.Operator):
    """Adiciona uma mesa de jantar na posição do cursor 3D"""
    bl_idname = "mesh.objetos_mesa"
    bl_label = "Mesa de jantar"

    grupos = (
        ("Mesa", ("comprimento", "largura", "altura", "tampo_esp")),
        ("Pernas", ("perna", "recuo", "saia")),
    )

    comprimento: medida("Comprimento", 1.6, 0.3, 4)
    largura: medida("Largura", 0.9, 0.3, 2)
    altura: medida("Altura", 0.75, 0.2, 1.2)
    tampo_esp: medida("Espessura do tampo", 0.035, 0.005, 0.12)
    perna: medida("Largura da perna", 0.07, 0.015, 0.2)
    recuo: medida("Recuo das pernas", 0.04, 0, 0.3,
                  "Distância entre a perna e a beira do tampo")
    saia: medida("Altura da saia", 0.08, 0, 0.2, "Tábuas embaixo do tampo (0 deixa sem)")
    cor: prop_cor((0.36, 0.18, 0.08, 1.0))

    def gerar(self):
        return criar_geometria(
            self.comprimento, self.largura, self.altura, self.tampo_esp, self.perna,
            self.recuo, self.saia)

    def materiais(self):
        return [criar_madeira("Madeira", self.cor, veio) for veio in 'XYZ']
