"""Create a Synfig scene from DragonBones joint transforms, then render a reusable walk cycle."""
import json,os,subprocess
from pathlib import Path
from xml.etree.ElementTree import Element,SubElement,tostring
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
A=ROOT/"assets"
def prepare():
    front=Image.open(A/"front.png").convert("RGBA")
    # Keep the original hands in the upper-body image.
    upper=front.copy()
    mask=Image.new("L",front.size);d=ImageDraw.Draw(mask)
    d.polygon([(0,0),(247,0),(247,348),(177,348),(177,320),(104,320),(104,348),(0,348)],fill=255)
    import PIL.ImageChops as IC
    upper.putalpha(IC.multiply(front.getchannel("A"),mask));upper.save(A/"upper.png")
    for name,poly in {"leg_l":[(103,314),(141,314),(141,505),(77,505),(77,465),(94,385)],"leg_r":[(142,314),(178,314),(191,454),(211,505),(142,505)]}.items():
        leg=front.copy();m=Image.new("L",front.size);ImageDraw.Draw(m).polygon(poly,fill=255)
        leg.putalpha(IC.multiply(front.getchannel("A"),m));leg.save(A/(name+".png"))
        # Split at the knee with a small overlap for the hinge.
        for part,rect in [("thigh",(0,0,247,396)),("shin",(0,386,247,505))]:
            piece=Image.new("RGBA",front.size);piece.paste(leg.crop(rect),rect[:2]);piece.save(A/(name+"_"+part+".png"))
def el(parent,tag,**kw):return SubElement(parent,tag,{k:str(v) for k,v in kw.items()})
def layer(parent,kind,name):return el(parent,"layer",type=kind,active="true",desc=name,version="0.1")
def param(parent,name):return el(parent,"param",name=name)
def val(parent,kind,value):
    if kind=="vector":
        item=el(parent,kind);el(item,"x").text=str(value[0]);el(item,"y").text=str(value[1])
    elif kind=="string":el(parent,kind).text=str(value)
    else:el(parent,kind,value=value)
def tween(parent,kind,values):
    a=el(parent,"animated",type=kind)
    for f,v in values:val(el(a,"waypoint",time=f"{f}f",before="linear",after="linear"),kind,v)
def group(parent,name):
    return el(param(layer(parent,"group",name),"canvas"),"canvas")
def bitmap(parent,name,keys):
    l=layer(parent,"import",name);val(param(l,"filename"),"string",A/(name+".png"))
    for n,x,y in [("tl",-123.5,252.5),("br",123.5,-252.5)]:
        tween(param(l,n),"vector",[(k["f"],(x,y-k["bob"])) for k in keys])
    val(param(l,"gamma_adjust"),"real",1)
def rotate(parent,pivot,keys,name):
    l=layer(parent,"rotate",name);val(param(l,"origin"),"vector",(pivot[0]-123.5,252.5-pivot[1]))
    tween(param(l,"amount"),"angle",[(k["f"],-k[name]) for k in keys])
def main():
    prepare()
    keys=json.loads(subprocess.check_output(["node",str(ROOT/"motion.js")]))
    r=Element("canvas",version="1.2",width="247",height="505",fps="24",**{"begin-time":"0f","end-time":"47f","view-box":"-123.5 252.5 123.5 -252.5","bgcolor":"0 0 0 0"})
    for side,pivot in [("r",(160,321)),("l",(119,321))]:
        c=group(r,side)
        shin=group(c,"shin");bitmap(shin,"leg_"+side+"_shin",keys)
        rotate(shin,(116 if side=="l" else 168,391),keys,"k"+side)
        bitmap(c,"leg_"+side+"_thigh",keys);rotate(c,pivot,keys,side)
    c=group(r,"torso");bitmap(c,"upper",keys);rotate(c,(142,320),keys,"head")
    output=ROOT/"cycle";output.mkdir(exist_ok=True)
    target=output/"walk.sif";target.write_bytes(tostring(r))
    subprocess.run([os.environ.get("SYNFIG","synfig"),str(target),"-t","png","-o",str(output/"walk.png")],check=True)
    assert len(list(output.glob("walk.*.png")))==48
if __name__=="__main__":main()
