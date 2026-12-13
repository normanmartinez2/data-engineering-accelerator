"""Offline editable Draw.io DAG from approved incremental metadata (not a general renderer)."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
from scripts.incremental.plan import compile_plan


def need(ok,msg):
    if not ok: raise ValueError(msg)

def generate(nodes):
    # nodes: ordered tuples (id, label, dependency IDs); stable topological layout
    ids=set();depth={};slots={};tree=ET.Element('mxfile',{'host':'app.diagrams.net'});page=ET.SubElement(tree,'diagram',{'id':'pipeline','name':'Pipeline DAG'});model=ET.SubElement(page,'mxGraphModel',{'grid':'1','gridSize':'10','page':'1','pageWidth':'1600','pageHeight':'1200'});root=ET.SubElement(model,'root')
    ET.SubElement(root,'mxCell',{'id':'0'});ET.SubElement(root,'mxCell',{'id':'1','parent':'0'})
    for ident,label,deps in nodes:
        need(isinstance(ident,str) and ident not in ids and all(d in ids for d in deps),'Unique topologically ordered nodes required');ids.add(ident)
        level=max((depth[d]+1 for d in deps),default=0);depth[ident]=level;slot=slots.get(level,0);slots[level]=slot+1
        cell=ET.SubElement(root,'mxCell',{'id':'n-'+ident,'parent':'1','value':label,'vertex':'1','style':'rounded=1;whiteSpace=wrap;html=0;fillColor=#dae8fc;strokeColor=#6c8ebf;'});ET.SubElement(cell,'mxGeometry',{'x':str(40+level*240),'y':str(40+slot*100),'width':'190','height':'65','as':'geometry'})
        for d in deps:
            edge=ET.SubElement(root,'mxCell',{'id':'e-'+d+'--'+ident,'parent':'1','edge':'1','source':'n-'+d,'target':'n-'+ident,'style':'edgeStyle=orthogonalEdgeStyle;rounded=0;endArrow=block;'});ET.SubElement(edge,'mxGeometry',{'relative':'1','as':'geometry'})
    ET.indent(tree,space='  ');return ET.tostring(tree,encoding='utf-8',xml_declaration=True)

def validate(raw):
    need(len(raw)<=1024*1024 and b'\x00' not in raw and b'<!' not in raw,'Unsupported/unsafe XML');tree=ET.fromstring(raw);need(tree.tag=='mxfile','Invalid Draw.io document')
    for page in tree.findall('diagram'):
        root=page.find('mxGraphModel/root');need(root is not None,'Missing graph root');cells=root.findall('mxCell');ids={x.get('id') for x in cells};need(len(ids)==len(cells) and {'0','1'}<=ids,'Duplicate or missing cell IDs')
        for c in cells:
            need(c.get('parent') is None or c.get('parent') in ids,'Broken parent')
            if c.get('edge')=='1':need(c.get('source') in ids and c.get('target') in ids,'Broken edge')
            if c.get('vertex')=='1' or c.get('edge')=='1':need(c.find('mxGeometry') is not None,'Missing geometry')
    need(bool(tree.findall('diagram')),'Missing page');return True

def generate_manifest(path):
    import yaml
    need(path.is_file() and path.stat().st_size<=1024*1024,'Bounded manifest file required')
    plan=compile_plan(yaml.safe_load(path.read_text(encoding='utf-8')))
    return generate([(n,n+'\n'+plan['nodes'][n]['operation'],plan['nodes'][n]['depends_on']) for n in plan['order']])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',required=True);p.add_argument('--destination',required=True);a=p.parse_args()
    try:
        # inspected plan object is mapped in generate_manifest below
        raw=generate_manifest(Path(a.manifest));validate(raw);dest=Path(a.destination);need(dest.suffix=='.drawio' and dest.parent.is_dir(),'Choose a .drawio file in an existing directory')
        with dest.open('xb') as f:f.write(raw)
        print('Editable Draw.io XML created and structurally validated. Visual rendering not checked.');return 0
    except (ValueError,OSError,ET.ParseError) as exc:p.exit(2,str(exc)+'\n')

if __name__=='__main__':raise SystemExit(main())
