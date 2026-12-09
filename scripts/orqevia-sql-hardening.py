"""Defense-in-depth identifier restrictions; disposable candidate only."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def replace(path,old,new):
    p=root/path
    s=p.read_text()
    assert s.count(old)==1,(path,"source differs")
    p.write_text(s.replace(old,new))
replace("app/agent_coaching.py","                column = row['phase']+'_pass'","                column = {'baseline':'baseline_pass','practice':'practice_pass','acceptance':'acceptance_pass'}.get(row['phase'])\n                if column is None:\n                    raise ValueError('Unexpected coaching phase')")
replace("app/background_admission.py",'any(not name.replace("_", "").isalnum() for name in columns)','any(not name.isascii() or not name.replace("_", "").isalnum() for name in columns)')
replace("app/offline_survival.py",'        columns = ", ".join(f"{name}=?" for name in fields)','        allowed = {"state", "reason", "next_retry_at", "receipt_json", "reconciled_at", "attempt_count", "last_error"}\n        if not fields.keys() <= allowed:\n            raise ValueError("Unexpected deferred-operation field")\n        columns = ", ".join(f"{name}=?" for name in fields)')
replace("app/job_queue.py",'                where += " AND not_before <= " + str(claim_time)','                where += " AND not_before <= ?"')
replace("app/job_queue.py",'                          priority DESC,created_at,rowid""", () if held_job_id is None else (held_job_id,))','                          priority DESC,created_at,rowid""", (() if held_job_id is None else (held_job_id,)) + ((claim_time,) if self.policy.coordinated else ()))')
