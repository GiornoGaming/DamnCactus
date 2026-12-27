"""Le quattro maglie che si ripetono nella catena, una per FBX, per farla scorrere in Unreal: X avanti, Z fuori dalla barra, origine sul giro. blender -b --factory-startup -P maglie_unreal.py"""
import bpy,numpy as np,math; from mathutils import Matrix,Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"02_modelli/props/motosega/"); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+"SM_Motosega_Catena.fbx"); o=next(x for x in bpy.data.objects if x.type=="MESH"); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); o.parent=None; P=np.array([v.co[:] for v in o.data.vertices]); k=100 if np.ptp(P[:,2])<5 else 1
r,L=4.02,2*26.8+2*math.pi*4.02; n=56; p=L/n; o.data.transform(Matrix.Scale(k,4)); P*=k; print("MAG",P.min(0).round(2),P.max(0).round(2)); z0=-13.4; yc=(P[:,1].min()+P[:,1].max())/2       # il pezzo ha l'origine al centro del giro
bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.mesh.separate(type="LOOSE"); gr={i:[] for i in range(4)}
for q in list(bpy.context.selected_objects):
    c=np.array([v.co[:] for v in q.data.vertices]).mean(0); s=(c[2]-z0)/p
    if c[0]>0 and 4<=s<8: gr[int(s)-4].append(q)
for i,L_ in gr.items():
    print("MAG",i,len(L_)); bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in L_]; bpy.context.view_layer.objects.active=L_[0]; bpy.ops.object.join(); q=bpy.context.view_layer.objects.active; q.name=q.data.name=f"SM_Motosega_Maglia{i+1}"
    # x_nuovo = z - centro, z_nuovo = x - r (fuori), y_nuovo: si gira attorno a Y, quindi y resta e il verso si conserva con x -> z e z -> x (specchio) piu' y -> -y
    M=Matrix(((0,0,1,-(z0+(4+i+.5)*p)),(0,-1,0,yc),(1,0,0,-r),(0,0,0,1))); assert M.to_3x3().determinant()>0; q.data.transform(M); bpy.context.scene.unit_settings.scale_length=.01
    bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); bpy.ops.export_scene.fbx(filepath=D+f"SM_Motosega_Maglia{i+1}.fbx",use_selection=True,object_types={"MESH"},axis_forward="-Y",axis_up="Z",apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",mesh_smooth_type="FACE",bake_anim=False); v=np.array([w.co[:] for w in q.data.vertices]); print("MAG",i,v.min(0).round(2),v.max(0).round(2),[m.name for m in q.data.materials])
