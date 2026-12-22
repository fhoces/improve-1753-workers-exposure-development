"""Shared pieces: paths, and ordinary least squares as Stata's regress reports it."""
import os
import sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "2")   # small matrices: more threads only slow them down
import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("EXPOSURE_DATA", os.path.join(ROOT, "inputs", "data"))
AUTH = os.environ.get("EXPOSURE_AUTHORS", os.path.join(ROOT, "inputs", "authors_output"))
OUT = os.environ.get("EXPOSURE_OUT", os.path.join(ROOT, "out"))
COLLIN_TOL = 1e-9   # a column is omitted when the columns before it leave less than this share of its variation
ISCO1 = [1, 2, 3, 4, 5, 7, 8, 9]


PACKAGE = ("Get it from the authors' replication package, link 'Replication package (ZIP)' on https://karol-madon.com "
           "(files and checksums: inputs/SOURCES.tsv)")


def need(path, what, source=PACKAGE):
    """Stop with one line when a file that this repository does not hold is missing."""
    if not os.path.exists(path):
        sys.exit(f"Missing {path}: {what}. {source}")
    return path


def read(name, columns=None):
    need(os.path.join(DATA, name), "an authors' data file, to be put in inputs/data/ (or EXPOSURE_DATA)")
    return pd.read_stata(os.path.join(DATA, name), convert_categoricals=False, columns=columns)


def keep_columns(X, w):
    """Positions of the columns Stata would keep: a pivoted check in the order given, the constant first if present."""
    A = (X * w[:, None]).T @ X
    d = np.diag(A).copy()
    keep = []
    L = np.zeros((0, 0))
    for j in range(A.shape[0]):
        if d[j] <= 0:
            continue
        if keep:
            b = np.linalg.solve(A[np.ix_(keep, keep)], A[keep, j])
            left = d[j] - A[keep, j] @ b
        else:
            left = d[j]
        if left > COLLIN_TOL * d[j]:
            keep.append(j)
    return keep


def ols(df, y, xs, weight=None, cluster=None, constant=True):
    """OLS with listwise deletion. Omitted columns get coefficient 0. pweights with clusters: Stata's CR1 factor.
    Returns a table (b, se, p), and a dict with n, r2, the sample index."""
    cols = [y] + xs + ([weight] if weight else []) + ([cluster] if cluster else [])
    d = df[list(dict.fromkeys(cols))].dropna()
    if weight:
        d = d[d[weight] > 0]
    Y = d[y].to_numpy(float)
    w = d[weight].to_numpy(float) if weight else np.ones(len(d))
    w = w * len(d) / w.sum()
    names = (["_cons"] if constant else []) + xs
    X = np.column_stack(([np.ones(len(d))] if constant else []) + [d[x].to_numpy(float) for x in xs])
    k = keep_columns(X, w)
    Z = X[:, k]
    A = (Z * w[:, None]).T @ Z
    s = 1 / np.sqrt(np.diag(A))                       # scaled before inverting
    Ai = np.linalg.inv(A * s[:, None] * s[None, :]) * s[:, None] * s[None, :]
    b = Ai @ ((Z * w[:, None]).T @ Y)
    e = Y - Z @ b
    n, kk = Z.shape
    ybar = (w @ Y) / w.sum() if constant else 0.0
    r2 = 1 - (w @ e**2) / (w @ (Y - ybar)**2)
    if cluster:
        g = pd.factorize(d[cluster])[0]
        G = g.max() + 1
        S1 = w * e
        U = np.column_stack([np.bincount(g, Z[:, j] * S1, G) for j in range(kk)])
        V = Ai @ (U.T @ U) @ Ai * (G / (G - 1)) * ((n - 1) / (n - kk))
        dof = G - 1
    else:
        V = Ai * (w @ e**2) / (n - kk)
        dof, G = n - kk, None
    B = np.zeros(len(names)); S = np.full(len(names), np.nan)
    B[k] = b; S[k] = np.sqrt(np.diag(V))
    t = pd.DataFrame({"b": B, "se": S}, index=names)
    t["p"] = 2 * stats.t.sf(np.abs(t.b / t.se), dof)
    return t, {"n": n, "r2": r2, "clusters": G, "index": d.index, "omitted": [names[j] for j in range(len(names)) if j not in k]}


def predict(df, t):
    """Linear prediction for every row with all regressors present; stored as float, as Stata does."""
    y = np.full(len(df), t.b.get("_cons", 0.0), float)
    for x in t.index:
        if x != "_cons":
            y = y + df[x].to_numpy(float) * t.b[x]
    return pd.Series(y.astype("float32"), index=df.index)
