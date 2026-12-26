# SPDX-License-Identifier: GPL-3.0-or-later
"""Lista dos objetos do plugin, separados por categoria.

Para incluir um objeto novo:
1. Crie um arquivo nesta pasta com uma classe que herda de ObjetoBase
   (use prato.py como modelo) e escreva o método gerar().
2. Importe a classe aqui e coloque-a em uma categoria. O menu e a barra lateral
   se atualizam sozinhos.
"""

from .abajur import MESH_OT_objetos_abajur
from .airfryer import MESH_OT_objetos_airfryer
from .almofadas import MESH_OT_objetos_almofadas
from .aparador import MESH_OT_objetos_aparador
from .armario_banheiro import MESH_OT_objetos_armario_banheiro
from .banqueta import MESH_OT_objetos_banqueta
from .batedeira import MESH_OT_objetos_batedeira
from .beliche import MESH_OT_objetos_beliche
from .berco import MESH_OT_objetos_berco
from .cadeira import MESH_OT_objetos_cadeira
from .cadeira_escritorio import MESH_OT_objetos_cadeira_escritorio
from .cafe_capsulas import MESH_OT_objetos_cafe_capsulas
from .cafe_expresso import MESH_OT_objetos_cafe_expresso
from .cafeteira_eletrica import MESH_OT_objetos_cafeteira_eletrica
from .cafeteira_italiana import MESH_OT_objetos_cafeteira_italiana
from .caixas_som import MESH_OT_objetos_caixas_som
from .cama import MESH_OT_objetos_cama
from .caneca import MESH_OT_objetos_caneca
from .chaleira import MESH_OT_objetos_chaleira
from .chuveiro import MESH_OT_objetos_chuveiro
from .coifa import MESH_OT_objetos_coifa
from .colher import MESH_OT_objetos_colher
from .comoda import MESH_OT_objetos_comoda
from .computador import MESH_OT_objetos_computador
from .copo import MESH_OT_objetos_copo
from .cortina import MESH_OT_objetos_cortina
from .escorredor import MESH_OT_objetos_escorredor
from .estante import MESH_OT_objetos_estante
from .faca import MESH_OT_objetos_faca
from .filtro_agua import MESH_OT_objetos_filtro_agua
from .fogao import MESH_OT_objetos_fogao
from .fruteira import MESH_OT_objetos_fruteira
from .gabinete import MESH_OT_objetos_gabinete
from .garfo import MESH_OT_objetos_garfo
from .garrafa import MESH_OT_objetos_garrafa
from .geladeira import MESH_OT_objetos_geladeira
from .guarda_roupa import MESH_OT_objetos_guarda_roupa
from .impressora import MESH_OT_objetos_impressora
from .janela import MESH_OT_objetos_janela
from .jarra import MESH_OT_objetos_jarra
from .jogo_americano import MESH_OT_objetos_jogo_redondo, MESH_OT_objetos_jogo_retangular
from .lava_loucas import MESH_OT_objetos_lava_loucas
from .liquidificador import MESH_OT_objetos_liquidificador
from .lixeira import MESH_OT_objetos_lixeira
from .luminaria_chao import MESH_OT_objetos_luminaria_chao
from .luminaria_mesa import MESH_OT_objetos_luminaria_mesa
from .maquina_lavar import MESH_OT_objetos_maquina_lavar
from .mesa import MESH_OT_objetos_mesa
from .mesa_cabeceira import MESH_OT_objetos_mesa_cabeceira
from .mesa_computador import MESH_OT_objetos_mesa_computador
from .mesa_redonda import MESH_OT_objetos_mesa_redonda
from .mesas_sala import MESH_OT_objetos_mesa_centro, MESH_OT_objetos_mesa_lateral
from .micro_ondas import MESH_OT_objetos_micro_ondas
from .mouse import MESH_OT_objetos_mouse
from .notebook import MESH_OT_objetos_notebook
from .panelas import MESH_OT_objetos_frigideira, MESH_OT_objetos_panela
from .paredes import MESH_OT_objetos_paredes
from .pendente import MESH_OT_objetos_pendente
from .penteadeira import MESH_OT_objetos_penteadeira
from .piso import MESH_OT_objetos_piso
from .plafon import MESH_OT_objetos_plafon
from .poltrona import MESH_OT_objetos_poltrona
from .porta import MESH_OT_objetos_porta
from .prato import MESH_OT_objetos_prato
from .quadros import MESH_OT_objetos_quadros
from .rack_tv import MESH_OT_objetos_rack_tv
from .sofa import MESH_OT_objetos_sofa
from .tabua import MESH_OT_objetos_tabua
from .taca import MESH_OT_objetos_taca
from .tanque import MESH_OT_objetos_tanque
from .tapete import MESH_OT_objetos_tapete
from .teclado import MESH_OT_objetos_teclado
from .teto import MESH_OT_objetos_teto
from .tigelas import MESH_OT_objetos_tigelas, MESH_OT_objetos_travessa
from .torradeira import MESH_OT_objetos_torradeira
from .tv import MESH_OT_objetos_tv
from .vaso import MESH_OT_objetos_vaso
from .vaso_pequeno import MESH_OT_objetos_vaso_pequeno
from .vaso_sanitario import MESH_OT_objetos_vaso_sanitario
from .vela import MESH_OT_objetos_vela

CATEGORIAS = (
    ("Talheres", (MESH_OT_objetos_garfo, MESH_OT_objetos_faca, MESH_OT_objetos_colher)),
    ("Pratos", (MESH_OT_objetos_prato,)),
    ("Jogos americanos", (MESH_OT_objetos_jogo_redondo, MESH_OT_objetos_jogo_retangular)),
    ("Canecas, copos e jarras",
     (MESH_OT_objetos_caneca, MESH_OT_objetos_copo, MESH_OT_objetos_jarra)),
    ("Vinho", (MESH_OT_objetos_taca, MESH_OT_objetos_garrafa)),
    ("Decoração",
     (MESH_OT_objetos_vela, MESH_OT_objetos_vaso, MESH_OT_objetos_vaso_pequeno,
      MESH_OT_objetos_quadros, MESH_OT_objetos_tapete)),
    ("Móveis",
     (MESH_OT_objetos_mesa, MESH_OT_objetos_mesa_redonda, MESH_OT_objetos_cadeira)),
    ("Sala",
     (MESH_OT_objetos_sofa, MESH_OT_objetos_poltrona, MESH_OT_objetos_almofadas,
      MESH_OT_objetos_mesa_centro, MESH_OT_objetos_mesa_lateral, MESH_OT_objetos_aparador,
      MESH_OT_objetos_estante, MESH_OT_objetos_rack_tv, MESH_OT_objetos_tv,
      MESH_OT_objetos_luminaria_chao)),
    ("Quarto",
     (MESH_OT_objetos_cama, MESH_OT_objetos_beliche, MESH_OT_objetos_berco,
      MESH_OT_objetos_guarda_roupa, MESH_OT_objetos_mesa_cabeceira, MESH_OT_objetos_comoda,
      MESH_OT_objetos_penteadeira, MESH_OT_objetos_abajur, MESH_OT_objetos_cortina)),
    ("Escritório",
     (MESH_OT_objetos_mesa_computador, MESH_OT_objetos_cadeira_escritorio,
      MESH_OT_objetos_computador, MESH_OT_objetos_notebook, MESH_OT_objetos_teclado,
      MESH_OT_objetos_mouse, MESH_OT_objetos_impressora, MESH_OT_objetos_caixas_som,
      MESH_OT_objetos_luminaria_mesa)),
    ("Cozinha",
     (MESH_OT_objetos_gabinete, MESH_OT_objetos_banqueta, MESH_OT_objetos_panela,
      MESH_OT_objetos_frigideira, MESH_OT_objetos_tigelas, MESH_OT_objetos_travessa,
      MESH_OT_objetos_tabua, MESH_OT_objetos_escorredor, MESH_OT_objetos_fruteira,
      MESH_OT_objetos_filtro_agua)),
    ("Eletrodomésticos",
     (MESH_OT_objetos_geladeira, MESH_OT_objetos_fogao, MESH_OT_objetos_coifa,
      MESH_OT_objetos_micro_ondas, MESH_OT_objetos_airfryer, MESH_OT_objetos_lava_loucas,
      MESH_OT_objetos_liquidificador, MESH_OT_objetos_batedeira, MESH_OT_objetos_torradeira,
      MESH_OT_objetos_chaleira)),
    ("Café",
     (MESH_OT_objetos_cafe_expresso, MESH_OT_objetos_cafe_capsulas,
      MESH_OT_objetos_cafeteira_italiana, MESH_OT_objetos_cafeteira_eletrica)),
    ("Banheiro",
     (MESH_OT_objetos_vaso_sanitario, MESH_OT_objetos_chuveiro, MESH_OT_objetos_armario_banheiro,
      MESH_OT_objetos_lixeira)),
    ("Lavanderia", (MESH_OT_objetos_maquina_lavar, MESH_OT_objetos_tanque)),
    ("Iluminação", (MESH_OT_objetos_pendente, MESH_OT_objetos_plafon)),
    ("Construção",
     (MESH_OT_objetos_piso, MESH_OT_objetos_paredes, MESH_OT_objetos_teto,
      MESH_OT_objetos_porta, MESH_OT_objetos_janela)),
)

CLASSES = tuple(classe for _, classes in CATEGORIAS for classe in classes)
