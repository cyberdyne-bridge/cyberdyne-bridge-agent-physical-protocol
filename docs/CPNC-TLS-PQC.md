# CPNC Standard Post-Quantum TLS Profile

Status: CPNC TCP/TLS transport now uses the **standard TLS 1.3 stack** with
the IETF hybrid group `X25519MLKEM768`. No custom KEM combiner, envelope,
receipt, or self-built crypto structure is used on this path.

## Profile

```text
Protocol:       TLS 1.3 (RFC 8446)
Hybrid group:   X25519MLKEM768 (RFC 10024 PQ/T hybrid for TLS 1.3)
Cipher suite:   TLS_AES_256_GCM_SHA384
Certificates:   standard X.509 cert/key (RSA/ECDSA; ML-DSA-87 where the
                OpenSSL/provider stack supports it)
```

Configuration file:

```text
protocol/kernel/openssl-pqc.cnf
```

Contents:

```ini
MinProtocol = TLSv1.3
MaxProtocol = TLSv1.3
Groups = X25519MLKEM768
Ciphersuites = TLS_AES_256_GCM_SHA384
```

Implementation:

```text
protocol/kernel/tls_pqc.py       standard TLS 1.3 context/profile helper
protocol/kernel/openssl-pqc.cnf  OpenSSL TLS 1.3 / hybrid group config
```

## CPNC integration

### Kernel TCP transport

`protocol/kernel/legacy_runtime/server.py` builds TLS contexts through
`build_tls13_context(server_side=True, ...)`:

- minimum and maximum TLS version are both TLS 1.3
- existing `--tls-cert`, `--tls-key`, `--tls-ca`,
  `--tls-require-client-cert` options remain supported
- mTLS client-certificate mode remains available

`protocol/kernel/legacy_runtime/__init__.py` calls
`ensure_pqc_openssl_config()` before importing `server.py`/`ssl`, so a normal
CPNC startup sets `OPENSSL_CONF` to the bundled TLS 1.3 hybrid config when the
operator has not supplied one.

### Console TLS

`branches/console/server.py` uses the same helper, before `ssl` is imported,
and builds TLS 1.3 server contexts through `build_tls13_context(...)`.
Existing console TLS/mTLS CLI options are unchanged.

### Client

`CBAPClient` still accepts a caller-provided `tls_context`; use:

```python
from kernel.tls_pqc import build_tls13_context

ctx = build_tls13_context(
    server_side=False,
    cafile="server-ca.crt",
)
client = CBAPClient(tcp_host="...", tcp_port=..., tls_context=ctx,
                    tls_server_hostname="...")
```

If embedding CPNC and importing `ssl` before CPNC, set `OPENSSL_CONF`
externally before starting the process so the hybrid group/profile is loaded
at OpenSSL initialization time.

## FIPS-validated deployment

OpenSSL FIPS Provider 3.5.9 is FIPS 140-3 validated (certificate #5586) and
its approved algorithms include ML-KEM, ML-DSA and SLH-DSA. The bundled
`openssl-pqc.cnf` is a **standard TLS profile**, not a FIPS provider
activation file.

For a validated deployment:

1. Install/configure the validated provider (e.g. OpenSSL FIPS Provider
   3.5.9 with the matching module/config).
2. Provide an `OPENSSL_CONF` that activates that provider in approved mode
   **and** includes:
   ```ini
   MinProtocol = TLSv1.3
   MaxProtocol = TLSv1.3
   Groups = X25519MLKEM768
   Ciphersuites = TLS_AES_256_GCM_SHA384
   ```
3. Do not overwrite an explicit `OPENSSL_CONF`; `ensure_pqc_openssl_config()`
   leaves it untouched.
4. Verify the deployed module certificate/version and approved mode
   out-of-band.

Current local test host status:

```text
system OpenSSL CLI:       3.5.5 default provider, no fips provider
Python ssl (3.14 host):   OpenSSL 3.5.5
Python ssl (test venv):   OpenSSL 3.5.6
```

So local tests verify the standard TLS 1.3 / `X25519MLKEM768` protocol
configuration, not a FIPS-validated deployment. FIPS validation applies only
after the validated provider is installed and activated.

## What is not used here

```text
FactSeal C3/C5 custom hybrid combiner     -> research prototype only
FactSeal custom envelope / prekey / audit -> not used on the certified path
self-built cryptographic structure        -> not used for CPNC TLS
```

## Tests

```bash
PYTHONPATH=.:protocol:branches python3 -m unittest \
  protocol.conformance.tests.test_tls_pqc -v

PYTHONPATH=.:protocol:branches python3 -m unittest \
  protocol.conformance.tests.test_transport -v

PYTHONPATH=.:protocol:branches python3 -m unittest \
  protocol.conformance.tests.test_console_tls -v
```

The new `test_tls_pqc.py` verifies:

- bundled config selects TLS 1.3 + `X25519MLKEM768` + AES-256-GCM-SHA384
- contexts enforce TLS 1.3 minimum and maximum
- TLS 1.3 handshake round-trip with TLS_AES_256_GCM_SHA384
- an OpenSSL CLI handshake negotiates `X25519MLKEM768`
