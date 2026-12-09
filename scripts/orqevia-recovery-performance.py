"""Bounded synthetic receipt-store performance and recovery, no network or owner data."""
import json
import math
import os
import platform
import resource
import sqlite3
import statistics
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from app.gateway_receipts import record_calculation, read_calculation
from app.integration_records import TenantStore

def measure(label, fn, items, workers):
    def timed(item):
        start = time.perf_counter_ns()
        outcome = fn(item)
        return (time.perf_counter_ns()-start)/1e6, outcome
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        outcomes = list(pool.map(timed, items))
    wall = time.perf_counter()-start
    durations = sorted(x[0] for x in outcomes)
    return {"operation":label,"concurrency":workers,"calls":len(items),
            "p50_ms":round(statistics.median(durations),3),
            "p95_ms":round(durations[math.ceil(len(durations)*.95)-1],3),
            "max_ms":round(max(durations),3),"wall_s":round(wall,4),
            "calls_per_second":round(len(items)/wall,2)}, [x[1] for x in outcomes]

def denied(fn, status):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code == status, (e.status_code,status)
    else:
        raise AssertionError("expected denial")

def main():
    rows=[]
    with tempfile.TemporaryDirectory() as root:
        root=Path(root)
        for workers in (1,4,16):
            store=TenantStore(uuid4(),root/f"tenant-{workers}.sqlite3")
            store.path.touch(mode=0o600)
            ids=[uuid4() for _ in range(64)]
            metric,created=measure("new_receipt",lambda k: record_calculation(store,k,800,70),ids,workers)
            assert all(not replay and rec["result"]["batches"]==12 and not rec["billable"] and not rec["provider_called"] for rec,replay in created)
            expected={k:rec for k,(rec,_) in zip(ids,created,strict=True)}
            rows.append(metric)
            metric,replays=measure("receipt_replay",lambda k: record_calculation(store,k,800,70),ids,workers)
            assert all(replay and rec==expected[k] for k,(rec,replay) in zip(ids,replays,strict=True))
            rows.append(metric)
            metric,reads=measure("receipt_read",lambda k:read_calculation(store,k),ids,workers)
            assert reads==[expected[k] for k in ids]
            rows.append(metric)
            shared=uuid4()
            metric,contended=measure("same_id_contention",lambda _:record_calculation(store,shared,800,70),list(range(32)),workers)
            assert sum(not replay for _,replay in contended)==1
            assert all(record==contended[0][0] for record,_ in contended)
            rows.append(metric)
            expected[shared]=contended[0][0]
            with sqlite3.connect(store.path) as db:
                assert db.execute("SELECT count(*) FROM gateway_calculation_receipts").fetchone()[0]==65
            other=TenantStore(uuid4(),root/f"other-{workers}.sqlite3")
            other.path.touch(mode=0o600)
            denied(lambda:read_calculation(other,shared),404)
            denied(lambda:record_calculation(store,shared,900,70),409)
            backup=root/f"backup-{workers}.sqlite3"
            start=time.perf_counter()
            with sqlite3.connect(store.path) as src, sqlite3.connect(backup) as dst:
                src.backup(dst)
            backup_ms=(time.perf_counter()-start)*1000
            backup.chmod(0o600)
            # Simulate corruption of the live disposable store, then restore to a new path.
            with sqlite3.connect(store.path) as db:
                db.execute("UPDATE gateway_calculation_receipts SET record_digest='invalid' WHERE request_id=?",(str(shared),))
            denied(lambda:read_calculation(store,shared),503)
            restored=TenantStore(store.tenant_id,root/f"restored-{workers}.sqlite3")
            restored.path.touch(mode=0o600)
            start=time.perf_counter()
            with sqlite3.connect(backup) as src,sqlite3.connect(restored.path) as dst:
                src.backup(dst)
            with sqlite3.connect(restored.path) as db:
                assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
            assert all(read_calculation(restored,k)==v for k,v in expected.items())
            assert record_calculation(restored,shared,800,70)==(expected[shared],True)
            restore_ms=(time.perf_counter()-start)*1000
            rows.append({"operation":"backup_restore_verify","concurrency":workers,
                         "backup_ms":round(backup_ms,3),"restore_and_verify_ms":round(restore_ms,3),
                         "records_verified":len(expected),"tamper_denied":True,
                         "cross_tenant_denied":True,"conflicting_replay_denied":True,
                         "post_restore_replay_passed":True,"backup_bytes":backup.stat().st_size})
    report={"revision":"88ac6388a82a93efa8c4129098c3c1175bd27664",
            "scope":"Synthetic local SQLite receipt store and actual deterministic SDK; excludes HTTP/TLS, PostgreSQL, quota, provider, production load and production disaster recovery.",
            "python":platform.python_version(),"cpu_count":os.cpu_count(),
            "peak_process_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "rows":rows}
    Path("orqevia-recovery-performance.json").write_text(json.dumps(report,indent=2))
    print("ORQEVIA_RECOVERY_PERFORMANCE",json.dumps(report),flush=True)
if __name__=="__main__":
    main()
