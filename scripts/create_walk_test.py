import bpy, math, os
from mathutils import Vector

OUT=os.path.abspath("output/frames"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)

def material(n,c,metal=0,rough=.5,em=None,power=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 b=m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
 if em: b.inputs["Emission Color"].default_value=(*em,1); b.inputs["Emission Strength"].default_value=power
 return m
black=material("Graphite",(.014,.018,.026),rough=.34); hair=material("Hair black",(.006,.008,.013),rough=.3)
red=material("Crimson",(.75,.006,.018),.12,.28,(1,.002,.012),2.4); glow=material("Aura sparks",(1,.01,.02),0,.3,(1,.002,.01),5)
white=material("Silver white",(.86,.9,.96),.4,.25); skin=material("Face",(.72,.48,.35)); green=material("Pendant green",(.02,.55,.2),.3); gold=material("Gold",(.95,.56,.04),.8,.22)
ground=material("Night stone",(.035,.05,.075)); rock=material("Mountain",(.08,.11,.16))
def smooth(o,m):
 o.data.materials.append(m)
 if o.type=="MESH":
  for p in o.data.polygons:p.use_smooth=True
 return o
def sphere(n,loc,sc,m,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=loc);o=bpy.context.object;o.name=n;o.scale=sc;smooth(o,m)
 if parent:o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
 return o
def rounded(n,loc,sc,m,parent=None,bevel=.13):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=sc;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new("Soft sculpted edges","BEVEL");mod.width=bevel;mod.segments=4;o.modifiers.new("Weighted normals","WEIGHTED_NORMAL");smooth(o,m)
 if parent:o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
 return o
def rod(n,a,b,r,m,parent=None):
 d=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=d.length,location=(Vector(a)+Vector(b))/2);o=bpy.context.object;o.name=n;o.rotation_mode="QUATERNION";o.rotation_quaternion=d.to_track_quat("Z","Y");smooth(o,m)
 mod=o.modifiers.new("Rounded ends","BEVEL");mod.width=r*.3;mod.segments=3
 if parent:o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
 return o

rounded("Stage",(0,0,-.22),(200,200,.35),ground,bevel=.1)
for i in range(10):sphere("Distant mountain",(-8+i*1.8,5,1.4+(i%3)*.5),(1.5,1.1,2.7),rock)
root=bpy.data.objects.new("ARTHUR | animated root",None);bpy.context.collection.objects.link(root)
rounded("Black shirt",(0,0,1.75),(.92,.48,1.12),black,root,.2)
sphere("Head",(0,0,2.65),(.53,.46,.57),skin,root)
sphere("Stylized black face",(0,-.405,2.66),(.43,.12,.43),black,root)
for x in (-.17,.17):
 sphere("Eye white",(x,-.515,2.76),(.075,.035,.085),white,root)
 sphere("Pupil",(x,-.548,2.755),(.028,.018,.038),black,root)
# smile curve
cu=bpy.data.curves.new("Smile","CURVE");cu.dimensions="3D";cu.bevel_depth=.018;cu.bevel_resolution=3
sp=cu.splines.new("BEZIER");sp.bezier_points.add(2)
for p,co in zip(sp.bezier_points,[(-.13,-.53,2.52),(0,-.55,2.48),(.13,-.53,2.52)]):p.co=co;p.handle_left_type="AUTO";p.handle_right_type="AUTO"
o=bpy.data.objects.new("Smile",cu);bpy.context.collection.objects.link(o);cu.materials.append(white);o.parent=root
sphere("Hair crown",(0,.02,3.08),(.58,.49,.32),hair,root)
for x,y,z in [(-.42,-.03,3.02),(-.22,-.12,3.18),(.02,-.1,3.22),(.28,-.02,3.13),(.43,.08,3.03),(-.12,.2,3.17)]:
 sphere("Sculpted hair lock",(x,y,z),(.25,.22,.17),hair,root)
for x in (-.32,.02,.31):sphere("Red hair streak",(x,-.2,3.19),(.075,.1,.18),red,root)
for x in (-.55,.55):
 sphere("Silver headphone cup",(x,-.02,2.72),(.13,.18,.24),white,root)
 sphere("Dark headphone inset",(x,-.17,2.72),(.07,.045,.14),black,root)
# headband
cu=bpy.data.curves.new("Headphone band","CURVE");cu.dimensions="3D";cu.bevel_depth=.05;cu.bevel_resolution=4
sp=cu.splines.new("POLY");sp.points.add(24)
for i,p in enumerate(sp.points):
 t=math.pi-math.pi*i/24;p.co=(.55*math.cos(t),.01,2.78+.55*math.sin(t),1)
o=bpy.data.objects.new("Headphone band",cu);bpy.context.collection.objects.link(o);cu.materials.append(white);o.parent=root
rod("Chain left",(-.27,-.3,2.12),(-.12,-.36,1.96),.025,gold,root);rod("Chain right",(.27,-.3,2.12),(.12,-.36,1.96),.025,gold,root)
rounded("LIMITED U pendant",(0,-.405,1.91),(.22,.08,.29),green,root,.03)
cu=bpy.data.curves.new("Pendant engraving","FONT");cu.body="LIMITED U";cu.size=.047;cu.extrude=.001
o=bpy.data.objects.new("Pendant inscription",cu);bpy.context.collection.objects.link(o);cu.materials.append(white);o.location=(-.105,-.452,1.9);o.rotation_euler=(math.pi/2,0,0);o.parent=root
rounded("Back accessory",(0,.34,1.82),(.64,.28,.84),black,root,.15)

limbs=[]
for side,x in [("left",-.29),("right",.29)]:
 pivot=bpy.data.objects.new(side+" leg pivot",None);bpy.context.collection.objects.link(pivot);pivot.parent=root;pivot.location=(x,0,1.28)
 rounded(side+" trouser",(x,0,.82),(.34,.42,.95),black,pivot,.12)
 rounded(side+" sneaker",(x,-.1,.29),(.4,.62,.22),black,pivot,.08)
 rounded(side+" white sole",(x,-.1,.17),(.42,.64,.09),white,pivot,.03);limbs.append((pivot,side,"leg"))
for side,x in [("left",-.55),("right",.55)]:
 pivot=bpy.data.objects.new(side+" arm pivot",None);bpy.context.collection.objects.link(pivot);pivot.parent=root;pivot.location=(x,0,2.1)
 sphere(side+" sleeve",(x,0,1.78),(.22,.24,.43),black,pivot);sphere(side+" hand",(x,-.02,1.47),(.16,.17,.17),skin,pivot);limbs.append((pivot,side,"arm"))

rings=[]
for i in range(3):
 bpy.ops.mesh.primitive_torus_add(major_radius=1.03+i*.18,minor_radius=.018,major_segments=48,minor_segments=8,location=(0,0,1.65+i*.28))
 o=bpy.context.object;o.name="Aura | red energy ring";o.data.materials.append(red);o.parent=root;rings.append(o)
for i in range(22):
 a=i*2.399;r=1+.18*math.sin(i*1.7);z=.55+(i%9)*.31
 sphere("Aura | floating spark",(r*math.cos(a),r*math.sin(a),z),(.035,)*3,glow,root)

scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=120;scene.render.fps=24
for f in range(1,121,6):
 progress=(f-1)/119;root.location=(0,-1.8+3.6*progress,.045*math.sin(progress*math.pi*8));root.keyframe_insert(data_path="location",frame=f)
 for obj,side,kind in limbs:
  phase=f/120*math.tau*2+(0 if side=="left" else math.pi)
  obj.rotation_euler[0]=(.42 if kind=="leg" else .34)*math.sin(phase)*(1 if kind=="leg" else -1)
  obj.keyframe_insert(data_path="rotation_euler",frame=f)
 for i,o in enumerate(rings):
  o.rotation_euler[2]=f*.035*(1 if i%2==0 else -1);o.keyframe_insert(data_path="rotation_euler",frame=f)
for ob in bpy.data.objects:
 if ob.animation_data and ob.animation_data.action:
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation="BEZIER"

bpy.ops.object.camera_add(location=(4.7,-8.8,3.7));cam=bpy.context.object;cam.name="Camera | tracking Arthur";scene.camera=cam;cam.parent=root;cam.matrix_parent_inverse=root.matrix_world.inverted()
target=bpy.data.objects.new("Camera target",None);bpy.context.collection.objects.link(target);target.parent=root;target.location=(0,0,1.72)
c=cam.constraints.new("TRACK_TO");c.target=target;c.track_axis="TRACK_NEGATIVE_Z";c.up_axis="UP_Y"
cam.data.lens=52;cam.data.dof.use_dof=True;cam.data.dof.focus_object=target;cam.data.dof.aperture_fstop=5.6

bpy.ops.object.light_add(type="AREA",location=(1.5,-4.5,6));key=bpy.context.object;key.data.energy=850;key.data.shape="DISK";key.data.size=5
bpy.ops.object.light_add(type="AREA",location=(-4,1.5,3.8));rim=bpy.context.object;rim.data.energy=1100;rim.data.color=(1,.015,.025);rim.data.size=4
bpy.ops.object.light_add(type="AREA",location=(3,2,4.5));fill=bpy.context.object;fill.data.energy=500;fill.data.color=(.3,.48,1);fill.data.size=4
scene.world.color=(.018,.025,.04);scene.render.engine="CYCLES";scene.cycles.samples=12;scene.cycles.use_denoising=True
scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA"
scene.view_settings.view_transform="AgX";scene.render.filepath=OUT+"/frame_"
scene.frame_set(1);bpy.ops.render.render(animation=True)
print("Rendered 120 frames to",OUT)
