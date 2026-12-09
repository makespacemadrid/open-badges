#!/usr/bin/env python3
"""Empaqueta body.stl + details.stl en un 3MF de OrcaSlicer / Bambu Studio donde
cada medalla es UN objeto con DOS partes (cuerpo y detalles). Filamento 1 =
amarillo, filamento 2 = negro; la versión decide qué parte lleva cada uno.

Si se cargan los STL sueltos, el laminador los trata como dos objetos que se
solapan: avisa de «regiones flotantes» y de colisión entre ellos.

Uso:
  python make3mf.py [--negro]                        → winter-party-2026-<versión>.3mf (1 medalla)
  python make3mf.py [--negro] layout-a1mini-14.json  → plate-a1mini-14-<versión>.3mf (cama)
  versión: amarillo-negro (por defecto: cuerpo amarillo, detalles negros) o
           negro-amarillo (--negro: cuerpo negro, detalles amarillos)

Formato: el nativo de Orca/Bambu (extensión de producción 3MF). Cada objeto
lleva su malla en 3D/Objects/, con un sub-objeto por parte, y
Metadata/model_settings.config asigna el filamento de cada <part>. El formato
de PrusaSlicer (Slic3r_PE_model.config) NO sirve: Orca funde las partes en una
sola y pierde los filamentos.
"""
import json, os, sys, uuid, zipfile
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
# Filamento 1 = amarillo y 2 = negro en las dos versiones (mismo mapeo del AMS).
YELLOW, BLACK = 1, 2
args = [a for a in sys.argv[1:] if not a.startswith("--")]
theme = "negro" if "--negro" in sys.argv else "amarillo"
if theme == "amarillo":   # cuerpo amarillo, detalles negros
    PARTS = [("cuerpo amarillo", "body.stl", YELLOW), ("detalles negros", "details.stl", BLACK)]
else:                     # cuerpo negro, detalles amarillos
    PARTS = [("cuerpo negro", "body.stl", BLACK), ("detalles amarillos", "details.stl", YELLOW)]
suffix = "amarillo-negro" if theme == "amarillo" else "negro-amarillo"
BED_CENTER = (90.0, 90.0)  # A1 mini: 180 × 180

meshes = [(name, trimesh.load(os.path.join(HERE, fn)), ext) for name, fn, ext in PARTS]

if args:
    placements = json.load(open(args[0]))["pieces"]
    base = os.path.splitext(os.path.basename(args[0]))[0].replace("layout-", "plate-")
    out = os.path.join(HERE, f"{base}-{suffix}.3mf")
else:
    placements = [(*BED_CENTER, 0.0)]
    out = os.path.join(HERE, f"winter-party-2026-{suffix}.3mf")

NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
      'requiredextensions="p"')
MODEL_TYPE = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"


def f(v):
    return f"{v:.6f}".rstrip("0").rstrip(".") or "0"


def uid():
    return str(uuid.uuid4())


def mesh_xml(obj_id, m):
    v = "\n".join(f'     <vertex x="{f(x)}" y="{f(y)}" z="{f(z)}"/>' for x, y, z in m.vertices)
    t = "\n".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return (f'  <object id="{obj_id}" p:UUID="{uid()}" type="model">\n   <mesh>\n'
            f'    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{t}\n    </triangles>\n'
            f'   </mesh>\n  </object>')


# La malla XML es igual para todas las medallas salvo el id: se genera una vez.
mesh_body = {name: mesh_xml("{ID}", m) for name, m, _ in meshes}

files = {}
resources, items, rels, cfg_objects, cfg_instances = [], [], [], [], []
next_id = 1
for k, (x, y, rot) in enumerate(placements, start=1):
    path = f"3D/Objects/medalla_{k}.model"
    part_ids = []
    sub = []
    for name, _, ext in meshes:
        part_ids.append((next_id, name, ext))
        sub.append(mesh_body[name].replace('id="{ID}"', f'id="{next_id}"', 1))
        next_id += 1
    files[path] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" '
                   f'xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                   f' <resources>\n' + "\n".join(sub) + '\n </resources>\n <build/>\n</model>\n')
    rels.append(f' <Relationship Target="/{path}" Id="rel-{k}" Type="{MODEL_TYPE}"/>')

    obj_id = next_id
    next_id += 1
    comps = "\n".join(f'    <component p:path="/{path}" objectid="{pid}" p:UUID="{uid()}" '
                      f'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for pid, _, _ in part_ids)
    resources.append(f'  <object id="{obj_id}" p:UUID="{uid()}" type="model">\n'
                     f'   <components>\n{comps}\n   </components>\n  </object>')
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    # 3MF: matriz 4×3 por filas, vector fila (x' = x·M) → giro antihorario
    items.append(f'  <item objectid="{obj_id}" p:UUID="{uid()}" transform="{f(c)} {f(s)} 0 '
                 f'{f(-s)} {f(c)} 0 0 0 1 {f(x)} {f(y)} 0" printable="1"/>')

    parts_cfg = "\n".join(
        f'    <part id="{pid}" subtype="normal_part">\n'
        f'      <metadata key="name" value="{name}"/>\n'
        f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
        f'      <metadata key="extruder" value="{ext}"/>\n'
        f'    </part>' for pid, name, ext in part_ids)
    cfg_objects.append(f'  <object id="{obj_id}">\n'
                       f'    <metadata key="name" value="winter-party-{k:02d}"/>\n'
                       f'    <metadata key="extruder" value="{PARTS[0][2]}"/>\n{parts_cfg}\n  </object>')
    cfg_instances.append(f'    <model_instance>\n'
                         f'      <metadata key="object_id" value="{obj_id}"/>\n'
                         f'      <metadata key="instance_id" value="0"/>\n'
                         f'      <metadata key="identify_id" value="{100 + k}"/>\n'
                         f'    </model_instance>')

files["3D/3dmodel.model"] = (
    f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
    # Versión baja a propósito: Orca/Bambu rechazan (CLI) o avisan (GUI) si el
    # 3MF dice venir de una versión más nueva que la instalada.
    ' <metadata name="Application">BambuStudio-01.08.00.00</metadata>\n'
    ' <metadata name="OrcaSlicer">2.0.0</metadata>\n'
    ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
    ' <metadata name="Title">Winter Party 2026 - Makespace Madrid</metadata>\n'
    ' <resources>\n' + "\n".join(resources) + '\n </resources>\n'
    f' <build p:UUID="{uid()}">\n' + "\n".join(items) + '\n </build>\n</model>\n')
files["3D/_rels/3dmodel.model.rels"] = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    + "\n".join(rels) + '\n</Relationships>\n')
files["Metadata/model_settings.config"] = (
    '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(cfg_objects) + '\n'
    '  <plate>\n    <metadata key="plater_id" value="1"/>\n'
    '    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n'
    + "\n".join(cfg_instances) + '\n  </plate>\n  <assemble>\n  </assemble>\n</config>\n')
files["[Content_Types].xml"] = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
    ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
    ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
    ' <Default Extension="png" ContentType="image/png"/>\n'
    ' <Default Extension="config" ContentType="text/xml"/>\n'
    '</Types>\n')
files["_rels/.rels"] = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    f' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{MODEL_TYPE}"/>\n'
    '</Relationships>\n')

# Ajustes de proyecto para Orca: A1 mini 0.4, «0.20mm Standard @BBL A1M» sin
# torre de purga y con perímetros Arachne, dos «Bambu PLA Basic» (amarillo y
# negro). Sin ellos Orca coloca las piezas como si la cama fuese de 200 mm.
# orca_project_settings.json sale de un proyecto exportado por OrcaSlicer 2.5.3.
ps = os.path.join(HERE, "orca_project_settings.json")
if os.path.exists(ps):
    files["Metadata/project_settings.config"] = open(ps).read()

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name in ["[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model",
                 "3D/_rels/3dmodel.model.rels", "Metadata/model_settings.config"]:
        z.writestr(name, files.pop(name))
    for name, data in files.items():
        z.writestr(name, data)
print(f"{out}: {len(placements)} medalla(s); partes "
      + ", ".join(f"{n} → filamento {e}" for n, _, e in meshes))
