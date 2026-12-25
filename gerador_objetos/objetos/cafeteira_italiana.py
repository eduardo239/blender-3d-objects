# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, exp, pi, sin

import bpy
from bpy.props import BoolProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..eletro import Montagem

CORPO, PRETO, METAL = range(3)


def octogono(raio, z):
    """Anel de oito lados retos, com as quinas marcadas. raio vai até o meio do lado."""
    anel = []
    for k in range(8):
        a = pi / 4 * k
        for lado in (-0.41, -0.3, 0.0, 0.3):  # a quina fica em 0,414
            anel.append((raio * (cos(a) - lado * sin(a)), raio * (sin(a) + lado * cos(a)), z))
    return anel


def criar_geometria(altura, diametro, alca_prof):
    raio = min(diametro / 2, altura * 0.4)
    alto = altura * 0.93  # sem o pegador da tampa
    cintura = raio * 0.8

    m = Montagem()
    # Caldeira, embaixo.
    c = raio * 0.04
    z1 = alto * 0.42
    linhas = [(raio * 0.4, 0.0), (raio - c, 0.0), (raio, c)]
    linhas += [(raio + (cintura - raio) * t, c + (z1 - c) * t) for t in (0.1, 0.5, 0.9)]
    linhas += [(cintura, z1), (cintura * 0.94, z1 + c), (cintura * 0.4, z1 + c)]
    m.aneis([octogono(r, z) for r, z in linhas], CORPO)

    # Rosca redonda na cintura.
    z2 = alto * 0.48
    m.disco([(cintura * 0.4, 0.0), (cintura * 0.98, 0.0), (cintura * 1.02, (z2 - z1) * 0.2),
             (cintura * 1.02, (z2 - z1) * 0.8), (cintura * 0.98, z2 - z1),
             (cintura * 0.4, z2 - z1)], 0.0, 0.0, z1 + c * 0.5, METAL, lados=40)

    # Jarra de cima, com o bico do lado -X.
    z3 = alto * 0.9
    topo = raio * 1.02
    baixo = z2 + c * 0.3
    linhas = [(cintura * 0.4, baixo), (cintura * 0.96, baixo), (cintura, baixo + c)]
    linhas += [(cintura + (topo - cintura) * t, baixo + c + (z3 - baixo - c) * t)
               for t in (0.15, 0.4, 0.6, 0.75, 0.88, 0.96, 1.0)]
    linhas += [(topo * 0.96, z3 + c * 0.2), (topo * 0.4, z3 + c * 0.2)]
    aneis = []
    for r, z in linhas:
        subida = max(0.0, (z - baixo) / (z3 - baixo) - 0.35) / 0.65
        anel = []
        for x, y, h in octogono(r, z):
            if x < 0 and r > cintura * 0.5:
                x -= raio * 0.7 * min(subida, 1.0) ** 1.4 * exp(-(y / (raio * 0.27)) ** 2)
            anel.append((x, y, h))
        aneis.append(anel)
    m.aneis(aneis, CORPO)

    # Tampa com pegador.
    z4 = alto
    zt = z3 + c * 0.1
    linhas = [(topo * 0.4, zt), (topo * 1.0, zt), (topo * 1.03, zt + c * 0.4),
              (topo * 1.0, zt + c)]
    linhas += [(topo * r, zt + c + (z4 - zt - c) * h)
               for r, h in ((0.75, 0.42), (0.45, 0.78), (0.2, 0.97), (0.1, 1.0))]
    m.aneis([octogono(r, z) for r, z in linhas], CORPO)
    p, sobe = raio * 0.17, altura - z4
    m.disco([(p * 0.4, -sobe * 0.15), (p * 0.7, -sobe * 0.15), (p * 0.62, sobe * 0.2),
             (p, sobe * 0.5), (p * 1.02, sobe * 0.75), (p * 0.8, sobe * 0.97), (p * 0.3, sobe)],
            0.0, 0.0, z4, PRETO, lados=20)
    # Dobradiça da tampa.
    d = raio * 0.12
    m.caixa((topo * 0.94, -d * 1.4, z3 - d * 0.8), (topo + d * 1.2, d * 1.4, zt + c + d * 0.5),
            CORPO, d * 0.2)

    # Alça: sai de perto da tampa, avança e desce.
    prof = max(raio * 0.5, altura * 0.12, min(alca_prof, altura * 0.45))
    x0 = topo + d * 0.5
    za = z3 - d * 0.2
    pontos = [(x0, 0.0, za - altura * 0.01), (x0 + prof * 0.45, 0.0, za + altura * 0.012),
              (x0 + prof * 0.85, 0.0, za - altura * 0.045), (x0 + prof, 0.0, za - altura * 0.17),
              (x0 + prof * 0.94, 0.0, za - altura * 0.33),
              (x0 + prof * 0.86, 0.0, za - altura * 0.44)]
    m.haste(pontos, (0.0, 1.0, 0.0), raio * 0.34, min(raio * 0.28, altura * 0.055), PRETO, 4)

    # Válvula de segurança, na frente da caldeira.
    zv = z1 * 0.62
    rv = raio * 0.11
    y = -(raio + (cintura - raio) * zv / z1)
    m.disco([(rv * 0.5, -rv * 0.6), (rv * 1.3, -rv * 0.6), (rv * 1.3, rv * 0.5),
             (rv * 0.8, rv * 0.6), (rv * 0.75, rv * 1.1), (rv * 0.3, rv * 1.2)],
            0.0, y, zv, METAL, de_frente=True, lados=16)
    return m.terminar()


class MESH_OT_objetos_cafeteira_italiana(ObjetoBase, bpy.types.Operator):
    """Adiciona uma cafeteira italiana (moka) na posição do cursor 3D"""
    bl_idname = "mesh.objetos_cafeteira_italiana"
    bl_label = "Cafeteira italiana"

    icone = 'MOD_FLUIDSIM'
    acabamento = ("aluminio", "suavizacao", "cor", "cor_cabo")
    grupos = (
        ("Cafeteira", ("altura", "diametro", "alca_prof")),
    )

    altura: medida("Altura", 0.21, 0.08, 0.4)
    diametro: medida("Diâmetro da base", 0.1, 0.04, 0.2)
    alca_prof: medida("Profundidade da alça", 0.055, 0.01, 0.12,
                      "Quanto a alça se afasta do corpo")
    aluminio: BoolProperty(
        name="Acabamento metálico", description="Desligado, fica com pintura esmaltada",
        default=True)
    cor: prop_cor((0.72, 0.72, 0.73, 1.0))
    cor_cabo: prop_cor((0.015, 0.015, 0.016, 1.0), "Cor do cabo")

    def gerar(self):
        return criar_geometria(self.altura, self.diametro, self.alca_prof)

    def materiais(self):
        return [
            criar_material("Alumínio", self.cor, metalico=1.0 if self.aluminio else 0.0,
                           rugosidade=0.24),
            criar_material("Cabo", self.cor_cabo, rugosidade=0.35),
            criar_material("Metal", (0.6, 0.58, 0.54, 1.0), metalico=1.0, rugosidade=0.3),
        ]
