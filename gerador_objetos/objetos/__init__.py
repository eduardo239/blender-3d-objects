# SPDX-License-Identifier: GPL-3.0-or-later
"""Lista dos objetos do plugin, separados por categoria.

Para incluir um objeto novo:
1. Crie um arquivo nesta pasta com uma classe que herda de ObjetoBase
   (use prato.py como modelo) e escreva o método gerar().
2. Importe a classe aqui e coloque-a em uma categoria. O menu e a barra lateral
   se atualizam sozinhos.
"""

from .airfryer import MESH_OT_objetos_airfryer
from .cadeira import MESH_OT_objetos_cadeira
from .cafe_capsulas import MESH_OT_objetos_cafe_capsulas
from .cafe_expresso import MESH_OT_objetos_cafe_expresso
from .cafeteira_eletrica import MESH_OT_objetos_cafeteira_eletrica
from .cafeteira_italiana import MESH_OT_objetos_cafeteira_italiana
from .caneca import MESH_OT_objetos_caneca
from .coifa import MESH_OT_objetos_coifa
from .colher import MESH_OT_objetos_colher
from .copo import MESH_OT_objetos_copo
from .faca import MESH_OT_objetos_faca
from .fogao import MESH_OT_objetos_fogao
from .gabinete import MESH_OT_objetos_gabinete
from .garfo import MESH_OT_objetos_garfo
from .garrafa import MESH_OT_objetos_garrafa
from .geladeira import MESH_OT_objetos_geladeira
from .jarra import MESH_OT_objetos_jarra
from .jogo_americano import MESH_OT_objetos_jogo_redondo, MESH_OT_objetos_jogo_retangular
from .lava_loucas import MESH_OT_objetos_lava_loucas
from .mesa import MESH_OT_objetos_mesa
from .mesa_redonda import MESH_OT_objetos_mesa_redonda
from .micro_ondas import MESH_OT_objetos_micro_ondas
from .pendente import MESH_OT_objetos_pendente
from .prato import MESH_OT_objetos_prato
from .taca import MESH_OT_objetos_taca
from .vaso import MESH_OT_objetos_vaso
from .vaso_pequeno import MESH_OT_objetos_vaso_pequeno
from .vela import MESH_OT_objetos_vela

CATEGORIAS = (
    ("Talheres", (MESH_OT_objetos_garfo, MESH_OT_objetos_faca, MESH_OT_objetos_colher)),
    ("Pratos", (MESH_OT_objetos_prato,)),
    ("Jogos americanos", (MESH_OT_objetos_jogo_redondo, MESH_OT_objetos_jogo_retangular)),
    ("Canecas, copos e jarras",
     (MESH_OT_objetos_caneca, MESH_OT_objetos_copo, MESH_OT_objetos_jarra)),
    ("Vinho", (MESH_OT_objetos_taca, MESH_OT_objetos_garrafa)),
    ("Decoração",
     (MESH_OT_objetos_vela, MESH_OT_objetos_vaso, MESH_OT_objetos_vaso_pequeno)),
    ("Móveis",
     (MESH_OT_objetos_mesa, MESH_OT_objetos_mesa_redonda, MESH_OT_objetos_cadeira)),
    ("Cozinha", (MESH_OT_objetos_gabinete,)),
    ("Eletrodomésticos",
     (MESH_OT_objetos_geladeira, MESH_OT_objetos_fogao, MESH_OT_objetos_coifa,
      MESH_OT_objetos_micro_ondas, MESH_OT_objetos_airfryer, MESH_OT_objetos_lava_loucas)),
    ("Café",
     (MESH_OT_objetos_cafe_expresso, MESH_OT_objetos_cafe_capsulas,
      MESH_OT_objetos_cafeteira_italiana, MESH_OT_objetos_cafeteira_eletrica)),
    ("Iluminação", (MESH_OT_objetos_pendente,)),
)

CLASSES = tuple(classe for _, classes in CATEGORIAS for classe in classes)
