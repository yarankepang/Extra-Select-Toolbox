bl_info = {
    "name": "Extra Selection Toolbox",
    "author": "Yarankepang",
    "version": (1, 0),
    "blender": (5, 0, 0),
    "location": "View3D > Sidebar > Extra Selection Tools",
    "description": "Select objects by size, poly count, or material color",
    "category": "Object",
}

import bpy

# COLOR
def get_material_color(mat):
    if not mat:
        return None
    if mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                return tuple(node.inputs["Base Color"].default_value[:3])
    return tuple(mat.diffuse_color[:3])

# OPERATORS

class OBJECT_OT_select_by_size(bpy.types.Operator):
    bl_idname = "object.select_by_size"
    bl_label = "Select Objects by Size"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        scene = context.scene
        min_vec, max_vec = scene.min_size_vector, scene.max_size_vector
        bpy.ops.object.select_all(action='DESELECT')
        for obj in context.selectable_objects:
            if obj.type == 'MESH':
                bbox = obj.bound_box
                x_coords = [v[0] for v in bbox]
                y_coords = [v[1] for v in bbox]
                z_coords = [v[2] for v in bbox]
                size_x, size_y, size_z = max(x_coords)-min(x_coords), max(y_coords)-min(y_coords), max(z_coords)-min(z_coords)
                if (min_vec[0] <= size_x <= max_vec[0] and min_vec[1] <= size_y <= max_vec[1] and min_vec[2] <= size_z <= max_vec[2]):
                    obj.select_set(True)
        return {'FINISHED'}

class OBJECT_OT_select_by_polycount(bpy.types.Operator):
    bl_idname = "object.select_by_polycount"
    bl_label = "Select By Poly Count"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        bpy.ops.object.select_all(action='DESELECT')
        for obj in context.selectable_objects:
            if obj.type == 'MESH':
                poly_count = len(obj.data.polygons)
                if scene.min_polys <= poly_count <= scene.max_polys:
                    obj.select_set(True)
        return {'FINISHED'}

class OBJECT_OT_select_by_material_color(bpy.types.Operator):
    bl_idname = "object.select_by_material_color"
    bl_label = "Select by Material Color"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        active_obj = context.active_object
        if not active_obj or not active_obj.active_material:
            self.report({'WARNING'}, "First select an object with a material")
            return {'CANCELLED'}

        ref_color = get_material_color(active_obj.active_material)
        bpy.ops.object.select_all(action='DESELECT')

        count = 0
        for obj in context.selectable_objects: # Fix toegepast: context.selectable_objects
            if obj.type == 'MESH' and obj.data.materials:
                for mat in obj.data.materials:
                    if mat and get_material_color(mat) == ref_color:
                        obj.select_set(True)
                        count += 1
                        break
        self.report({'INFO'}, f"{count} objects selected")
        return {'FINISHED'}

# PANEL

class OBJECT_PT_selection_tools(bpy.types.Panel):
    bl_label = "Extra Selection Tools"
    bl_idname = "OBJECT_PT_selection_tools"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Extra Selection Tools'
    
    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        # SECTION: Size
        box = layout.box()
        box.label(text="Size Selection (Bounding Box):", icon='MATCUBE')
        col = box.column(align=True)
        col.prop(scene, "min_size_vector", text="Min")
        col.prop(scene, "max_size_vector", text="Max")
        box.operator("object.select_by_size", icon='RESTRICT_SELECT_OFF')

        # SECTION: Polygons
        box = layout.box()
        box.label(text="Polygon Selection:", icon='MESH_DATA')
        col = box.column(align=True)
        col.prop(scene, "min_polys")
        col.prop(scene, "max_polys")
        box.operator("object.select_by_polycount", icon='RESTRICT_SELECT_OFF')

        # SECTION: Material Color
        box = layout.box()
        box.label(text="Material Selection:", icon='MATERIAL')
        box.operator("object.select_by_material_color", text="Select by Active Color", icon='COLOR')

# REGISTER

def register():
    # CLASSES
    bpy.utils.register_class(OBJECT_OT_select_by_size)
    bpy.utils.register_class(OBJECT_OT_select_by_polycount)
    bpy.utils.register_class(OBJECT_OT_select_by_material_color)
    bpy.utils.register_class(OBJECT_PT_selection_tools)
    
    # PROPERTIES
    bpy.types.Scene.min_size_vector = bpy.props.FloatVectorProperty(name="Min Size", unit='LENGTH',         subtype='XYZ', default=(1.0, 1.0, 1.0))
    bpy.types.Scene.max_size_vector = bpy.props.FloatVectorProperty(name="Max Size", unit='LENGTH', subtype='XYZ', default=(3.0, 3.0, 3.0))
    bpy.types.Scene.min_polys = bpy.props.IntProperty(name="Min Polys", default=100, min=0)
    bpy.types.Scene.max_polys = bpy.props.IntProperty(name="Max Polys", default=1000, min=0)

def unregister():
    bpy.utils.unregister_class(OBJECT_OT_select_by_size)
    bpy.utils.unregister_class(OBJECT_OT_select_by_polycount)
    bpy.utils.unregister_class(OBJECT_OT_select_by_material_color)
    bpy.utils.unregister_class(OBJECT_PT_selection_tools)
    
    del bpy.types.Scene.min_size_vector
    del bpy.types.Scene.max_size_vector
    del bpy.types.Scene.min_polys
    del bpy.types.Scene.max_polys

if __name__ == "__main__":
    try: unregister()
    except: pass
    register()