"""Generate the shared clay bust and a removable accessory set with Blender 4.5."""
import bpy
from math import sin, cos, pi, tau, sqrt, exp, radians
from mathutils import Vector
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PALETTE={
    'porcelain':'f5ebe1','skin':'ffd4b6','sclera':'fff7ec','clay':'b4aea6',
    'clay-light':'e3dcd5','clay-dark':'79726e','amber':'f9a632','gold':'ffc345',
    'lash':'422435','brown':'753b3b','ink':'35243d','glint':'ffffff',
    'hair':'443865','lilac':'75619b','shadow':'382e58','dawn':'a384be',
    'peach':'f79580','lip':'ad484d','frame':'9e4828','satin':'ef5636','silk':'ff9832',
    'collar':'284674','cloth':'fff2dc'
}
parts={}
materials={}


def color(key):
    def linear(byte):
        value=byte/255.
        return ((value+0.055)/1.055)**2.4 if value>0.04045 else value/12.92
    return (*map(linear,bytes.fromhex(PALETTE[key])),1.)


def material(key):
    if key not in materials:
        item=bpy.data.materials.new(key)
        item.use_nodes=True
        item.diffuse_color=color(key)
        shader=item.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value=item.diffuse_color
        shader.inputs["Roughness"].default_value=0.3 if key in ('amber','glint','gold') else 0.7
        item.use_backface_culling=False
        materials[key]=item
    return materials[key]


def surface(group,name,points,faces,tone):
    if group not in parts:
        layer=bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(layer)
        parts[group]=layer
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(east/4,-front/4,(up+1.39)/4) for east,front,up in points],[],faces,shade_flat=False)
    mesh.update()
    if mesh.validate():
        raise ValueError(name)
    mesh.materials.append(material(tone))
    obj=bpy.data.objects.new(name,mesh)
    parts[group].objects.link(obj)
    return obj


def grid(group,name,rows,tone,wrap=True,reverse=False):
    width=len(rows[0])
    faces=[]
    for line in range(len(rows)-1):
        for column in range(width if wrap else width-1):
            first=line*width+column
            other=line*width+(column+1)%width
            face=(first,other,other+width,first+width)
            faces.append(face[::-1] if reverse else face)
    return surface(group,name,[point for level in rows for point in level],faces,tone)


def ball(group,name,at,size,tone,steps=12,bands=7):
    rows=[]
    for index in range(bands+1):
        angle=(index/bands-0.5)*(pi-0.002)
        rows.append([(at[0]+size[0]*cos(angle)*sin(turn*tau/steps),
                      at[1]+size[1]*cos(angle)*cos(turn*tau/steps),
                      at[2]+size[2]*sin(angle)) for turn in range(steps)])
    return grid(group,name,rows,tone)


def strand(group,name,track,tone,sides=7,depth=1.):
    if len(track)>3 and name!='Rim':
        controls=[Vector(point) for point in track]
        smooth=[]
        for index in range(len(controls)-1):
            before=controls[max(0,index-1)]
            after=controls[min(len(controls)-1,index+2)]
            start,end=controls[index:index+2]
            midpoint=(start+end)*0.5625-(before+after)*0.0625
            midpoint[3]=max(0.001,midpoint[3])
            smooth.extend([tuple(start),tuple(midpoint)])
        track=smooth+[tuple(controls[-1])]
    rings=[]
    for index,(*center,size) in enumerate(track):
        direction=Vector(track[min(index+1,len(track)-1)][:3])-Vector(track[max(index-1,0)][:3])
        direction.normalize()
        across=direction.cross(Vector((0,1,0))).normalized()
        if across.length<0.1:
            across=Vector((1,0,0))
        normal=direction.cross(across).normalized()
        rings.append([Vector(center)+across*(size*cos(tau*step/sides))+normal*(size*sin(tau*step/sides)*depth) for step in range(sides)])
    grid(group,name,rings,tone)


profile=[
    (-0.769,0.004,0.33,0.008),(-0.750,0.14,0.306,0.137),
    (-0.70,0.302,0.206,0.311),(-0.62,0.439,0.112,0.464),
    (-0.54,0.55,0.061,0.528),(-0.46,0.63,0.025,0.583),
    (-0.40,0.676,0.01,0.601),(-0.34,0.71,-0.005,0.618),
    (-0.284,0.735,-0.019,0.645),(-0.238,0.743,-0.02,0.655),
    (-0.203,0.75,-0.023,0.651),(-0.161,0.76,-0.025,0.65),
    (-0.084,0.771,-0.026,0.661),(0.00,0.78,-0.036,0.693),
    (0.095,0.788,-0.046,0.728),(0.208,0.789,-0.047,0.765),
    (0.329,0.769,-0.055,0.754),(0.48,0.71,-0.056,0.695),
    (0.61,0.626,-0.06,0.616),(0.736,0.487,-0.061,0.48),
    (0.837,0.292,-0.06,0.29),(0.88,0.136,-0.06,0.14),
    (0.89,0.003,-0.06,0.004)
]


def shell(east,up,width,origin,depth):
    front=sqrt(max(0,1-(east/width)**2))
    def raised(center,height,horizontal,vertical):
        return exp(-((abs(east)-center)/horizontal)**2-((up-height)/vertical)**2)
    ridge=0.052*raised(0,-0.183,0.091,0.19)
    tip=0.074*raised(0,-0.28,0.083,0.055)
    sockets=0.068*raised(0.32,-0.09,0.192,0.153)
    cheeks=0.076*raised(0.419,-0.334,0.248,0.192)
    lips=0.036*raised(0,-0.467,0.164,0.048)+0.022*raised(0,-0.53,0.114,0.032)
    return origin+depth*front+(ridge+tip+cheeks+lips-sockets)*front


def face():
    rows=[]
    for level,width,center,depth in profile:
        ring=[]
        for step in range(48):
            angle=step*tau/48
            east=width*sin(angle)
            front=shell(east,level,width,center,depth) if cos(angle)>0 else center+depth*cos(angle)
            ring.append((east,front,level))
        rows.append(ring)
    surface_obj=grid('01 Foundation','Face',rows,skin)
    surface_obj['shared_id']='gizlet.head.01'
    surface_obj['unit']='meter'
    for side in [-1,1]:
        ball('01 Foundation','Ear',(side*0.739,-0.025,-0.24),(0.124,0.101,0.187),skin,16,9)
        ball('01 Foundation','Concha',(side*0.768,0.060,-0.23),(0.061,0.038,0.105),'peach' if dressed else 'clay-light')
    grid('01 Foundation','Neck',[[(width*sin(tau*step/20),depth*cos(tau*step/20),up) for step in range(20)]
         for up,width,depth in [(-1.28,0.316,0.247),(-1.06,0.236,0.219),(-0.81,0.224,0.228),(-0.56,0.29,0.285)]],skin)
    ball('01 Foundation','Bust',(0,0,-1.31),(0.698,0.35,0.244),skin,24,8)


def eyes():
    for sign in [-1,1]:
        suffix='.L' if sign>0 else '.R'
        center=0.321*sign
        ball('02 Eyes','Eye'+suffix,(center,0.51,-0.143),(0.186,0.118,0.218),'sclera',20,12)
        ball('02 Eyes','Iris'+suffix,(center,0.595,-0.147),(0.136,0.059,0.176),'brown' if dressed else 'clay',18,9)
        ball('02 Eyes','Honey'+suffix,(center,0.617,-0.186),(0.122,0.046,0.128),'amber' if dressed else 'clay-light',16,8)
        ball('02 Eyes','Pupil'+suffix,(center,0.648,-0.122),(0.069,0.022,0.104),ink)
        ball('02 Eyes','Spark'+suffix,(center-0.058,0.675,-0.048),(0.04,0.016,0.041),'glint',10,6)
        ball('02 Eyes','Fleck'+suffix,(center+0.064,0.657,-0.211),(0.017,0.011,0.017),'glint',8,5)
        lid=[(0.135,0.604,-0.118,0.004),(0.178,0.607,-0.021,0.017),
             (0.246,0.604,0.046,0.021),(0.328,0.578,0.072,0.025),
             (0.409,0.561,0.057,0.026),(0.481,0.537,-0.001,0.030),
             (0.512,0.495,-0.098,0.024),(0.566,0.471,-0.067,0.002)]
        strand('02 Eyes','Lashes'+suffix,[(sign*east,front,up,radius) for east,front,up,radius in lid],ink,6)
        brow=[(0.166,0.706,0.209,0.003),(0.249,0.703,0.239,0.017),(0.332,0.664,0.244,0.018),
              (0.431,0.605,0.218,0.010),(0.498,0.554,0.189,0.002)]
        strand('02 Eyes','Brow'+suffix,[(sign*east,front,up,radius) for east,front,up,radius in brow],brow_color,6)
        if dressed:
            for index in range(3):
                east=0.352+index*0.041
                front=shell(east,-0.34,0.71,-0.005,0.618)
                strand('02 Eyes','Blush'+suffix,[(sign*(east-0.012),front+0.011,-0.374,0.008),(sign*east,front+0.014,-0.335,0.009)],'peach',5)
    track=[(-0.137,0.63,-0.448,0.005),(-0.092,0.647,-0.472,0.009),(0,0.659,-0.482,0.008),
           (0.085,0.649,-0.471,0.009),(0.137,0.63,-0.447,0.005)]
    strand('02 Eyes','Smile',track,'lip' if dressed else 'clay',7)


def hair():
    group='03 Hair'
    ball(group,'Bob',(0,-0.238,0.129),(0.93,0.79,0.926),'hair',22,14)
    for sign in [-1,1]:
        def tuft(name,points,tone='lilac',depth=0.72):
            strand(group,name,[(east*sign,front,up,size) for east,front,up,size in points],tone,7,depth)
        tuft('Temple',[(0.147,0.346,0.936,0.057),(0.461,0.516,0.721,0.232),(0.623,0.464,0.417,0.231),
                       (0.723,0.389,0.093,0.155),(0.677,0.404,-0.174,0.084),(0.559,0.449,-0.274,0.003)])
        tuft('Fringe',[(0.081,0.286,0.962,0.044),(0.225,0.564,0.789,0.197),(0.323,0.655,0.619,0.201),
                       (0.443,0.649,0.432,0.158),(0.627,0.552,0.316,0.051),(0.713,0.503,0.325,0.002)],'hair')
        for index in range(4):
            depth=0.27-0.22*index
            tuft('Locks',[(0.29,depth,0.928,0.022),(0.679,depth,0.656,0.151),(0.811,depth,0.325,0.138),
                          (0.836,depth,-0.076,0.147),(0.89,depth,-0.23,0.092),
                          (0.943-index*0.054,depth,-0.345-index*0.08,0.002)],['hair','lilac','hair','shadow'][index])
        tuft('Side curl',[(0.77,0.13,0.17,0.092),(0.8,0.2,-0.217,0.129),
                         (0.76,0.238,-0.35,0.106),(0.631,0.277,-0.431,0.057),(0.542,0.287,-0.392,0.005)],'dawn')
        for index in range(3):
            depth=-0.37+index*0.142
            tuft('Twin tails',[(0.754,depth,-0.452,0.065),(0.829,depth,-0.619,0.165),(0.946,depth,-0.79,0.202),
                              (0.948,depth,-0.966,0.141),(0.852,depth,-1.104,0.08),(0.695,depth,-1.113+index*0.072,0.002)],['hair','lilac','dawn'][index])
        ball('04 Ribbons','Knot',(0.81*sign,0.089,-0.533),(0.09,0.077,0.09),'satin',10,6)
        for angle in [-1,1]:
            strand('04 Ribbons','Bow',[(0.813*sign,0.065,-0.527,0.024),
                ((0.81+angle*0.114)*sign,0.088,-0.505+angle*0.09,0.092),
                ((0.815+angle*0.211)*sign,0.08,-0.49+angle*0.13,0.065),
                ((0.822+angle*0.22)*sign,0.08,-0.485+angle*0.165,0.002)],'silk',7,0.62)
    strand(group,'Forelock',[(-0.16,0.32,0.96,0.072),(-0.157,0.597,0.769,0.224),
        (-0.117,0.72,0.513,0.238),(-0.047,0.75,0.293,0.164),(0.055,0.723,0.134,0.08),
        (0.174,0.688,0.073,0.003)],'lilac',10,0.53)
    strand(group,'Curl',[(0,0.31,0.934,0.075),(-0.128,0.23,1.131,0.051),(-0.34,0.18,1.19,0.031),
                         (-0.48,0.174,1.108,0.015),(-0.518,0.181,1.009,0.001)],'dawn',6)
    for index in range(3):
        ball('04 Ribbons','Gold pin',(0.522+index*0.052,0.71-index*0.023,0.435+index*0.053),(0.062,0.037,0.065),'gold',10,5)
    grid('06 Collar','Shoulder wrap',[[(width*sin(tau*step/20),depth*cos(tau*step/20),up) for step in range(20)]
         for up,width,depth in [(-1.514,0.54,0.293),(-1.376,0.73,0.385),(-1.231,0.69,0.397),(-1.015,0.361,0.26),(-0.882,0.28,0.268)]],'collar')
    ball('06 Collar','Scarf',(0,0,-0.962),(0.389,0.341,0.143),'satin',18,9)
    ball('06 Collar','Clasp',(0,0.348,-1.109),(0.079,0.05,0.079),'gold')


def specs():
    group='05 Glasses'
    for sign in [-1,1]:
        ring=[]
        for index in range(33):
            angle=tau*index/32.
            ring.append(((0.33+0.27*cos(angle))*sign,0.727-0.043*cos(angle),-0.149+0.241*sin(angle),0.013))
        strand(group,'Rim',ring,'frame',6)
        strand(group,'Arm',[(0.59*sign,0.69,-0.112,0.018),(0.76*sign,0.316,-0.098,0.018),
                            (0.806*sign,0.037,-0.151,0.016),(0.826*sign,-0.087,-0.19,0.014)],'gold',6)
    strand(group,'Bridge',[(-0.066,0.771,-0.155,0.014),(0.,0.776,-0.127,0.015),(0.066,0.771,-0.155,0.014)],'gold',6)


def build(name):
    global dressed,skin,ink,brow_color
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts.clear()
    materials.clear()
    dressed=name=='ribbon'
    skin='skin' if dressed else 'porcelain'
    ink='lash' if dressed else 'clay'
    brow_color='hair' if dressed else 'clay-light'
    face()
    eyes()
    if dressed:
        hair()
        specs()
    directory=ROOT/'characters'/name
    directory.mkdir(exist_ok=True, parents=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type=='VIEW_3D'):
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.region_3d.view_location=(0,0,0.34)
        space.region_3d.view_distance=0.86
        space.region_3d.view_rotation=(0.7071068,0.7071068,0,0)
        space.region_3d.view_perspective='ORTHO'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(directory/'model.blend'),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(directory/'model.glb'),export_format='GLB',export_yup=True,export_extras=True)


for style in ['shared-head','ribbon']:
    build(style)
