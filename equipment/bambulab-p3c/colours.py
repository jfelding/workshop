"""Assign filaments to a sliced Bambu 3MF so the command line can slice it again in several colours.

Pass 2 of the route in `automation.md` ("Multi-colour slicing from the command line"). Input is the
job.3mf that pass 1 wrote (every object on filament 1, all filaments loaded); output is a 3MF to slice
with `BambuStudio --slice 0 --export-3mf job.3mf <out.3mf>` and no other settings.

    python3 -I colours.py pass1/job.3mf pass2_in.3mf plan.json

plan.json, filament numbers 1-based as loaded in pass 1:

    {"objects": {
       "pipe":     {"extruder": 4, "bands": [[0, 5.2, 5], [5.2, 6.9, 1], [6.9, 120, 4]],
                    "settings": {"enable_support": "1", "support_type": "tree(auto)"}},
       "stickman": {"extruder": 3, "parts": {"stickman_2": 2, "stickman_3": 2}},
       "base":     {"extruder": 1}},
     "project": {"prime_volume_mode": "Saving"}}

An object key matches any object whose name contains it; every object needs one. "parts" sets parts of a
multi-part object by name. "bands" are [min_z, max_z, filament] colour bands, written to
Metadata/layer_config_ranges.xml (Bambu ignores them inside model_settings.config). "project" overrides
project settings.
"""
import json
import re
import sys
import zipfile

src, dst, plan_file = sys.argv[1:4]
plan = json.load(open(plan_file))
with zipfile.ZipFile(src) as z:
    files = {n: z.read(n) for n in z.namelist() if not n.endswith(('.gcode', '.md5'))}
ms = files['Metadata/model_settings.config'].decode()
bands = {}


def edit_object(block):
    name = re.search(r'<metadata key="name" value="([^"]*)"', block).group(1)
    spec = next((s for k, s in plan['objects'].items() if k in name), None)
    if spec is None:
        raise SystemExit(f'no plan for object {name}')
    block = re.sub(r'(<object id="\d+">\s*<metadata key="name" value="[^"]*"/>\s*<metadata key="extruder" value=")\d+',
                   rf'\g<1>{spec["extruder"]}', block, count=1)
    for part, e in spec.get('parts', {}).items():
        block, n = re.subn(rf'(<metadata key="name" value="{re.escape(part)}"/>\s*<metadata key="matrix" value="[^"]*"/>)',
                           rf'\g<1>\n      <metadata key="extruder" value="{e}"/>', block)
        if n != 1:
            raise SystemExit(f'part {part} found {n} times in {name}')
    extra = ''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in spec.get('settings', {}).items())
    if extra:
        block = block.replace('    <part ', extra + '    <part ', 1)
    if spec.get('bands'):
        bands[name] = spec['bands']
    print(name, '->', spec['extruder'], spec.get('parts', ''), 'bands' if spec.get('bands') else '')
    return block


order = re.findall(r'<object id="\d+">\s*<metadata key="name" value="([^"]*)"', ms)
ms = re.sub(r'  <object id="\d+">.*?  </object>', lambda m: edit_object(m.group(0)), ms, flags=re.S)
files['Metadata/model_settings.config'] = ms.encode()

if bands:  # objects are numbered by their order in model_settings.config, from 1
    x = '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n'
    for i, name in enumerate(order, 1):
        if name in bands:
            x += f' <object id="{i}">\n'
            for lo, hi, e in bands[name]:
                x += (f'  <range min_z="{lo}" max_z="{hi}">\n   <option opt_key="extruder">{e}</option>\n'
                      f'   <option opt_key="layer_height">0.2</option>\n  </range>\n')
            x += ' </object>\n'
    files['Metadata/layer_config_ranges.xml'] = (x + '</objects>\n').encode()

ps = json.loads(files['Metadata/project_settings.config'])
ps.update(plan.get('project', {}))
files['Metadata/project_settings.config'] = json.dumps(ps, indent=4).encode()

with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as out:
    for n, b in files.items():
        out.writestr(n, b)
