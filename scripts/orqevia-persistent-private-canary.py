"""Disposable private gateway canary, using real local PG and retained synthetic state."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from uuid import uuid4
import httpx

assert os.geteuid()==10001
root=Path("/run/orqevia-integration")
tenant_root=root/"tenant-data"
keyfile=root/"clients.json"
fixture=root/"fixture.json"
phase=sys.argv[1]
assert phase in {"create","recover"}
if phase=="create":
    assert not any(root.iterdir())
    tenant_root.mkdir(mode=0o700)
    ids=[str(uuid4()) for _ in range(3)]
    tenants=[str(uuid4()),str(uuid4())]
    tokens=[secrets.token_urlsafe(32) for _ in ids]
    now=int(time.time())
    rows=[{"client_id":i,"scopes":[scope],"credentials":[{"token_sha256":hashlib.sha256(t.encode()).hexdigest(),"not_before":now-60,"expires_at":now+1800,"revoked":False}]} for i,t,scope in zip(ids,tokens,["gateway","gateway","portal"],strict=True)]
    keyfile.touch(mode=0o600)
    keyfile.write_text(json.dumps(rows))
    for tenant in tenants:
        (tenant_root/f"{tenant}.sqlite3").touch(mode=0o600)
    state={"ids":ids,"tenants":tenants,"tokens":tokens,"request":str(uuid4())}
    fixture.touch(mode=0o600)
    fixture.write_text(json.dumps(state))
else:
    state=json.loads(fixture.read_text())
ids,tenants,tokens=state["ids"],state["tenants"],state["tokens"]
body={"request_id":state["request"],"quantity":800,"units_per_batch":70}
env={**os.environ,"ORQEVIA_GATEWAY_MODE":"qualification","ORQEVIA_INTEGRATION_AUTH_MODE":"scoped-file","ORQEVIA_INTEGRATION_QUOTA_MODE":"local-staging","ORQEVIA_INTEGRATION_RECORD_MODE":"tenant-staging","ORQEVIA_INTEGRATION_TENANT_BINDINGS_JSON":json.dumps(dict(zip(ids[:2],tenants,strict=True))),"ORQEVIA_LOCAL_ONLY":"1","ORQEVIA_CHINA_CLOUD":"0","ORQEVIA_GATEWAY_BUDGET_MODE":"local-staging"}
for name in ("ORQEVIA_INTEGRATION_TOKEN","ORQEVIA_INTEGRATION_CLIENTS_JSON","OPENAI_API_KEY","DEEPSEEK_API_KEY","ORQEVIA_SPINE_TOKEN"):
    env.pop(name,None)
path="/v1/qualification/calculations"
def auth(index):return {"Authorization":"Bearer "+tokens[index]}
process=subprocess.Popen([sys.executable,"-m","uvicorn","app.gateway_qualification:app","--host","127.0.0.1","--port","18081","--no-proxy-headers","--no-access-log"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
checks=[]
try:
    with httpx.Client(base_url="http://127.0.0.1:18081",timeout=5,trust_env=False) as c:
        for _ in range(100):
            if process.poll() is not None:raise RuntimeError("Gateway exited")
            try:
                if c.get("/health").status_code==404:break
            except httpx.TransportError:pass
            time.sleep(.1)
        else:raise RuntimeError("Gateway not ready")
        def verify(name,response,status):
            assert response.status_code==status,(name,response.status_code,status)
            checks.append({"name":name,"status":status})
            return response
        verify("anonymous",c.post(path,json=body),401)
        verify("wrong_scope",c.post(path,json=body,headers=auth(2)),403)
        verify("owner_route",c.get("/control"),404)
        response=verify("create_or_replay",c.post(path,json=body,headers=auth(0)),200).json()
        assert response["replay"]==(phase=="recover")
        record=response["record"]
        assert record["result"]["batches"]==12 and record["provider_called"] is False and record["billable"] is False
        digest=hashlib.sha256(json.dumps(record,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        if phase=="create":
            state["receipt_digest"]=digest
            fixture.write_text(json.dumps(state))
        else:assert state["receipt_digest"]==digest
        checks.append({"name":"receipt_identity","status":"PASS"})
        verify("tenant_spoof_denied",c.get(path+"/"+body["request_id"],headers={**auth(1),"X-Tenant-ID":tenants[0]}),404)
        verify("conflicting_replay",c.post(path,json={**body,"quantity":900},headers=auth(0)),409)
        read=verify("read_existing",c.get(path+"/"+body["request_id"],headers=auth(0)),200).json()["record"]
        assert read==record
        verify("cloud_disabled",c.post("/v1/qualification/provider-plan",headers=auth(0),json={"provider_id":"fixture","allow_cloud":True,"data_classification":"CLOUD_PERMITTED"}),403)
        if phase=="recover":
            # Four admissions for client zero in each phase; consume remaining eight
            # in same UTC quota window, then require exact 429 and Retry-After.
            for _ in range(8):
                verify("quota_admitted",c.get(path+"/"+body["request_id"],headers=auth(0)),200)
            limited=verify("quota_exhausted_after_restart",c.get(path+"/"+body["request_id"],headers=auth(0)),429)
            assert 1<=int(limited.headers["Retry-After"])<=3600
        print("PRIVATE_CANARY",json.dumps({"phase":phase,"checks":checks,"receipt_digest":digest,"synthetic":True,"provider_called":False}),flush=True)
finally:
    process.terminate()
    try:process.wait(timeout=5)
    except subprocess.TimeoutExpired:process.kill();process.wait()
