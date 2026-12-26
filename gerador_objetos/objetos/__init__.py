# SPDX-License-Identifier: GPL-3.0-or-later
"""Lista dos objetos do plugin, separados por cômodo.

Para incluir um objeto novo:
1. Crie um arquivo nesta pasta com uma classe que herda de ObjetoBase
   (use prato.py como modelo) e escreva o método gerar().
2. Importe a classe aqui e coloque-a em um grupo de COMODOS. O menu e a barra lateral
   se atualizam sozinhos.
"""

from .abajur import MESH_OT_objetos_abajur
from .airfryer import MESH_OT_objetos_airfryer
from .almofadas import MESH_OT_objetos_almofadas
from .aparador import MESH_OT_objetos_aparador
from .ar_condicionado import MESH_OT_objetos_ar_condicionado
from .armario_banheiro import MESH_OT_objetos_armario_banheiro
from .banheira import MESH_OT_objetos_banheira
from .banqueta import MESH_OT_objetos_banqueta
from .batedeira import MESH_OT_objetos_batedeira
from .beliche import MESH_OT_objetos_beliche
from .berco import MESH_OT_objetos_berco
from .botijao import MESH_OT_objetos_botijao
from .cadeira import MESH_OT_objetos_cadeira
from .cadeira_escritorio import MESH_OT_objetos_cadeira_escritorio
from .cafe_capsulas import MESH_OT_objetos_cafe_capsulas
from .cafe_expresso import MESH_OT_objetos_cafe_expresso
from .cafeteira_eletrica import MESH_OT_objetos_cafeteira_eletrica
from .cafeteira_italiana import MESH_OT_objetos_cafeteira_italiana
from .caixas_som import MESH_OT_objetos_caixas_som
from .cama import MESH_OT_objetos_cama
from .caneca import MESH_OT_objetos_caneca
from .cesto_roupa import MESH_OT_objetos_cesto_roupa
from .chaleira import MESH_OT_objetos_chaleira
from .churrasqueira import MESH_OT_objetos_churrasqueira
from .chuveiro import MESH_OT_objetos_chuveiro
from .coifa import MESH_OT_objetos_coifa
from .colher import MESH_OT_objetos_colher
from .comoda import MESH_OT_objetos_comoda
from .computador import MESH_OT_objetos_computador
from .copo import MESH_OT_objetos_copo
from .cortina import MESH_OT_objetos_cortina
from .escada import MESH_OT_objetos_escada
from .escorredor import MESH_OT_objetos_escorredor
from .espelho import MESH_OT_objetos_espelho
from .estante import MESH_OT_objetos_estante
from .faca import MESH_OT_objetos_faca
from .ferro import MESH_OT_objetos_ferro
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
from .jardim import MESH_OT_objetos_cadeira_jardim, MESH_OT_objetos_mesa_jardim
from .jarra import MESH_OT_objetos_jarra
from .jogo_americano import MESH_OT_objetos_jogo_redondo, MESH_OT_objetos_jogo_retangular
from .lava_loucas import MESH_OT_objetos_lava_loucas
from .limpeza import MESH_OT_objetos_balde, MESH_OT_objetos_rodo, MESH_OT_objetos_vassoura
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
from .papel_higienico import MESH_OT_objetos_papel_higienico
from .paredes import MESH_OT_objetos_paredes
from .pendente import MESH_OT_objetos_pendente
from .penteadeira import MESH_OT_objetos_penteadeira
from .pia_banheiro import MESH_OT_objetos_porta_escovas, MESH_OT_objetos_saboneteira
from .piso import MESH_OT_objetos_piso
from .plafon import MESH_OT_objetos_plafon
from .planta import MESH_OT_objetos_planta
from .poltrona import MESH_OT_objetos_poltrona
from .porta import MESH_OT_objetos_porta
from .portao import MESH_OT_objetos_portao
from .prato import MESH_OT_objetos_prato
from .quadros import MESH_OT_objetos_quadros
from .rack_tv import MESH_OT_objetos_rack_tv
from .rede import MESH_OT_objetos_rede
from .relogio import MESH_OT_objetos_relogio
from .sofa import MESH_OT_objetos_sofa
from .tabua import MESH_OT_objetos_tabua
from .tabua_passar import MESH_OT_objetos_tabua_passar
from .taca import MESH_OT_objetos_taca
from .tanque import MESH_OT_objetos_tanque
from .tapete import MESH_OT_objetos_tapete
from .tapete_banheiro import MESH_OT_objetos_tapete_banheiro
from .teclado import MESH_OT_objetos_teclado
from .teto import MESH_OT_objetos_teto
from .tigelas import MESH_OT_objetos_tigelas, MESH_OT_objetos_travessa
from .toalheiro import MESH_OT_objetos_toalheiro
from .tomada import MESH_OT_objetos_tomada
from .torradeira import MESH_OT_objetos_torradeira
from .tv import MESH_OT_objetos_tv
from .varal import MESH_OT_objetos_varal
from .vaso import MESH_OT_objetos_vaso
from .vaso_pequeno import MESH_OT_objetos_vaso_pequeno
from .vaso_sanitario import MESH_OT_objetos_vaso_sanitario
from .vela import MESH_OT_objetos_vela
from .ventilador_teto import MESH_OT_objetos_ventilador_teto

# Cada cômodo é um submenu, com os objetos separados em grupos.
COMODOS = (
    ("Sala de estar", (
        ("Móveis",
         (MESH_OT_objetos_sofa, MESH_OT_objetos_poltrona, MESH_OT_objetos_mesa_centro,
          MESH_OT_objetos_mesa_lateral, MESH_OT_objetos_aparador, MESH_OT_objetos_estante,
          MESH_OT_objetos_rack_tv)),
        ("Eletrônicos e luz",
         (MESH_OT_objetos_tv, MESH_OT_objetos_luminaria_chao)),
        ("Decoração",
         (MESH_OT_objetos_almofadas, MESH_OT_objetos_tapete, MESH_OT_objetos_quadros,
          MESH_OT_objetos_relogio, MESH_OT_objetos_vaso, MESH_OT_objetos_vaso_pequeno,
          MESH_OT_objetos_planta)),
    )),
    ("Sala de jantar", (
        ("Móveis e luz",
         (MESH_OT_objetos_mesa, MESH_OT_objetos_mesa_redonda, MESH_OT_objetos_cadeira,
          MESH_OT_objetos_pendente)),
        ("Mesa posta",
         (MESH_OT_objetos_prato, MESH_OT_objetos_garfo, MESH_OT_objetos_faca,
          MESH_OT_objetos_colher, MESH_OT_objetos_jogo_redondo, MESH_OT_objetos_jogo_retangular,
          MESH_OT_objetos_vela)),
        ("Bebidas",
         (MESH_OT_objetos_copo, MESH_OT_objetos_caneca, MESH_OT_objetos_jarra,
          MESH_OT_objetos_taca, MESH_OT_objetos_garrafa)),
    )),
    ("Cozinha", (
        ("Móveis",
         (MESH_OT_objetos_gabinete, MESH_OT_objetos_banqueta)),
        ("Eletrodomésticos",
         (MESH_OT_objetos_geladeira, MESH_OT_objetos_fogao, MESH_OT_objetos_coifa,
          MESH_OT_objetos_micro_ondas, MESH_OT_objetos_lava_loucas, MESH_OT_objetos_airfryer,
          MESH_OT_objetos_liquidificador, MESH_OT_objetos_batedeira, MESH_OT_objetos_torradeira,
          MESH_OT_objetos_chaleira)),
        ("Café",
         (MESH_OT_objetos_cafe_expresso, MESH_OT_objetos_cafe_capsulas,
          MESH_OT_objetos_cafeteira_italiana, MESH_OT_objetos_cafeteira_eletrica)),
        ("Utensílios",
         (MESH_OT_objetos_panela, MESH_OT_objetos_frigideira, MESH_OT_objetos_tigelas,
          MESH_OT_objetos_travessa, MESH_OT_objetos_tabua, MESH_OT_objetos_escorredor,
          MESH_OT_objetos_fruteira, MESH_OT_objetos_filtro_agua)),
    )),
    ("Quarto", (
        ("Camas",
         (MESH_OT_objetos_cama, MESH_OT_objetos_beliche, MESH_OT_objetos_berco)),
        ("Móveis",
         (MESH_OT_objetos_guarda_roupa, MESH_OT_objetos_mesa_cabeceira, MESH_OT_objetos_comoda,
          MESH_OT_objetos_penteadeira)),
        ("Complementos",
         (MESH_OT_objetos_abajur, MESH_OT_objetos_cortina, MESH_OT_objetos_espelho)),
    )),
    ("Escritório", (
        ("Móveis e luz",
         (MESH_OT_objetos_mesa_computador, MESH_OT_objetos_cadeira_escritorio,
          MESH_OT_objetos_luminaria_mesa)),
        ("Eletrônicos",
         (MESH_OT_objetos_computador, MESH_OT_objetos_notebook, MESH_OT_objetos_teclado,
          MESH_OT_objetos_mouse, MESH_OT_objetos_impressora, MESH_OT_objetos_caixas_som)),
    )),
    ("Banheiro", (
        ("Louças e móveis",
         (MESH_OT_objetos_vaso_sanitario, MESH_OT_objetos_chuveiro, MESH_OT_objetos_banheira,
          MESH_OT_objetos_armario_banheiro)),
        ("Acessórios",
         (MESH_OT_objetos_toalheiro, MESH_OT_objetos_papel_higienico,
          MESH_OT_objetos_saboneteira, MESH_OT_objetos_porta_escovas,
          MESH_OT_objetos_tapete_banheiro, MESH_OT_objetos_lixeira)),
    )),
    ("Lavanderia", (
        ("Roupas",
         (MESH_OT_objetos_maquina_lavar, MESH_OT_objetos_tanque, MESH_OT_objetos_cesto_roupa,
          MESH_OT_objetos_varal, MESH_OT_objetos_tabua_passar, MESH_OT_objetos_ferro)),
        ("Limpeza",
         (MESH_OT_objetos_vassoura, MESH_OT_objetos_rodo, MESH_OT_objetos_balde)),
    )),
    ("Área externa", (
        ("Jardim",
         (MESH_OT_objetos_mesa_jardim, MESH_OT_objetos_cadeira_jardim, MESH_OT_objetos_rede)),
        ("Quintal",
         (MESH_OT_objetos_portao, MESH_OT_objetos_churrasqueira, MESH_OT_objetos_botijao)),
    )),
    ("Casa toda", (
        ("Construção",
         (MESH_OT_objetos_piso, MESH_OT_objetos_paredes, MESH_OT_objetos_teto,
          MESH_OT_objetos_porta, MESH_OT_objetos_janela, MESH_OT_objetos_escada)),
        ("Luz, clima e energia",
         (MESH_OT_objetos_plafon, MESH_OT_objetos_ventilador_teto,
          MESH_OT_objetos_ar_condicionado, MESH_OT_objetos_tomada)),
    )),
)

CLASSES = tuple(classe for _, grupos in COMODOS for _, classes in grupos for classe in classes)
