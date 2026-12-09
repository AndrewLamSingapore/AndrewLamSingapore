"""Actual gateway subprocess with synthetic config in disposable isolated Linux container."""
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

assert os.geteuid()!=0
root=Path("/run/orqevia-integration")
assert root.is_dir() and not any(root.iterdir())
data=root/"tenant-data"
data.mkdir(mode=0o700)
tenant=uuid4()
(data/f"{tenant}.sqlite3").touch(mode=0o600)
client,other=uuid4(),uuid4()
token,wrong_scope=secrets.token_urlsafe(32),secrets.token_urlsafe(32)
keyfile=root/"clients.json"
now=int(time.time())
rows=[{"client_id":str(i),"scopes":[scope],"credentials":[{"token_sha256":hashlib.sha256(t.encode()).hexdigest(),"not_before":now-60,"expires_at":now+600,"revoked":False}]} for i,t,scope in ((client,token,"gateway"),(other,wrong_scope,"portal"))]
env={**os.environ,"ORQEVIA_GATEWAY_MODE":"qualification","ORQEVIA_INTEGRATION_AUTH_MODE":"scoped-file","ORQEVIA_INTEGRATION_QUOTA_MODE":"local-staging","ORQEVIA_INTEGRATION_RECORD_MODE":"tenant-staging","ORQEVIA_INTEGRATION_TENANT_BINDINGS_JSON":json.dumps({str(client):str(tenant)}),"ORQEVIA_LOCAL_ONLY":"1","ORQEVIA_CHINA_CLOUD":"0","ORQEVIA_GATEWAY_BUDGET_MODE":"local-staging"}
for name in ("ORQEVIA_INTEGRATION_QUOTA_PASSWORD","ORQEVIA_GATEWAY_BUDGET_PASSWORD","ORQEVIA_INTEGRATION_TOKEN","ORQEVIA_INTEGRATION_CLIENTS_JSON","OPENAI_API_KEY","DEEPSEEK_API_KEY","ORQEVIA_SPINE_TOKEN"):
    env.pop(name,None)
base="http://127.0.0.1:18081"
path="/v1/qualification/calculations"
body={"request_id":str(uuid4()),"quantity":800,"units_per_batch":70}
def run(label):
    process=subprocess.Popen([sys.executable,"-m","uvicorn","app.gateway_qualification:app","--host","127.0.0.1","--port","18081","--no-proxy-headers","--no-access-log"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        with httpx.Client(base_url=base,timeout=2,trust_env=False) as c:
            for _ in range(100):
                if process.poll() is not None:raise RuntimeError("Gateway exited")
                try:
                    if c.get("/health").status_code==404:break
                except httpx.TransportError:pass
                time.sleep(.1)
            else:raise RuntimeError("Gateway not ready")
            checks=[]
            def verify(name,actual,expected):
                assert actual==expected,(name,actual,expected)
                checks.append({"name":name,"status":actual})
            for owner in ("/control","/pwa/","/docs","/openapi.json","/health","/v1/owner"):
                verify("owner_or_unexposed:"+owner,c.get(owner).status_code,404)
            keyfile.unlink(missing_ok=True)
            verify("missing_identity_file",c.post(path,json=body).status_code,503)
            keyfile.touch(mode=0o600)
            keyfile.write_text(json.dumps(rows))
            verify("missing_authorization",c.post(path,json=body).status_code,401)
            verify("wrong_scope",c.post(path,json=body,headers={"Authorization":"Bearer "+wrong_scope}).status_code,403)
            verify("missing_quota_configuration",c.post(path,json=body,headers={"Authorization":"Bearer "+token}).status_code,503)
            keyfile.chmod(0o644)
            verify("unsafe_identity_permissions",c.post(path,json=body,headers={"Authorization":"Bearer "+token}).status_code,503)
            keyfile.chmod(0o600)
            assert (data/f"{tenant}.sqlite3").stat().st_size==0
            print("INDEPENDENT_GATEWAY_PREFLIGHT",json.dumps({"cycle":label,"checks":checks,"tenant_file_unchanged":True,"uid_nonroot":True}),flush=True)
    finally:
        process.terminate()
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:process.kill();process.wait()
run("initial")
run("restart")
