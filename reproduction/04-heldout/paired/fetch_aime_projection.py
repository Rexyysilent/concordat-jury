"""Read selected columns from four revision-pinned response Parquets via HTTP ranges.

Usage: python fetch_aime_projection.py [output_directory]. Requires pyarrow.
Downloads projected Parquet files without response text. Source license MIT.
Run normalize_aime_rollouts.py on the output directory to build the CSV and QA.
"""
from __future__ import annotations
import struct, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
import pyarrow.parquet as pq

REPO = 'XumengWen/AIME24-25_CoT_Verification'
REVISION = '9840fc244f739cacebc8eb7be2153322d27b590f'
BASE = f'https://huggingface.co/datasets/{REPO}/resolve/{REVISION}/data/rollouts/'

def get_range(url, start, end):
    size = end - start + 1 if start is not None else end
    assert size < 8_000_000
    spec = f'{start}-{end}' if start is not None else f'-{end}'
    req = Request(url+'?range='+spec, headers={'Range':'bytes='+spec})
    for attempt in range(5):
        try:
            with urlopen(req, timeout=45) as resp:
                assert resp.status == 206, resp.status
                body = resp.read(size+1)
                assert len(body) == size
                expected_start = start if start is not None else int(resp.headers['Content-Range'].split('/')[-1])-size
                assert resp.headers['Content-Range'].startswith(f'bytes {expected_start}-{expected_start+size-1}/')
                return body, int(resp.headers['Content-Range'].split('/')[-1])
        except Exception:
            if attempt == 4: raise
            time.sleep(attempt+1)

def fetch(split):
    url = BASE+split+'.parquet'
    last, size = get_range(url,None,8)
    assert last[-4:] == b'PAR1'
    flen = struct.unpack('<I',last[:4])[0]+8
    footer, _ = get_range(url,None,flen)
    with tempfile.TemporaryFile() as f:
        f.write(b'PAR1'); f.seek(size-flen); f.write(footer); f.flush()
        pf = pq.ParquetFile(f); meta = pf.metadata
        cols = [x for x in pf.schema_arrow.names if x not in ['response']]
        print(split, size, meta.num_row_groups, meta.num_rows, pf.schema_arrow.names, flush=True)
        ranges=[]
        for g in range(meta.num_row_groups):
            for c in range(meta.num_columns):
                m = meta.row_group(g).column(c)
                if m.path_in_schema not in cols: continue
                start = m.dictionary_page_offset if m.has_dictionary_page else m.data_page_offset
                stop = start + m.total_compressed_size-1
                if ranges and start-ranges[-1][1] <= 1024: ranges[-1][1]=stop
                else: ranges.append([start,stop])
        with ThreadPoolExecutor(max_workers=6) as pool:
            for (start, stop), (data, _) in zip(ranges, pool.map(lambda rr: get_range(url,*rr),ranges)):
                f.seek(start); f.write(data)
        f.flush(); f.seek(0)
        table = pq.read_table(f,columns=cols)
        return split, table, {'source_file_bytes':size, 'projected_transfer_bytes':sum(b-a+1 for a,b in ranges)+flen+8,'source_path':'data/rollouts/'+split+'.parquet'}

if __name__=='__main__':
    out=Path(sys.argv[1] if len(sys.argv)>1 else '.'); out.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as p:
        for split,table,info in p.map(fetch,['base_aime2024','base_aime2025','rlvr_aime2024','rlvr_aime2025']):
            pq.write_table(table,out/f'{split}_projection.parquet')
            print(split, info, flush=True)
