"""Experimental optimisation limited to synthetic receipt execution in a disposable checkout."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/"app/gateway_receipts.py"
s=p.read_text()
assert s.count("def record_calculation(")==1
s=s.replace("import sqlite3\n","import sqlite3\nimport threading\n")
start=s.index("def record_calculation(")
s=s[:start]+'''# Fixed-size striped locks bound memory and serialize identical request IDs
# inside one process; no cross-process execution-exclusivity claim.
_RECEIPT_LOCKS = tuple(threading.Lock() for _ in range(256))


def _existing(connection, request_id, digest):
    row = connection.execute(
        "SELECT * FROM gateway_calculation_receipts WHERE request_id=?", (str(request_id),)
    ).fetchone()
    if row is None:
        return None
    if row["input_digest"] != digest:
        raise HTTPException(409, "execution identifier already bound")
    return _validate(row)


def record_calculation(store: TenantStore, request_id: UUID, quantity: int, units: int):
    inputs = {"quantity": quantity, "units_per_batch": units}
    digest = hashlib.sha256(_encode(inputs).encode()).hexdigest()
    stripe = _RECEIPT_LOCKS[hash((str(store.path), request_id)) % len(_RECEIPT_LOCKS)]
    try:
        with stripe:
            # Existing records replay without acquiring a write transaction.
            with closing(connect_records(store)) as connection, connection:
                _schema(connection)
                existing = _existing(connection, request_id, digest)
                if existing is not None:
                    return existing, True
            # This is exclusively the synthetic deterministic SDK operation.
            # It creates only a disposable local ledger. Never apply this
            # pattern to provider calls or external side effects.
            outcome = execute(str(quantity), str(units))
            record = {
                "request_id": str(request_id),
                "inputs": inputs,
                "result": outcome["result"],
                "receipt": outcome["receipt"],
                "scope": "synthetic calculation, unsigned receipt; no external execution proof",
                "provider_called": False,
                "billable": False,
            }
            encoded = _encode(record)
            checksum = hashlib.sha256(encoded.encode()).hexdigest()
            with closing(connect_records(store)) as connection, connection:
                connection.execute("BEGIN IMMEDIATE")
                _schema(connection)
                # Another process may have committed while calculation ran.
                # Never replace its receipt, even if its input differs.
                existing = _existing(connection, request_id, digest)
                if existing is not None:
                    return existing, True
                connection.execute(
                    "INSERT INTO gateway_calculation_receipts VALUES (?,?,?,?)",
                    (str(request_id), digest, encoded, checksum),
                )
                row = connection.execute(
                    "SELECT * FROM gateway_calculation_receipts WHERE request_id=?", (str(request_id),)
                ).fetchone()
                return _validate(row), False
    except (sqlite3.Error, ValueError, TypeError, KeyError):
        raise _unavailable() from None
'''
p.write_text(s)
print("Experimental synthetic receipt candidate applied.")
