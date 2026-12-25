# SPDX-License-Identifier: GPL-3.0-or-later
"""Gerador de Objetos: menu Adicionar > Objetos prontos e aba na barra lateral."""

import bpy

from .objetos import CATEGORIAS, CLASSES
from .texturas import GeradorPreferences


def criar_submenu(numero, categoria, classes):
    def draw(self, context):
        for classe in classes:
            self.layout.operator(classe.bl_idname, icon=classe.icone)

    nome = f"VIEW3D_MT_objetos_categoria_{numero}"
    return type(nome, (bpy.types.Menu,), {"bl_idname": nome, "bl_label": categoria, "draw": draw})


SUBMENUS = tuple(criar_submenu(i, *categoria) for i, categoria in enumerate(CATEGORIAS))


class VIEW3D_MT_objetos_prontos(bpy.types.Menu):
    bl_idname = "VIEW3D_MT_objetos_prontos"
    bl_label = "Objetos prontos"

    def draw(self, context):
        for submenu in SUBMENUS:
            self.layout.menu(submenu.bl_idname)


class VIEW3D_PT_objetos_prontos(bpy.types.Panel):
    bl_idname = "VIEW3D_PT_objetos_prontos"
    bl_label = "Objetos prontos"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Objetos"

    def draw(self, context):
        for categoria, classes in CATEGORIAS:
            coluna = self.layout.column(align=True)
            coluna.label(text=categoria)
            for classe in classes:
                coluna.operator(classe.bl_idname, icon=classe.icone)


REGISTRAR = (GeradorPreferences, *CLASSES, *SUBMENUS, VIEW3D_MT_objetos_prontos,
             VIEW3D_PT_objetos_prontos)


def menu_adicionar(self, context):
    self.layout.separator()
    self.layout.menu(VIEW3D_MT_objetos_prontos.bl_idname, icon='PACKAGE')


def register():
    for classe in REGISTRAR:
        bpy.utils.register_class(classe)
    bpy.types.VIEW3D_MT_add.append(menu_adicionar)


def unregister():
    bpy.types.VIEW3D_MT_add.remove(menu_adicionar)
    for classe in reversed(REGISTRAR):
        bpy.utils.unregister_class(classe)
