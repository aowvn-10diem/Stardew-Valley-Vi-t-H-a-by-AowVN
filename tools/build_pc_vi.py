#!/usr/bin/env python3
"""Ghep text viet hoa (source/) vao XNB ban PC, ra thu muc Content/ de chep de len game (dung chung kho dich voi APK).
Dung: python3 -I tools/build_pc_vi.py <source_dir> <than_pc_dir> <ra_dir> [bao_cao.json] [thu_muc_file_bo_sung]
<than_pc_dir>: than XNB PC da giai nen (LZX) dang <rel>.xnb.bin (vd tu cong cu xnbtool), giu cau truc Content/.
Ra: <ra_dir>/Content/<rel>.xnb (nen LZ4, platform 'w'; MonoGame PC doc duoc). Khong dung file game goc."""
import sys, os, json, struct, collections, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_apk_vi as B
import lz4.block

def pack_w(body):
    comp = lz4.block.compress(body, mode='high_compression', store_size=False)
    return b'XNBw' + bytes([5, 0x40]) + struct.pack('<II', 14 + len(comp), len(body)) + comp

def main(src, raw, out, report_path=None, extra_dir=None):
    rep = {'files': {}, 'skipped_complex': [], 'missing_in_pc': []}; tot = collections.Counter()
    for dp, _, fs in os.walk(src):
        if 'KIT_TESTER' in dp: continue
        for f in sorted(fs):
            if not f.endswith('.json') or B.LOC.search(f): continue
            rel = os.path.relpath(os.path.join(dp, f), src)[:-5].replace(os.sep, '/')
            tgt = B.target(rel); bp = os.path.join(raw, tgt + '.xnb.bin')
            if not os.path.exists(bp): rep['missing_in_pc'].append(rel); continue
            pr = B.parse(open(bp, 'rb').read())
            if pr is None: rep['skipped_complex'].append(rel); continue
            head, kind, sidx, ent = pr
            j = json.load(open(os.path.join(src, rel + '.json'), encoding='utf8'))
            r = {'pc_keys': len(ent), 'src_keys': len(j), 'replaced': 0, 'unchanged_same_as_en': 0,
                 'pc_only_keys_kept_en': [], 'src_only_keys_dropped': []}
            if kind == 'list':
                if len(j) != len(ent): rep['skipped_complex'].append(rel + ' (list lech do dai)'); continue
                for i, v in enumerate(j):
                    if v == ent[i][1]: r['unchanged_same_as_en'] += 1
                    else: ent[i][1] = v; r['replaced'] += 1
            else:
                sj = {str(k): v for k, v in j.items()}
                for e in ent:
                    k = str(e[0])
                    if k not in sj or not isinstance(sj[k], str): r['pc_only_keys_kept_en'].append(k); continue
                    if sj[k] == e[1]: r['unchanged_same_as_en'] += 1
                    else: e[1] = sj[k]; r['replaced'] += 1
                r['src_only_keys_dropped'] = sorted(set(sj) - {str(e[0]) for e in ent})
            o = os.path.join(out, 'Content', tgt + '.xnb'); os.makedirs(os.path.dirname(o), exist_ok=True)
            open(o, 'wb').write(pack_w(B.build(head, kind, sidx, ent)))
            rep['files'][rel] = r
            for k in ('pc_keys', 'src_keys', 'replaced', 'unchanged_same_as_en'): tot[k] += r[k]
            tot['pc_only'] += len(r['pc_only_keys_kept_en']); tot['src_only'] += len(r['src_only_keys_dropped']); tot['files'] += 1
    rep['totals'] = dict(tot); rep['extra_files'] = []
    if extra_dir:
        for dp, _, fs in os.walk(extra_dir):
            for f in fs:
                p = os.path.join(dp, f); rel = os.path.relpath(p, extra_dir)
                d = os.path.join(out, rel); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(p, d); rep['extra_files'].append(rel)
    if report_path: json.dump(rep, open(report_path, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(rep['totals'], ensure_ascii=False)); print('skipped_complex', len(rep['skipped_complex']), 'missing_in_pc', len(rep['missing_in_pc']))

if __name__ == '__main__':
    main(*sys.argv[1:6])
