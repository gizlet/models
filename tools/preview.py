"""Render the published GLBs, independent of Blender's authoring viewport."""

from pathlib import Path
from math import radians
from mathutils import Vector
import subprocess
import bpy

ROOT=Path(__file__).resolve().parents[1]


def render(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(folder/'model.glb'))
    scene=bpy.context.scene
    for item in scene.objects:
        if item.type=='ARMATURE':
            item.data.pose_position='REST'
    scene.frame_set(1)
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=768
    scene.render.resolution_y=768
    scene.render.resolution_percentage=100
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    scene.display.shading.show_backface_culling=False
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_object_outline=False
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.light='FLAT'
    meshes=[obj for obj in scene.objects if obj.type=='MESH']
    if folder.name in ('shared-head','ribbon'):
        scene.display.shading.color_type='TEXTURE' if folder.name=='ribbon' else 'MATERIAL'
        scene.display.shading.light='STUDIO'
        scene.display.shading.show_cavity=True
        scene.display.shading.cavity_type='WORLD'
        scene.display.shading.curvature_valley_factor=0.55
    if folder.name=='wing':
        scene.display.shading.color_type='VERTEX'
    for mesh in meshes:
        for slot in mesh.material_slots:
            material=slot.material
            if material and material.use_nodes:
                for node in material.node_tree.nodes:
                    if node.type=='TEX_IMAGE' and node.image:
                        material.node_tree.nodes.active=node
                        break
    camera=bpy.data.cameras.new('Preview')
    camera.type='ORTHO'
    holder=bpy.data.objects.new('Preview',camera)
    scene.collection.objects.link(holder)
    scene.camera=holder
    angle=Vector((0.30,-1.,0.1)) if folder.name!='wing' else Vector((0.21,-0.84,1.05))
    rotation=angle.to_track_quat('Z','Y')
    holder.rotation_mode='QUATERNION'
    holder.rotation_quaternion=rotation
    graph=bpy.context.evaluated_depsgraph_get()
    points=[]
    for model in meshes:
        active=model.evaluated_get(graph)
        points.extend(rotation.inverted() @ (active.matrix_world @ vertex.co) for vertex in active.data.vertices)
    lower=Vector(tuple(min(axis) for axis in zip(*points)))
    upper=Vector(tuple(max(axis) for axis in zip(*points)))
    center=(lower+upper)/2
    holder.location=rotation @ (center+Vector((0.,0.,10.)))
    camera.ortho_scale=max((upper-lower).xy)*1.16
    scene.render.filepath=str(folder/'preview.png')
    bpy.ops.render.render(write_still=True)
    image=str(folder/'preview.png')
    subprocess.run(['magick',image,'-trim','+repage','-resize','642x642',
                    '-gravity','center','-background','none','-extent','768x768',image],check=True)


for source in sorted(ROOT.glob('*/*/model.glb')):
    render(source.parent)
