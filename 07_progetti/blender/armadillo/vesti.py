"""Materiale con le texture dipinte sul armadillo leggero aperto; poi salva."""
import bpy
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+r"07_progetti/blender/armadillo/")
m=bpy.data.materials.get("M_Armadillo") or bpy.data.materials.new("M_Armadillo"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; out=N("ShaderNodeOutputMaterial"); b=N("ShaderNodeBsdfPrincipled"); L(b.outputs[0],out.inputs[0])
def im(n,dati):
    i=bpy.data.images.get(n); 
    if i: bpy.data.images.remove(i)
    i=bpy.data.images.load(D+"texture/"+n); i.colorspace_settings.name="Non-Color" if dati else "sRGB"; x=N("ShaderNodeTexImage"); x.image=i; return x.outputs[0]
c=im("T_Armadillo_BaseColor.png",False); o=im("T_Armadillo_ORM.png",True); s=N("ShaderNodeSeparateColor"); L(o,s.inputs[0]); L(c,b.inputs["Base Color"]); L(s.outputs[1],b.inputs["Roughness"]); k=N("ShaderNodeNormalMap"); L(im("T_Armadillo_Normal_GL.png",True),k.inputs["Color"]); L(k.outputs[0],b.inputs["Normal"])
for ob in bpy.data.objects:
    if ob.type=="MESH" and ob.name.startswith("Armadillo"): ob.data.materials.clear(); ob.data.materials.append(m)
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type=="VIEW_3D": a.spaces.active.shading.type="MATERIAL"; a.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=D+"armadillo_leggero_v001.blend"); result={"ok":True}
