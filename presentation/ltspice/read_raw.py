"""Read an LTspice binary .raw (time as float64, others float32)."""
import numpy as np


def read_raw(path):
    b = open(path, "rb").read()
    key = "Binary:\n".encode("utf-16-le")
    i = b.find(key)
    hdr = b[:i].decode("utf-16-le").splitlines()
    names, nvar, npts, in_vars = [], 0, 0, False
    for ln in hdr:
        if ln.startswith("No. Variables:"):
            nvar = int(ln.split(":")[1])
        elif ln.startswith("No. Points:"):
            npts = int(ln.split(":")[1])
        elif ln.startswith("Variables:"):
            in_vars = True
        elif in_vars and ln.startswith("\t"):
            names.append(ln.split("\t")[2])
    dt = np.dtype([("time", "<f8")] + [(f"v{k}", "<f4") for k in range(1, nvar)])
    rec = np.frombuffer(b[i + len(key):], dtype=dt, count=npts)
    out = {"time": np.abs(rec["time"])}
    for k in range(1, nvar):
        out[names[k]] = rec[f"v{k}"].astype(float)
    return out
