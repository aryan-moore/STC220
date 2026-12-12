"""Complete the geometric audit for the secondary detailed-cell accounting.

This supplements the initially specified full-boundary sensitivity, without
changing any primary model, main geometry or support threshold.
"""
import json
import numpy as np
import pandas as pd
from analyze import OUT, PRIOR, classify, sha, allowed, save, preservation, json_save
from boundary_methods import add_cells, common_cells, decomposition


def main():
    preservation()
    record = dict(status='Secondary exploratory geometry audit added after primary results',
        purpose='Apply the complete requested geometric uncertainty grid to the detailed decomposition as well',
        specification='Same 12 radius/buffer values; same symmetric decomposition; same >=10 errors and >=3 games per extreme group; recompute shared cells with first distance-bin lower endpoint equal to the buffer; report every variant, never select a result.',
        uncertainty='Same game/batter clustered delta method; cell support conditional in each variant.',
        restrictions='No additional games, source, model selection, confirmatory evaluation or primary-specification change.')
    if (OUT/'secondary_geometry_design.json').exists():
        assert json.loads((OUT/'secondary_geometry_design.json').read_text()) == record
    else:
        json_save('secondary_geometry_design', record)
    manifest = json.loads((PRIOR/'data_manifest.json').read_text())
    check = PRIOR/'called_sample.pkl.gz'
    assert sha(check) == manifest['called_sample_sha256']
    f = pd.read_pickle(check); allowed(f)
    e = f[f.split.eq('exploration')]
    keys = ['boundary', 'distance_bin', 'two_strike', 'available']
    results = []; supports = []
    for radius in [9/(2*np.pi), 1.45, 9.25/(2*np.pi)]:
        for buffer in [0, .25, .5, 1.]:
            z = classify(e, radius, buffer)
            a = add_cells(z[z.adverse.eq(1)], buffer)
            retained, tab = common_cells(a, 'height_group', ['Small', 'Large'], keys)
            dec, _ = decomposition(retained, keys)
            dec['radius'] = radius; dec['buffer'] = buffer; results.append(dec)
            supports.append(dict(radius=radius, buffer=buffer, cells=int(tab.retained.sum()),
                small_all=int(a.height_group.eq('Small').sum()), large_all=int(a.height_group.eq('Large').sum()),
                small_retained=int(retained.height_group.eq('Small').sum()),
                large_retained=int(retained.height_group.eq('Large').sum())))
    save('geometry_detailed_decompositions', pd.concat(results, ignore_index=True))
    save('geometry_detailed_support', pd.DataFrame(supports))
    preservation()
    print('Detailed decomposition audited across all 12 geometric variants.')


if __name__ == '__main__':
    main()
