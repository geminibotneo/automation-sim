"""Turn a current save into one from before a spec, for the old-save tests."""
import numpy as np


def _nd(st, k):
    return np.array(st[k]["__nd__"])


def enc(x):
    return {"__nd__": np.asarray(x).tolist(), "dtype": "float64"}


def without_researchers(d: dict, cfg) -> dict:
    """A save as it looked before spec researchers: researchers merged back into knowledge workers,
    no research work good, no per-region 2026 research share, no researcher indicators."""
    del d["levers"]["global"]["income_tax"]["researchers"]
    st = d["state"]
    kw, res = 1, cfg.NP - 1
    assert cfg.pop_types[kw] == "knowledge_workers" and cfg.pop_types[res] == "researchers"
    for k in ("N", "emp", "M_pop", "inc_s", "age"):
        x = _nd(st, k)
        x[:, kw] += x[:, res]
        st[k] = enc(np.delete(x, res, 1))
    for k in ("wellbeing", "inc_pp_s", "part"):
        st[k] = enc(np.delete(_nd(st, k), res, 1))
    for k in ("sigma", "wage0", "auto_share_prev"):
        st[k] = enc(_nd(st, k)[:, :-1])
    st["dep_prev"] = enc(_nd(st, "dep_prev")[:, :, :-1])
    for k in ("preg", "sur", "sell_last", "fill_last", "fin_last", "prov_pp", "pub_pp0"):
        st[k] = enc(_nd(st, k)[:, :-1])
    st["pg"] = enc(_nd(st, "pg")[:-1])
    for k in ("rd_share0", "rd_res_share", "rd_units0"):
        del st[k]
    d["history"] = {k: v for k, v in d["history"].items()
                    if "researchers" not in k and "research_work" not in k and k != "research_units"}
    return d
