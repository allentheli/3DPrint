"""Put one of Bambu Studio's own filament presets into a slot of a project's filament list, for print files written
from Allen's own project (the template), e.g. PETG for a support interface on his X2D's second nozzle.

The presets are Bambu's public profiles (github.com/bambulab/BambuStudio, resources/profiles/BBL); the few files a
preset needs (it and its `inherits` chain) are downloaded once into a cache folder outside git and merged, parent
first. Nothing about Allen is sent: only the preset's file names are fetched.

Checked 2026-12-13: rebuilding his "Bambu PLA Basic @BBL X2D 0.4 nozzle" this way matches 130 of the 135
per-filament settings in his Taipei project. The others are the preset name, the nozzle-variant labels (kept from the
slot), a number format ("12" vs "12.0") and two values his newer Bambu Studio sets the same for every filament
(`filament_preheat_temperature_delta`, `long_retractions_when_ec`: kept from the slot).

    python bambu_filament.py "Bambu PETG Basic @BBL X2D 0.4 nozzle"     # prints the merged preset's main values
"""
import json
import os
import sys
import urllib.parse
import urllib.request

RAW = 'https://raw.githubusercontent.com/bambulab/BambuStudio/master/resources/profiles/'
CACHE = 'output/knit-gift/template/bambu-profiles'
KEEP = {'filament_extruder_variant', 'filament_self_index', 'filament_preheat_temperature_delta',
        'long_retractions_when_ec', 'filament_settings_id'}


def _get(rel, cache):
    path = os.path.join(cache, rel)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with urllib.request.urlopen(RAW + urllib.parse.quote(rel), timeout=60) as r:
            data = r.read()
        json.loads(data)
        open(path, 'wb').write(data)
    return json.load(open(path))


def resolve(name, cache=CACHE):
    """the preset `name` merged along its inherits chain (BBL vendor profiles)"""
    idx = _get('BBL.json', cache)
    where = {e['name']: e['sub_path'] for sec in ('filament_list', 'process_list', 'machine_list') for e in idx[sec]}
    chain = []
    while name:
        if name not in where:
            raise KeyError(f'no Bambu preset named {name!r}')
        d = _get('BBL/' + where[name], cache)
        chain.append(d)
        name = d.get('inherits')
    out = {}
    for d in reversed(chain):
        out.update(d)
    return out


def set_slot(cfg, slot, name, colour, cache=CACHE, plate_temps_from=None):
    """Make filament `slot` (1-based) of project settings `cfg` (the parsed project_settings.config) the preset
    `name` in `colour`. With plate_temps_from=k, the slot's plate temperatures are copied from slot k: his printer
    heats the plate to the hottest filament on it, and an interface filament never touches the plate.
    Returns the number of settings written."""
    prof = resolve(name, cache)
    nf = len(cfg['filament_settings_id'])
    i = slot - 1
    n = 0
    for k, v in cfg.items():
        if not isinstance(v, list) or k not in prof or k in KEEP or len(v) % nf:
            continue
        b = len(v) // nf
        pv = prof[k] if isinstance(prof[k], list) else [prof[k]]
        if len(pv) == 1 and b > 1:
            pv = pv * b
        if len(pv) != b:
            raise ValueError(f'{k}: the preset has {len(pv)} values, the project {b} per filament')
        v[i * b:(i + 1) * b] = [str(x) for x in pv]
        n += 1
    cfg['filament_settings_id'][i] = name
    for k in ('filament_colour', 'filament_multi_colour'):
        if k in cfg:
            cfg[k][i] = colour
    if 'filament_colour_type' in cfg:
        cfg['filament_colour_type'][i] = '2'
    if 'filament_ids' in cfg:
        cfg['filament_ids'][i] = prof.get('filament_id', cfg['filament_ids'][i])
    if plate_temps_from:
        j = plate_temps_from - 1
        for k, v in cfg.items():
            if (k.endswith('_plate_temp') or k.endswith('_plate_temp_initial_layer')) and isinstance(v, list) \
                    and len(v) == nf:
                v[i] = v[j]
    return n


if __name__ == '__main__':
    p = resolve(sys.argv[1] if len(sys.argv) > 1 else 'Bambu PETG Basic @BBL X2D 0.4 nozzle')
    for k in ('name', 'filament_type', 'filament_id', 'nozzle_temperature', 'textured_plate_temp',
              'filament_max_volumetric_speed'):
        print(k, p.get(k))
