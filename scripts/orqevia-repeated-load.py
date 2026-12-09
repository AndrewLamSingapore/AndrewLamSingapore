"""Bounded repeated receipt load; synthetic local component, not production SLO."""
import json
import math
import statistics
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4
from app.gateway_receipts import record_calculation, read_calculation
from app.integration_records import TenantStore

def main():
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for workers in (4,16):
            store=TenantStore(uuid4(),Path(tmp)/f"tenant-{workers}.sqlite3")
            store.path.touch(mode=0o600)
            # Keep one growing store per configuration rather than reset between rounds.
            expected={}
            for round_index in range(3):
                keys=[uuid4() for _ in range(128)]
                def write(key):
                    start=time.perf_counter()
                    record,replay=record_calculation(store,key,800,70)
                    assert not replay and record["result"]["batches"]==12 and not record["provider_called"] and not record["billable"]
                    return (key,record,(time.perf_counter()-start)*1000)
                start=time.perf_counter()
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    created=list(pool.map(write,keys))
                    expected.update((k,r) for k,r,_ in created)
                    def read(key):
                        t=time.perf_counter()
                        assert read_calculation(store,key)==expected[key]
                        return (time.perf_counter()-t)*1000
                    def replay(key):
                        t=time.perf_counter()
                        assert record_calculation(store,key,800,70)==(expected[key],True)
                        return (time.perf_counter()-t)*1000
                    # Interleave read and replay tasks on the new batch.
                    tasks=[pool.submit(fn,k) for k in keys for fn in (read,replay)]
                    checked=[f.result() for f in tasks]
                elapsed=time.perf_counter()-start
                writes=sorted(t for _,_,t in created)
                def p95(a):return round(sorted(a)[math.ceil(len(a)*.95)-1],3)
                rows.append({"workers":workers,"round":round_index+1,"operations":384,
                    "stored_records":len(expected),"write_p95_ms":p95(writes),
                    "write_p50_ms":round(statistics.median(writes),3),
                    "read_p95_ms":p95(checked[::2]),"replay_p95_ms":p95(checked[1::2]),
                    "elapsed_s":round(elapsed,4),"operations_per_second":round(384/elapsed,2)})
            assert all(read_calculation(store,k)==v for k,v in expected.items())
    report={"variant":sys.argv[1],"rows":rows,"scope":"Repeated bounded local receipt writes followed by interleaved reads/replays. No HTTP, PostgreSQL, external providers, or production capacity inference."}
    print("REPEATED_LOAD_SUMMARY",json.dumps(report),flush=True)
    Path("repeated-load.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":main()
