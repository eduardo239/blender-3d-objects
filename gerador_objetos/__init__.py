# SPDX-License-Identifier: GPL-3.0-or-later
"""Gerador de Objetos: menu Adicionar > Objetos prontos e aba na barra lateral."""

import bpy

from .objetos import CLASSES, COMODOS
from .texturas import GeradorPreferences


def criar_submenu(numero, comodo, grupos):
    def draw(self, context):
        for i, (grupo, classes) in enumerate(grupos):
            if i:
                self.layout.separator()
            self.layout.label(text=grupo)
            for classe in classes:
                self.layout.operator(classe.bl_idname, icon=classe.icone)

    nome = f"VIEW3D_MT_objetos_comodo_{numero}"
    return type(nome, (bpy.types.Menu,), {"bl_idname": nome, "bl_label": comodo, "draw": draw})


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
        pass  # Cada cômodo é um subpainel.


def criar_subpainel(numero, comodo, grupos):
    def draw(self, context):
        for grupo, classes in grupos:
            coluna = self.layout.column(align=True)
            coluna.label(text=grupo)
            for classe in classes:
                coluna.operator(classe.bl_idname, icon=classe.icone)

    nome = f"VIEW3D_PT_objetos_comodo_{numero}"
    return type(nome, (bpy.types.Panel,), {
        "bl_idname": nome, "bl_label": comodo, "bl_space_type": 'VIEW_3D', "bl_region_type": 'UI',
        "bl_category": "Objetos", "bl_parent_id": VIEW3D_PT_objetos_prontos.bl_idname,
        "bl_options": {'DEFAULT_CLOSED'}, "draw": draw})


SUBMENUS = tuple(criar_submenu(i, *comodo) for i, comodo in enumerate(COMODOS))
SUBPAINEIS = tuple(criar_subpainel(i, *comodo) for i, comodo in enumerate(COMODOS))
REGISTRAR = (GeradorPreferences, *CLASSES, *SUBMENUS, VIEW3D_MT_objetos_prontos,
             VIEW3D_PT_objetos_prontos, *SUBPAINEIS)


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
