# SPDX-License-Identifier: GPL-3.0-or-later
from math import pi

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty

from ..base import ObjetoBase, criar_malha, criar_material, medida, prender, prop_cor
from ..geometria import caixa, juntar, placa_em_pe, virar
from ..texturas import PAREDES, prop_textura
from . import janela, porta

PAREDE, RODAPE = range(2)
MARGEM = 0.1  # distância mínima entre um vão e o canto, o teto ou outro vão

LADOS = {'RETA': ('FUNDO',), 'L': ('FUNDO', 'ESQUERDA'), 'U': ('FUNDO', 'ESQUERDA', 'DIREITA'),
         'SALA': ('FUNDO', 'ESQUERDA', 'DIREITA', 'FRENTE')}
ITENS_LADO = (('FUNDO', "Do fundo", ""), ('ESQUERDA', "Da esquerda", ""),
              ('DIREITA', "Da direita", ""), ('FRENTE', "Da frente", ""))
ITENS_VAO = (('PRONTA', "Com {0}", "Abre o vão e coloca {0}"),
             ('VAO', "Só o vão", "Abre o vão e deixa vazio"),
             ('SEM', "Sem {0}", "Parede fechada"))


def prop_vao(nome, artigo):
    return EnumProperty(name=nome, items=[
        (chave, rotulo.format(nome.lower()), dica.format(f"{artigo} {nome.lower()}"))
        for chave, rotulo, dica in ITENS_VAO])


def planejar(op):
    """Posição de cada parede e dos vãos dela.

    Cada parede é um dicionário: meio comprimento por dentro, quanto passa dos cantos,
    giro e posição, e a lista de vãos (x no meio do vão, largura, z0, z1, tipo)."""
    lados = LADOS[op.formato]
    c, p, e = op.comprimento / 2, op.profundidade / 2, op.espessura
    lugares = {'FUNDO': (c, e * ('ESQUERDA' in lados), e * ('DIREITA' in lados), 0.0, 0.0, 0.0),
               'ESQUERDA': (p, 0.0, 0.0, pi / 2, -c, -p),
               'DIREITA': (p, 0.0, 0.0, -pi / 2, c, -p),
               'FRENTE': (c, e, e, pi, 0.0, -2 * p)}
    plano = {lado: {'meio': meio, 'antes': antes, 'depois': depois, 'giro': giro, 'local': (x, y),
                    'vaos': []}
             for lado, (meio, antes, depois, giro, x, y) in lugares.items() if lado in lados}

    livres = {lado: [(-parede['meio'], parede['meio'])] for lado, parede in plano.items()}
    if op.porta != 'SEM':
        lado = op.porta_lado if op.porta_lado in plano else 'FUNDO'
        meio = plano[lado]['meio']
        larg, alto = op.porta_largura, min(op.porta_altura, op.altura - MARGEM)
        sobra = 2 * meio - larg - 2 * MARGEM
        if sobra >= 0:
            x = -meio + MARGEM + larg / 2 + sobra * op.porta_posicao
            plano[lado]['vaos'].append((x, larg, 0.0, alto, 'PORTA'))
            livres[lado] = [(-meio, x - larg / 2), (x + larg / 2, meio)]
    alto = min(op.janela_altura, op.altura - op.janela_peitoril - MARGEM)
    if op.janela != 'SEM' and alto >= 0.2:
        lado = op.janela_lado if op.janela_lado in plano else 'FUNDO'
        # As janelas ficam no maior trecho livre, com espaços iguais entre elas.
        a, b = max(livres[lado], key=lambda trecho: trecho[1] - trecho[0])
        larg = op.janela_largura
        n = min(op.janela_quantidade, int((b - a - MARGEM) / (larg + MARGEM)))
        for i in range(n):
            vao = (b - a - n * larg) / (n + 1)
            x = a + vao * (i + 1) + larg * (i + 0.5)
            plano[lado]['vaos'].append((x, larg, op.janela_peitoril, op.janela_peitoril + alto,
                                        'JANELA'))
    return plano


def criar_geometria(plano, altura, espessura, rodape):
    partes = []
    for parede in plano.values():
        meio = parede['meio']
        a, b = -meio - parede['antes'], meio + parede['depois']
        # A porta desce além do chão, para o vão ficar aberto embaixo.
        furos = [(x - larg / 2, z0 if z0 > 0.02 else -1.0, x + larg / 2, z1)
                 for x, larg, z0, z1, _ in parede['vaos']]
        pecas = [(*placa_em_pe([(a, 0.0, b, altura)], furos, 0.0, espessura, 0.004), PAREDE)]
        if rodape > 0:
            trechos, inicio = [], -meio
            folga = 0.065  # largura da guarnição da porta
            for x, larg, z0, _, _ in sorted(parede['vaos']):
                if z0 <= rodape:
                    trechos.append((inicio, x - larg / 2 - folga))
                    inicio = x + larg / 2 + folga
            for x0, x1 in (*trechos, (inicio, meio)):
                if x1 - x0 > 0.02:
                    pecas.append((*caixa((x0, -0.014, 0.0), (x1, 0.001, rodape), 0.004), RODAPE))
        x, y = parede['local']
        partes += [(virar(verts, parede['giro'], x, y), faces, material)
                   for verts, faces, material in pecas]
    return juntar(partes)


class MESH_OT_objetos_paredes(ObjetoBase, bpy.types.Operator):
    """Adiciona paredes com porta e janelas; a do fundo passa pelo cursor 3D"""
    bl_idname = "mesh.objetos_paredes"
    bl_label = "Paredes"

    icone = 'MOD_BUILD'
    veios = 'XX'

    formato: EnumProperty(name="Formato", default='L', items=(
        ('RETA', "Uma parede", "Só a parede do fundo"),
        ('L', "Em L", "Fundo e esquerda"),
        ('U', "Em U", "Fundo, esquerda e direita"),
        ('SALA', "Sala fechada", "Quatro paredes")))
    comprimento: medida("Comprimento", 4.0, 0.5, 8, "Por dentro, da esquerda para a direita")
    profundidade: medida("Profundidade", 3.5, 0.5, 8, "Por dentro, do fundo até a frente")
    altura: medida("Altura", 2.6, 0.5, 4)
    espessura: medida("Espessura", 0.15, 0.05, 0.4)
    rodape: medida("Altura do rodapé", 0.08, 0, 0.3, "0 deixa sem rodapé")

    porta: prop_vao("Porta", "uma")
    porta_modelo: EnumProperty(name="Modelo", items=porta.MODELOS)
    porta_lado: EnumProperty(name="Parede", items=ITENS_LADO)
    porta_posicao: FloatProperty(
        name="Posição", description="Da esquerda para a direita, visto de dentro",
        default=0.05, min=0, max=1, subtype='FACTOR')
    porta_largura: medida("Largura", 0.9, 0.5, 1.4)
    porta_altura: medida("Altura", 2.15, 0.4, 3)

    janela: prop_vao("Janela", "uma")
    janela_tipo: EnumProperty(name="Tipo", items=janela.TIPOS)
    janela_lado: EnumProperty(name="Parede", items=ITENS_LADO, default='ESQUERDA')
    janela_quantidade: IntProperty(name="Quantidade", default=1, min=1, max=6)
    janela_largura: medida("Largura", 1.4, 0.4, 3)
    janela_altura: medida("Altura", 1.2, 0.3, 2.4)
    janela_peitoril: medida("Altura do peitoril", 1.0, 0, 2, "Do chão até o vão")

    revestimento: prop_textura("Revestimento", PAREDES, 'COR')
    cor: prop_cor((0.78, 0.76, 0.72, 1.0), "Cor da parede")
    cor_rodape: prop_cor((0.8, 0.8, 0.79, 1.0), "Cor do rodapé")
    suavizacao: IntProperty(
        name="Suavização", description="Níveis do modificador Subdivision Surface",
        default=0, min=0, max=3)

    @property
    def grupos(self):
        """Mostra no painel só as opções que valem para o que foi escolhido."""
        medidas = ["formato", "comprimento", "profundidade", "altura", "espessura", "rodape"]
        if self.formato == 'RETA':
            medidas.remove("profundidade")
        da_porta, da_janela = ["porta"], ["janela"]
        if self.porta == 'PRONTA':
            da_porta.append("porta_modelo")
        if self.porta != 'SEM':
            da_porta += ["porta_lado", "porta_posicao", "porta_largura", "porta_altura"]
        if self.janela == 'PRONTA':
            da_janela.append("janela_tipo")
        if self.janela != 'SEM':
            da_janela += ["janela_lado", "janela_quantidade", "janela_largura", "janela_altura",
                          "janela_peitoril"]
        return (("Paredes", medidas), ("Porta", da_porta), ("Janelas", da_janela))

    @property
    def acabamento(self):
        return ("revestimento", *(("cor",) if self.revestimento == 'COR' else ()),
                *(("cor_rodape",) if self.rodape else ()), "suavizacao")

    def gerar(self):
        return criar_geometria(planejar(self), self.altura, self.espessura, self.rodape)

    def materiais(self):
        return [
            self.texturizar(criar_material("Parede", self.cor, rugosidade=0.85),
                            self.revestimento),
            criar_material("Rodapé", self.cor_rodape, rugosidade=0.45),
        ]

    def completar(self, context, objeto):
        """Cria a porta e as janelas nos vãos, presas às paredes."""
        esp = self.espessura
        malhas = {}
        for parede in planejar(self).values():
            for x, larg, z0, z1, tipo in parede['vaos']:
                if (self.porta if tipo == 'PORTA' else self.janela) != 'PRONTA':
                    continue
                if tipo not in malhas:  # janelas iguais usam a mesma malha
                    if tipo == 'PORTA':
                        geometria = porta.criar_geometria(larg, z1, esp, self.porta_modelo, 0.0,
                                                          False)
                        folha = criar_material("Folha da porta", (0.8, 0.79, 0.76, 1.0),
                                               rugosidade=0.4)
                        materiais = porta.criar_materiais(folha)
                    else:
                        geometria = janela.criar_geometria(larg, z1 - z0, z0, esp,
                                                           self.janela_tipo, 0.0)
                        materiais = janela.criar_materiais()
                    malhas[tipo] = criar_malha(tipo.capitalize(), geometria, materiais)
                local, giro = parede['local'], parede['giro']
                (px, py, _), = virar([(x, 0.0, 0.0)], giro, *local)
                peca = bpy.data.objects.new(tipo.capitalize(), malhas[tipo])
                prender(objeto, peca, (px, py, 0.0), giro)
