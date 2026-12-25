# SPDX-License-Identifier: GPL-3.0-or-later
from math import cos, pi, sin

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty

from ..base import ObjetoBase, criar_material, medida, prop_cor
from ..geometria import caixa, juntar

FRENTE, CAIXA, TAMPO, METAL, RODAPE = range(5)

CHAPA = 0.018  # espessura das portas
VAO = 0.003  # folga em volta de cada porta
QUINA = 0.0015  # arredondamento das peças de madeira
ENCHIMENTO = 0.05  # tira ao lado do canto, para as portas não baterem


def placa(retangulos, furos, z0, z1, canto):
    """Chapa única com o contorno da união dos retângulos (x0, y0, x1, y1), com furos."""
    def linhas(k):
        valores = sorted(valor + d for r in retangulos + furos for valor in (r[k], r[k + 2])
                         for d in (-canto, 0, canto))
        unicos = [valores[0]]
        for valor in valores[1:]:
            if valor - unicos[-1] > canto * 0.01:
                unicos.append(valor)
        return unicos

    def dentro(x, y, r):
        return r[0] < x < r[2] and r[1] < y < r[3]

    xs, ys = linhas(0), linhas(1)
    celulas = set()
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if (any(dentro(x, y, r) for r in retangulos)
                    and not any(dentro(x, y, f) for f in furos)):
                celulas.add((i, j))

    canto_z = min(canto, (z1 - z0) * 0.3)
    zs = [z0, z0 + canto_z, z1 - canto_z, z1]
    verts, numero, faces = [], {}, []

    def v(i, j, k):
        if (i, j, k) not in numero:
            numero[i, j, k] = len(verts)
            verts.append((xs[i], ys[j], zs[k]))
        return numero[i, j, k]

    for i, j in sorted(celulas):
        quina = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        faces.append(tuple(v(a, b, 3) for a, b in quina))
        faces.append(tuple(v(a, b, 0) for a, b in reversed(quina)))
        vizinhos = [(i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j)]
        for lado, vizinho in enumerate(vizinhos):
            if vizinho not in celulas:
                a, b = quina[lado], quina[(lado + 1) % 4]
                for k in range(3):
                    faces.append((v(*a, k), v(*b, k), v(*b, k + 1), v(*a, k + 1)))
    return verts, faces


def ligar_aneis(aneis):
    """Fecha um sólido ligando anéis com o mesmo número de pontos."""
    n = len(aneis[0])
    verts = [p for anel in aneis for p in anel]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
             for i in range(len(aneis) - 1) for k in range(n)]
    fim = (len(aneis) - 1) * n
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(fim, fim + n)))
    return verts, faces


def criar_cuba(x, y, largura, profundidade, fundura, z):
    """Cuba de inox com aba, apoiada no tampo de altura z."""
    def anel(folga, altura, raio):
        meio_x, meio_y = largura / 2 + folga, profundidade / 2 + folga
        raio = min(raio, meio_x * 0.9, meio_y * 0.9)
        pontos = []
        for quadrante, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(5):
                a = pi / 2 * (quadrante + i / 4)
                pontos.append((x + sx * (meio_x - raio) + raio * cos(a),
                               y + sy * (meio_y - raio) + raio * sin(a), altura))
        return pontos

    menor = min(largura, profundidade)
    raio = menor * 0.14
    esp = 0.002
    fundo = z - fundura
    return ligar_aneis([
        anel(-menor * 0.25, fundo - esp, raio), anel(-0.02, fundo - esp, raio),
        anel(-0.004, fundo + 0.015, raio), anel(-0.004, z - 0.006, raio),
        anel(-0.003, z + 0.0004, raio), anel(0.017, z + 0.0004, raio + 0.017),
        anel(0.018, z + 0.0015, raio + 0.018), anel(0.016, z + 0.003, raio + 0.016),
        anel(-0.005, z + 0.003, raio), anel(-0.009, z - 0.001, raio),
        anel(-0.01, fundo + 0.02, raio), anel(-0.025, fundo + esp, raio),
        anel(-menor * 0.25, fundo + esp, raio)])


def cano(pontos, raio, lados=10):
    """Cano que segue pontos (y, z) em um plano de x constante: ((x, y, z), ...)."""
    aneis = []
    for i, (x, y, z) in enumerate(pontos):
        _, y0, z0 = pontos[max(i - 1, 0)]
        _, y1, z1 = pontos[min(i + 1, len(pontos) - 1)]
        tam = ((y1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
        ny, nz = (z1 - z0) / tam, -(y1 - y0) / tam
        aneis.append([(x + raio * cos(a), y + ny * raio * sin(a), z + nz * raio * sin(a))
                      for a in (2 * pi * k / lados for k in range(lados))])
    return ligar_aneis(aneis)


def criar_torneira(x, y, z, altura, alcance):
    """Torneira de bica curva, virada para -Y."""
    r = alcance / 2
    reto = z + altura - r
    pontos = [(x, y, z - 0.004), (x, y, z + 0.01), (x, y, (z + reto) / 2)]
    pontos += [(x, y - r + r * cos(a), reto + r * sin(a))
               for a in (pi * i / 8 for i in range(9))]
    pontos += [(x, y - alcance, reto - 0.03), (x, y - alcance, reto - 0.035)]
    base = [[(x + s * cos(a), y + s * sin(a), h) for a in (2 * pi * k / 16 for k in range(16))]
            for s, h in ((0.012, z - 0.003), (0.024, z - 0.003), (0.025, z + 0.004),
                         (0.024, z + 0.035), (0.012, z + 0.036))]
    alavanca = caixa((x + 0.015, y - 0.006, z + 0.014),
                     (x + 0.085, y + 0.006, z + 0.024), 0.003)
    return [(*cano(pontos, 0.011), METAL), (*ligar_aneis(base), METAL), (*alavanca, METAL)]


class Trecho:
    """Uma fileira de módulos encostada em uma parede.

    As peças são feitas com a frente para -Y e a parede em y = 0, e depois giradas e
    levadas para o lugar por posicionar()."""

    def __init__(self, inicio, fim, posicionar):
        self.inicio = inicio
        self.fim = fim
        self.posicionar = posicionar
        self.partes = []

    def caixa(self, minimo, maximo, material, canto=QUINA):
        verts, faces = caixa(minimo, maximo, canto)
        self.partes.append(([self.posicionar(*p) for p in verts], faces, material))

    def modulos(self, largura):
        """Divide o trecho em módulos iguais, com a largura mais próxima da pedida."""
        total = self.fim - self.inicio
        n = max(1, round(total / largura))
        return [(self.inicio + total * i / n, self.inicio + total * (i + 1) / n)
                for i in range(n)]

    def frente(self, u0, u1, z0, z1, prof, moldura):
        """Porta ou frente de gaveta, lisa ou com moldura."""
        u0, u1, z0, z1 = u0 + VAO / 2, u1 - VAO / 2, z0 + VAO / 2, z1 - VAO / 2
        y0, y1 = -prof, -prof + CHAPA
        m = min(0.055, (u1 - u0) * 0.25, (z1 - z0) * 0.3)
        if not moldura:
            self.caixa((u0, y0, z0), (u1, y1, z1), FRENTE)
            return
        self.caixa((u0 + m * 0.9, y0 + CHAPA * 0.45, z0 + m * 0.9),
                   (u1 - m * 0.9, y1, z1 - m * 0.9), FRENTE)
        for a, b in ((u0, u0 + m), (u1 - m, u1)):
            self.caixa((a, y0, z0), (b, y1, z1), FRENTE)
        for a, b in ((z0, z0 + m), (z1 - m, z1)):
            self.caixa((u0 + m, y0, a), (u1 - m, y1, b), FRENTE)

    def puxador(self, u, z, prof, tamanho, vertical):
        meio, g = tamanho / 2, 0.005
        y0, y1 = -prof - 0.032, -prof - 0.022
        if vertical:
            self.caixa((u - g, y0, z - meio), (u + g, y1, z + meio), METAL, 0.002)
        else:
            self.caixa((u - meio, y0, z - g), (u + meio, y1, z + g), METAL, 0.002)
        for s in (-1, 1):
            pu, pz = (u, z + s * meio * 0.75) if vertical else (u + s * meio * 0.75, z)
            self.caixa((pu - g * 0.8, y1 - 0.002, pz - g * 0.8),
                       (pu + g * 0.8, -prof + 0.002, pz + g * 0.8), METAL, 0.001)

    def portas(self, u0, u1, z0, z1, prof, moldura, puxador_em_cima):
        """Uma porta, ou duas quando o módulo é largo."""
        duas = u1 - u0 > 0.5
        meio = (u0 + u1) / 2
        tamanho = min(0.16, (z1 - z0) * 0.4)
        z = z1 - 0.05 - tamanho / 2 if puxador_em_cima else z0 + 0.05 + tamanho / 2
        recuo = min(0.03, (u1 - u0) * 0.1)
        for a, b, u in (((u0, meio, meio - recuo), (meio, u1, meio + recuo)) if duas
                        else ((u0, u1, u1 - recuo),)):
            self.frente(a, b, z0, z1, prof, moldura)
            self.puxador(u, z, prof, tamanho, True)

    def gavetas(self, u0, u1, z0, z1, prof, moldura):
        altura = z1 - z0
        base = z1
        for parte in (0.24, 0.38, 0.38):
            topo, base = base, base - altura * parte
            self.frente(u0, u1, base, topo, prof, moldura)
            self.puxador((u0 + u1) / 2, (base + topo) / 2, prof, min(0.2, (u1 - u0) * 0.5),
                         False)


def criar_trechos(formato, espelhar, comprimento, lado_esq, lado_dir, prof):
    """Trechos de módulos e blocos de canto para uma profundidade de armário."""
    esquerda = formato == 'U' or (formato == 'L' and not espelhar)
    direita = formato == 'U' or (formato == 'L' and espelhar)
    meio = comprimento / 2
    canto = prof + ENCHIMENTO

    fundo = Trecho(canto if esquerda else 0.0, comprimento - (canto if direita else 0.0),
                   lambda u, y, z: (u - meio, y, z))
    trechos = [fundo]
    cantos = []  # (trecho, início, fim) das partes sem porta
    if esquerda:
        trecho = Trecho(0.0, lado_esq - canto, lambda u, y, z: (-meio - y, u - lado_esq, z))
        trechos.append(trecho)
        cantos += [(fundo, 0.0, canto), (trecho, lado_esq - canto, lado_esq - prof)]
    if direita:
        trecho = Trecho(canto, lado_dir, lambda u, y, z: (meio + y, -u, z))
        trechos.append(trecho)
        cantos += [(fundo, comprimento - canto, comprimento), (trecho, prof, canto)]
    return trechos, cantos


def criar_planta(formato, espelhar, comprimento, lado_esq, lado_dir, prof):
    """Retângulos vistos de cima, para as peças inteiriças (tampo e rodapé)."""
    meio = comprimento / 2
    planta = [(-meio, -prof, meio, 0.0)]
    if formato == 'U' or (formato == 'L' and not espelhar):
        planta.append((-meio, -lado_esq, -meio + prof, 0.0))
    if formato == 'U' or (formato == 'L' and espelhar):
        planta.append((meio - prof, -lado_dir, meio, 0.0))
    return planta


def criar_geometria(formato, espelhar, comprimento, lado_esq, lado_dir, modulo, altura,
                    profundidade, tampo_esp, rodape, frentes, moldura, pia, aereo,
                    aereo_vao, aereo_alt, aereo_prof):
    prof = profundidade
    # Cada trecho precisa de espaço para o canto e pelo menos um módulo.
    lados = {'RETO': 0, 'L': 1, 'U': 2}[formato]
    comprimento = max(comprimento, lados * (prof + ENCHIMENTO) + 0.3)
    lado_esq = max(lado_esq, prof + ENCHIMENTO + 0.3)
    lado_dir = max(lado_dir, prof + ENCHIMENTO + 0.3)
    tampo_esp = min(tampo_esp, altura * 0.15)
    rodape = min(rodape, altura * 0.3)
    aereo_prof = min(aereo_prof, prof)
    medidas = (formato, espelhar, comprimento, lado_esq, lado_dir)

    z0, z1 = rodape, altura - tampo_esp
    corpo = prof - CHAPA - 0.001  # profundidade da caixa, atrás das portas
    partes = []
    furos = []

    trechos, cantos = criar_trechos(*medidas, prof)
    for trecho, a, b in cantos:
        trecho.caixa((a, -corpo, z0), (b, 0.0, z1), CAIXA)
        trecho.caixa((a, -prof, z0), (b, -corpo, z1), FRENTE)

    for trecho in trechos:
        modulos = trecho.modulos(modulo)
        com_pia = len(modulos) // 2 if pia and trecho is trechos[0] else -1
        for i, (a, b) in enumerate(modulos):
            if i == com_pia:
                largura = min((b - a) * 0.8, 0.6)
                fundo_cuba = min(0.18, (z1 - z0) * 0.5)
                x, _, _ = trecho.posicionar((a + b) / 2, 0, 0)
                y0, y1 = -prof + 0.07, -min(0.13, prof * 0.3)
                y = (y0 + y1) / 2
                furos.append((x - largura / 2, y0, x + largura / 2, y1))
                partes.append((*criar_cuba(x, y, largura, y1 - y0, fundo_cuba, altura), METAL))
                ralo = [[(x + r * cos(t), y + r * sin(t), altura - fundo_cuba + h)
                         for t in (2 * pi * k / 16 for k in range(16))]
                        for r, h in ((0.02, 0.0), (0.038, 0.0), (0.04, 0.003), (0.036, 0.005),
                                     (0.02, 0.003))]
                partes.append((*ligar_aneis(ralo), RODAPE))
                partes += criar_torneira(x, y1 / 2, altura, 0.3, min(0.2, prof * 0.35))
                # A caixa da pia é aberta em cima, para caber a cuba.
                piso = altura - fundo_cuba - 0.03
                trecho.caixa((a, -corpo, z0), (b, 0.0, max(piso, z0 + 0.02)), CAIXA)
                for c, d in ((a, a + CHAPA), (b - CHAPA, b)):
                    trecho.caixa((c, -corpo, piso - 0.01), (d, 0.0, z1), CAIXA)
                trecho.caixa((a + CHAPA, -corpo, piso - 0.01),
                             (b - CHAPA, -corpo + CHAPA, z1), CAIXA)
            else:
                trecho.caixa((a, -corpo, z0), (b, 0.0, z1), CAIXA)

            gaveteiro = frentes == 'GAVETAS' or (frentes == 'MISTO' and i % 3 == 0)
            if gaveteiro and i != com_pia:
                trecho.gavetas(a, b, z0, z1, prof, moldura)
            else:
                trecho.portas(a, b, z0, z1, prof, moldura, True)
        partes += trecho.partes

    if rodape > 0:
        partes.append((*placa(criar_planta(*medidas, prof - 0.07), [], 0.0, rodape + 0.001,
                              0.002), RODAPE))
    partes.append((*placa(criar_planta(*medidas, prof + 0.02), furos, z1, altura,
                          min(0.004, tampo_esp * 0.3)), TAMPO))

    if aereo:
        a0 = altura + aereo_vao
        a1 = a0 + aereo_alt
        corpo = aereo_prof - CHAPA - 0.001
        trechos, cantos = criar_trechos(*medidas, aereo_prof)
        for trecho, a, b in cantos:
            trecho.caixa((a, -corpo, a0), (b, 0.0, a1), CAIXA)
            trecho.caixa((a, -aereo_prof, a0), (b, -corpo, a1), FRENTE)
        for trecho in trechos:
            for a, b in trecho.modulos(modulo):
                trecho.caixa((a, -corpo, a0), (b, 0.0, a1), CAIXA)
                trecho.portas(a, b, a0, a1, aereo_prof, moldura, False)
            partes += trecho.partes
    return juntar(partes)


class MESH_OT_objetos_gabinete(ObjetoBase, bpy.types.Operator):
    """Adiciona um gabinete de cozinha modular, com o cursor 3D no chão, junto à parede"""
    bl_idname = "mesh.objetos_gabinete"
    bl_label = "Gabinete de cozinha"

    icone = 'MOD_ARRAY'

    formato: EnumProperty(name="Formato", items=(
        ('RETO', "Reto", "Uma parede"),
        ('L', "Em L", "Duas paredes, com um canto"),
        ('U', "Em U", "Três paredes, com dois cantos"),
    ), default='RETO')
    espelhar: BoolProperty(
        name="L para a direita", description="Põe o lado menor do L à direita")
    comprimento: medida("Comprimento", 2.4, 0.4, 6, "Medida da parede do fundo")
    lado_esq: medida("Lado esquerdo", 1.8, 0.5, 6, "Da parede do fundo até a ponta")
    lado_dir: medida("Lado direito", 1.8, 0.5, 6, "Da parede do fundo até a ponta")
    modulo: medida("Largura do módulo", 0.6, 0.25, 1.2,
                   "Os módulos se ajustam para preencher a parede com a medida mais próxima")
    altura: medida("Altura", 0.9, 0.5, 1.2, "Do chão até em cima do tampo")
    profundidade: medida("Profundidade", 0.58, 0.35, 0.9)
    tampo_esp: medida("Espessura do tampo", 0.03, 0.01, 0.08)
    rodape: medida("Altura do rodapé", 0.1, 0, 0.25)
    frentes: EnumProperty(name="Frentes", items=(
        ('MISTO', "Portas e gavetas", "Um gaveteiro a cada três módulos"),
        ('PORTAS', "Só portas", ""),
        ('GAVETAS', "Só gavetas", "Menos no módulo da pia"),
    ), default='MISTO')
    moldura: BoolProperty(
        name="Moldura", description="Portas com moldura; desligado, ficam lisas", default=True)
    pia: BoolProperty(
        name="Pia", description="Cuba e torneira na parede do fundo", default=True)
    aereo: BoolProperty(name="Armários aéreos", default=True)
    aereo_vao: medida("Vão até o aéreo", 0.55, 0.2, 1, "Do tampo até o armário de cima")
    aereo_alt: medida("Altura do aéreo", 0.7, 0.2, 1.2)
    aereo_prof: medida("Profundidade do aéreo", 0.34, 0.15, 0.6)
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=1, min=0, max=3)
    cor_tampo: prop_cor((0.72, 0.7, 0.66, 1.0), "Cor do tampo")
    cor: prop_cor((0.16, 0.25, 0.22, 1.0), "Cor das portas")

    @property
    def grupos(self):
        """Mostra no painel só as medidas que valem para o formato escolhido."""
        medidas = ["formato", "comprimento"]
        if self.formato == 'L':
            medidas += ["espelhar", "lado_dir" if self.espelhar else "lado_esq"]
        elif self.formato == 'U':
            medidas += ["lado_esq", "lado_dir"]
        aereo = ["aereo"]
        if self.aereo:
            aereo += ["aereo_vao", "aereo_alt", "aereo_prof"]
        return (
            ("Formato", medidas),
            ("Módulos", ("modulo", "altura", "profundidade", "tampo_esp", "rodape")),
            ("Frentes", ("frentes", "moldura", "pia", "cor_tampo")),
            ("Aéreos", aereo),
        )

    def gerar(self):
        return criar_geometria(
            self.formato, self.espelhar, self.comprimento, self.lado_esq, self.lado_dir,
            self.modulo, self.altura, self.profundidade, self.tampo_esp, self.rodape,
            self.frentes, self.moldura, self.pia, self.aereo, self.aereo_vao, self.aereo_alt,
            self.aereo_prof)

    def materiais(self):
        return [
            criar_material("Portas", self.cor, rugosidade=0.45),
            criar_material("Caixa dos armários", (0.7, 0.68, 0.64, 1.0), rugosidade=0.6),
            criar_material("Tampo", self.cor_tampo, rugosidade=0.2),
            criar_material("Inox", (0.6, 0.6, 0.6, 1.0), metalico=1.0, rugosidade=0.25),
            criar_material("Rodapé", (0.04, 0.04, 0.04, 1.0), rugosidade=0.6),
        ]
