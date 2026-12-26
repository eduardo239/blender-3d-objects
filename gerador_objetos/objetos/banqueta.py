# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty

from ..base import ObjetoDeMadeira, criar_material, criar_tecido, medida, prop_cor
from ..cozinha import EIXO_Z, barra, rosca
from ..eletro import Montagem
from ..geometria import tubo

MADEIRA_X, MADEIRA_Y, MADEIRA_Z, METAL, ESTOFADO = range(5)


def criar_geometria(tipo, altura, diametro, assento, encosto, encosto_alt, apoio):
    m = Montagem()
    r, h = diametro / 2, altura
    estofada = assento == 'ESTOFADO'
    madeira = tipo == 'MADEIRA'

    # Assento: chapa de madeira e, no estofado, uma almofada por cima.
    e = 0.02 if estofada else 0.034
    sobe = 0.055 if estofada else 0.0
    zs = h - sobe - e  # embaixo do assento
    perfil = [(r * 0.3, zs), (r * 0.93, zs), (r * 0.985, zs + e * 0.2), (r, zs + e * 0.5)]
    if estofada:
        m.disco([*perfil, (r * 0.985, zs + e * 0.85), (r * 0.93, zs + e), (r * 0.3, zs + e)], 0.0,
                0.0, 0.0, MADEIRA_X, lados=48)
        z = zs + e * 0.9
        m.disco([(r * 0.3, z), (r * 0.94, z), (r * 1.0, z + sobe * 0.2), (r * 1.02, z + sobe * 0.5),
                 (r * 0.97, z + sobe * 0.82), (r * 0.8, z + sobe * 1.02),
                 (r * 0.3, z + sobe * 1.08)],
                0.0, 0.0, 0.0, ESTOFADO, lados=48)
    else:
        # O meio é um pouco cavado.
        m.disco([*perfil, (r * 0.985, h - e * 0.12), (r * 0.94, h), (r * 0.84, h - e * 0.04),
                 (r * 0.6, h - e * 0.2), (r * 0.3, h - e * 0.26)], 0.0, 0.0, 0.0, MADEIRA_X,
                 lados=48)

    za = min(apoio, zs * 0.7)
    if tipo == 'GIRATORIA':
        rb = max(0.19, r * 1.1)
        m.disco([(rb * 0.4, 0.0), (rb * 0.98, 0.0), (rb, 0.004), (rb * 0.98, 0.01),
                 (rb * 0.7, 0.018),
                 (rb * 0.3, 0.028), (rb * 0.17, 0.045), (rb * 0.1, 0.046)], 0.0, 0.0, 0.0, METAL,
                lados=48)
        meio = 0.04 + (zs - 0.04) * 0.6
        m.disco([(0.012, 0.03), (0.029, 0.03), (0.029, meio), (0.022, meio + 0.004),
                 (0.012, meio + 0.004)], 0.0, 0.0, 0.0, METAL, lados=24)
        m.disco([(0.008, meio - 0.02), (0.018, meio - 0.02), (0.018, zs - 0.03), (0.05, zs - 0.012),
                 (r * 0.5, zs - 0.008), (r * 0.5, zs + 0.002), (0.01, zs + 0.002)], 0.0, 0.0, 0.0,
                 METAL,
                lados=32)
        # Apoio dos pés: meia argola na frente.
        q = rb * 0.8
        barra(m, [(0.02, -0.01, za), (q * 0.6, -q * 0.1, za), (q * 0.95, -q * 0.5, za),
                  (q * 0.6, -q * 0.98, za), (0.0, -q * 1.12, za), (-q * 0.6, -q * 0.98, za),
                  (-q * 0.95, -q * 0.5, za), (-q * 0.6, -q * 0.1, za), (-0.02, -0.01, za)], EIXO_Z,
              0.018, 0.018, METAL, 4)
        m.disco([(0.012, za - 0.02), (0.034, za - 0.02), (0.034, za + 0.02), (0.012, za + 0.02)],
                0.0, 0.0, 0.0, METAL, lados=24)
    else:
        # Quatro pernas abertas. perna(z) dá a distância de cada uma até o centro, em x e em y.
        em_cima, embaixo = r * 0.52, max(r * 0.95, 0.16)

        def perna(z):
            return embaixo + (em_cima - embaixo) * z / zs

        grossa, fina = (0.018, 0.012) if madeira else (0.0115, 0.0115)
        material = MADEIRA_Z if madeira else METAL
        for sx in (-1, 1):
            for sy in (-1, 1):
                zs_perna = [zs * t for t in (0.0, 0.01, 0.3, 0.6, 0.97)] + [zs + 0.004]
                m.partes.append((*tubo([(sx * perna(z), sy * perna(z), z) for z in zs_perna],
                                       [fina + (grossa - fina) * z / zs for z in zs_perna], 16),
                                 material))
        if madeira:
            for z, em_x in ((za, True), (za + 0.07, False)):
                d = perna(z)
                for s in (-1, 1):
                    pontos = [(d * t, s * d, z) if em_x else (s * d, d * t, z)
                              for t in (-1, -0.5, 0, 0.5, 1)]
                    barra(m, pontos, EIXO_Z, 0.024, 0.017, MADEIRA_X if em_x else MADEIRA_Y, 2)
        else:
            rosca(m, perna(za) * 2 ** 0.5, 0.008, 0.0, 0.0, za, METAL, 48)
            m.disco([(r * 0.3, zs - 0.006), (r * 0.8, zs - 0.006), (r * 0.8, zs + 0.002),
                     (r * 0.3, zs + 0.002)], 0.0, 0.0, 0.0, METAL, lados=40)

    if encosto:
        zc = h + encosto_alt - 0.045
        rc = r * 1.04
        arco = [(rc * cos(pi / 2 + a), rc * sin(pi / 2 + a), zc)
                for a in (-0.95, -0.7, -0.35, 0.0, 0.35, 0.7, 0.95)]
        gorda = 0.045 if estofada else 0.02
        barra(m, arco, EIXO_Z, ((0, 0.05), (0.12, 0.085), (0.88, 0.085), (1, 0.05)),
              ((0, gorda * 0.6), (0.12, gorda), (0.88, gorda), (1, gorda * 0.6)),
              ESTOFADO if estofada else MADEIRA_X, 4, 16)
        # Os postes sobem por trás do encosto.
        rp = rc + gorda / 2 + (-0.012 if estofada else 0.005)
        for a in (-0.55, 0.55):
            c, s = cos(pi / 2 + a), sin(pi / 2 + a)
            pontos = [(c * k, s * k, z) for k, z in (
                (r * 0.86, zs + 0.004), (r * 0.92, zs + (zc - zs) * 0.35), (rp, zc - 0.045),
                (rp, zc + 0.015), (rp, zc + 0.02))]
            m.partes.append((*tubo(pontos, [0.009] * 5, 12), MADEIRA_Z if madeira else METAL))
    return m.terminar()


class MESH_OT_objetos_banqueta(ObjetoDeMadeira, bpy.types.Operator):
    """Adiciona uma banqueta alta na posição do cursor 3D"""
    bl_idname = "mesh.objetos_banqueta"
    bl_label = "Banqueta alta"

    icone = 'MOD_ARRAY'
    veios = 'XYZXX'

    tipo: EnumProperty(name="Tipo", items=(
        ('MADEIRA', "Pés de madeira", ""), ('METAL', "Pés de metal", ""),
        ('GIRATORIA', "Giratória", "Coluna central com base redonda")))
    altura: medida("Altura do assento", 0.72, 0.5, 0.85)
    diametro: medida("Diâmetro do assento", 0.36, 0.26, 0.48)
    assento: EnumProperty(name="Assento", items=(
        ('MADEIRA', "Madeira", ""), ('ESTOFADO', "Estofado", "")))
    encosto: BoolProperty(name="Encosto", default=False)
    encosto_alt: medida("Altura do encosto", 0.24, 0.14, 0.4)
    apoio: medida("Altura do apoio dos pés", 0.24, 0.12, 0.4)
    cor: prop_cor((0.36, 0.18, 0.08, 1.0), "Cor da madeira")
    cor_metal: prop_cor((0.025, 0.025, 0.028, 1.0), "Cor do metal")
    cor_estofado: prop_cor((0.3, 0.12, 0.05, 1.0), "Cor do estofado")

    @property
    def grupos(self):
        encosto = ("encosto", *(("encosto_alt",) if self.encosto else ()))
        return (("Banqueta", ("tipo", "altura", "diametro", "apoio")),
                ("Assento", ("assento", *encosto)))

    @property
    def acabamento(self):
        return (*super().acabamento, *(("cor_metal",) if self.tipo != 'MADEIRA' else ()),
                *(("cor_estofado",) if self.assento == 'ESTOFADO' else ()))

    def gerar(self):
        return criar_geometria(self.tipo, self.altura, self.diametro, self.assento, self.encosto,
                               self.encosto_alt, self.apoio)

    def materiais(self):
        return [*self.materiais_de_madeira(),
                criar_material("Metal", self.cor_metal, metalico=0.6, rugosidade=0.35),
                criar_tecido("Estofado", self.cor_estofado)]
