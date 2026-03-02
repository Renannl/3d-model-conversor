import bpy
import sys
import os

# -------- pegar argumentos --------
argv = sys.argv
argv = argv[argv.index("--") + 1:]

fbx_path = argv[0]
output_dir = argv[1]

name = os.path.splitext(os.path.basename(fbx_path))[0]
obj_path = os.path.join(output_dir, name + ".obj")

# -------- limpar cena --------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# -------- importar FBX --------
bpy.ops.import_scene.fbx(filepath=fbx_path)

# -------- aplicar transforms --------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# -------- garantir pasta --------
os.makedirs(output_dir, exist_ok=True)

# -------- exportar OBJ (Blender 5+) --------
bpy.ops.wm.obj_export(
    filepath=obj_path,
    export_materials=True,
    apply_modifiers=True,
    export_triangulated_mesh=True
)

print("OBJ exportado com sucesso:", obj_path)
