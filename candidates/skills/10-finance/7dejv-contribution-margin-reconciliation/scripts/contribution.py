#!/usr/bin/env python3
"""Compute contribution for pre-reconciled lines; no inferred costs or currency conversion."""
import argparse
import json
from decimal import Decimal, InvalidOperation, localcontext, ROUND_HALF_UP
from pathlib import Path

COSTS=("cogs","marketplace_fees","packaging","logistics","other_variable")
BASES=("net_excluding_recoverable_vat","gross_nonrecoverable_vat")
MAX_BYTES=2*1024*1024

def money(value):
    if not isinstance(value,str) or len(value)>24:
        raise ValueError("use decimal money strings")
    try:
        n=Decimal(value)
    except InvalidOperation:
        raise ValueError("invalid amount") from None
    if not n.is_finite() or abs(n)>Decimal("1000000000") or n.as_tuple().exponent < -2:
        raise ValueError("invalid money")
    return n

def fmt(n):
    return str(n.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP))

def calculate(data):
    if not isinstance(data,dict):
        raise ValueError("invalid input")
    currency=data.get("currency"); basis=data.get("tax_basis")
    rows=data.get("lines")
    if currency not in ("PLN","EUR","USD") or basis not in BASES or not isinstance(rows,list) or not 1<=len(rows)<=1000:
        raise ValueError("invalid currency, basis or lines")
    results=[]; seen=set(); revenue=Decimal(0); known_cost=Decimal(0); incomplete=0
    with localcontext() as ctx:
        ctx.prec=40
        for row in rows:
            if not isinstance(row,dict):raise ValueError("invalid line")
            key=tuple(row.get(k) for k in ("account","order","line"))
            if not all(isinstance(k,str) and 0<len(k)<=128 for k in key) or key in seen:
                raise ValueError("invalid/duplicate line identity")
            seen.add(key)
            if row.get("currency")!=currency or row.get("tax_basis")!=basis:
                raise ValueError("mixed currency or tax basis")
            rev=money(row["recognized_revenue"])
            costs=row.get("costs")
            if not isinstance(costs,dict) or set(costs)!=set(COSTS):
                raise ValueError("declare every cost category, null if unknown")
            values={k:money(v) if v is not None else None for k,v in costs.items()}
            missing=[k for k in COSTS if values[k] is None]
            subtotal=sum((v for v in values.values() if v is not None),Decimal(0))
            value=rev-subtotal;revenue+=rev;known_cost+=subtotal
            incomplete+=bool(missing)
            results.append({"account":key[0],"order":key[1],"line":key[2],
                            "recognized_revenue":fmt(rev),"known_variable_cost":fmt(subtotal),
                            "partial_contribution":fmt(value) if missing else None,
                            "contribution":None if missing else fmt(value),
                            "margin_pct":None if missing or rev<=0 else fmt(value/rev*100),
                            "missing":missing})
        total=revenue-known_cost
        return {"currency":currency,"tax_basis":basis,"lines":results,"line_count":len(results),
                "incomplete_lines":incomplete,"recognized_revenue":fmt(revenue),
                "known_variable_cost":fmt(known_cost),"contribution":None if incomplete else fmt(total),
                "partial_contribution":fmt(total) if incomplete else None,
                "margin_pct":None if incomplete or revenue<=0 else fmt(total/revenue*100),
                "status":"HOLD" if incomplete else "COMPLETE_FOR_DECLARED_SCOPE",
                "note":"Requires pre-reconciled revenue and allocated costs. Does not verify allocation, source totals, tax treatment or net profit."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);a=p.parse_args()
    try:
        with a.input.open("rb") as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("input budget")
        print(json.dumps(calculate(json.loads(raw)),ensure_ascii=True,separators=(",",":")))
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError):
        print('{"status":"HOLD","reason":"invalid or incomplete input contract"}')
        return 2
if __name__=="__main__":raise SystemExit(main())
