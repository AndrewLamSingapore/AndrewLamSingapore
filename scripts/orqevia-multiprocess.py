"""Multi-process synthetic receipt consistency. No production data or network."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import json
import sqlite3
import tempfile
import time
from uuid import UUID, uuid4
from fastapi import HTTPException
from app.gateway_receipts import record_calculation, read_calculation
from app.integration_records import TenantStore

def perform(args):
    path, tenant, rid, quantity = args
    try:
        record, replay = record_calculation(TenantStore(UUID(tenant),Path(path)),UUID(rid),quantity,70)
        return {"status":200,"record":record,"replay":replay}
    except HTTPException as e:
        return {"status":e.status_code}

def main():
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for workers in (2,4,8):
            store=TenantStore(uuid4(),Path(tmp)/f"tenant-{workers}.sqlite3")
            store.path.touch(mode=0o600)
            shared=uuid4()
            prefix=(str(store.path),str(store.tenant_id))
            distinct=[uuid4() for _ in range(32)]
            work=[(*prefix,str(shared),800)]*32+[(*prefix,str(k),800) for k in distinct]
            start=time.perf_counter()
            with ProcessPoolExecutor(max_workers=workers,mp_context=get_context("spawn")) as pool:
                results=list(pool.map(perform,work))
                assert all(x["status"]==200 for x in results), [x["status"] for x in results]
                assert sum(not x["replay"] for x in results[:32])==1
                assert all(x["record"]==results[0]["record"] for x in results[:32])
                assert all(not x["replay"] for x in results[32:])
                # Race two different valid inputs for one fresh ID; either may
                # commit first, but the other must conflict rather than replace.
                collision=uuid4()
                race=list(pool.map(perform,[(*prefix,str(collision),q) for q in (800,900)]*8))
                accepted=[x for x in race if x["status"]==200]
                rejected=[x for x in race if x["status"]==409]
                assert len(accepted)==8 and len(rejected)==8
                assert sum(not x["replay"] for x in accepted)==1
                assert all(x["record"]==accepted[0]["record"] for x in accepted)
            elapsed=time.perf_counter()-start
            with sqlite3.connect(store.path) as db:
                assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
                assert db.execute("SELECT count(*) FROM gateway_calculation_receipts").fetchone()[0]==34
            assert read_calculation(store,shared)==results[0]["record"]
            assert read_calculation(store,collision)==accepted[0]["record"]
            assert all(read_calculation(store,k)==x["record"] for k,x in zip(distinct,results[32:],strict=True))
            rows.append({"processes":workers,"operations":80,"persisted_records":34,"conflict_denials":8,"elapsed_s":round(elapsed,4)})
    print("MULTIPROCESS_SUMMARY",json.dumps(rows),flush=True)
    Path("multiprocess.json").write_text(json.dumps(rows,indent=2))
if __name__=="__main__":
    main()
