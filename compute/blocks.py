import warnings, json; warnings.filterwarnings('ignore')
import torch
from mace.calculators import mace_mp
from mace.modules.lora import inject_LoRAs
out = {}
for name in ['small', 'medium']:
    calc = mace_mp(model=name, device='cpu', default_dtype='float64')
    m = calc.models[0]
    tot = sum(p.numel() for p in m.parameters())
    blocks = {}
    for b in ['node_embedding', 'radial_embedding', 'interactions', 'products', 'readouts']:
        mod = getattr(m, b, None)
        blocks[b] = sum(p.numel() for p in mod.parameters()) if mod is not None else 0
    blocks['other'] = tot - sum(blocks.values())
    rd = [(n, tuple(p.shape)) for n, p in m.readouts.named_parameters()]
    # LoRA parameter count at ranks 4 and 8
    lora = {}
    for r in (4, 8):
        import copy
        mm = copy.deepcopy(m)
        try:
            inject_LoRAs(mm, rank=r, alpha=1)
            lora[r] = sum(p.numel() for n, p in mm.named_parameters() if 'lora_' in n)
        except Exception as e:
            lora[r] = 'error: ' + str(e)[:120]
    out[name] = dict(total=tot, blocks=blocks, readout_params=rd, lora=lora,
                     num_interactions=len(m.interactions))
    print(name, tot, blocks, lora)
json.dump(out, open('course/compute/blocks.json', 'w'), indent=1)
