#!/usr/bin/env python3
"""Compare already-verified retail offers by delivered gross price per comparable unit.

No network, no inference of equivalence or VAT, no purchase recommendations.
Input prices and quantities are decimal strings; null means unknown.
"""
import argparse
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path

MAX_BYTES=2*1024*1024
MAX_ROWS=1000
UNITS={"g":("kg",Decimal("0.001")),"kg":("kg",Decimal("1")),
       "ml":("l",Decimal("0.001")),"l":("l",Decimal("1")),
       "pc":("pc",Decimal("1"))}


def number(value, field, positive=False):
    if not isinstance(value,str) or len(value)>40:
        raise ValueError("invalid decimal: "+field)
    try:
        n=Decimal(value)
    except InvalidOperation:
        raise ValueError("invalid decimal: "+field) from None
    if not n.is_finite() or n<0 or (positive and n==0) or n>Decimal("1000000000"):
        raise ValueError("invalid amount: "+field)
    if n.as_tuple().exponent < -6:
        raise ValueError("unsupported precision: "+field)
    return n


def rounded(n, places):
    return str(n.quantize(Decimal(places),rounding=ROUND_HALF_UP))


def compare(data):
    if not isinstance(data,dict) or not isinstance(data.get("offers"),list):
        raise ValueError("expected offers array")
    rows=data["offers"]
    if not 1<=len(rows)<=MAX_ROWS:
        raise ValueError("invalid offer count")
    result=[];groups={};seen=set()
    with localcontext() as ctx:
        ctx.prec=40
        for row in rows:
            if not isinstance(row,dict):
                raise ValueError("invalid offer")
            key=row.get("id")
            if not isinstance(key,str) or not key or len(key)>128 or key in seen:
                raise ValueError("invalid or duplicate offer id")
            seen.add(key)
            group=row.get("equivalence_group")
            unit=row.get("unit");currency=row.get("currency")
            if not isinstance(unit,str) or unit not in UNITS or currency not in ("PLN","EUR","USD"):
                raise ValueError("unsupported unit or currency")
            if group is not None and (not isinstance(group,str) or not group or len(group)>128):
                raise ValueError("invalid equivalence group")
            if row.get("price_basis")!="gross":
                raise ValueError("gross prices required; do not infer VAT")
            base,factor=UNITS[unit]
            size=number(row.get("quantity"),"quantity",positive=True)*factor
            price=number(row["price"],"price") if row.get("price") is not None else None
            delivery=number(row["delivery"],"delivery") if row.get("delivery") is not None else None
            if price is not None and price.as_tuple().exponent < -2 or delivery is not None and delivery.as_tuple().exponent < -2:
                raise ValueError("money requires at most two decimal places")
            ean=row.get("ean")
            if ean is not None and (not isinstance(ean,str) or not ean.isascii() or not ean.isdigit() or len(ean) not in (8,12,13,14)):
                raise ValueError("invalid supplied EAN format")
            total=price+delivery if price is not None and delivery is not None else None
            per=total/size if total is not None else None
            item={"id":key,"ean":ean,"equivalence_group":group,"currency":currency,
                  "normalized_quantity":str(size.normalize()),"unit":base,
                  "delivered_gross":rounded(total,"0.01") if total is not None else None,
                  "delivered_per_unit":rounded(per,"0.0001") if per is not None else None,
                  "missing":[k for k,v in (("price",price),("delivery",delivery)) if v is None],
                  "status":"COMPLETE" if total is not None and group is not None else "HOLD"}
            result.append(item)
            if item["status"]=="COMPLETE":
                groups.setdefault((group,currency,base),[]).append((per,key))
    return {"offers":result,"rankings":[{"equivalence_group":group,"currency":cur,"unit":unit,
              "offer_ids":[key for _,key in sorted(values)]}
              for (group,cur,unit),values in sorted(groups.items()) if len(values)>1],
            "note":"Equivalence groups are supplied by reviewer, not inferred. Rank by delivered gross unit cost only. Missing price/delivery is not zero; EAN format is not verified identity."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path);args=parser.parse_args()
    try:
        with args.input.open("rb") as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("input budget")
        data=json.loads(raw)
        print(json.dumps(compare(data),ensure_ascii=True,separators=(",",":")))
        return 0
    except (ValueError,TypeError,OSError,UnicodeError,ArithmeticError):
        print('{"status":"HOLD","reason":"invalid input, price basis, precision or size"}')
        return 2

if __name__=="__main__":
    raise SystemExit(main())
