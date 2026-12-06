import os
from typing import Optional

import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request

API_KEY = os.getenv("API_KEY")  # اضبطه في Environment Variables على Render

app = FastAPI(title="Customers API (raw data)")

# الداتا بتتقرأ زي ما هي: كل القيم نصوص، والخلايا الفاضية بس هي اللي بتبقى null
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(BASE_DIR, "customer_dataset.csv"), dtype=str, keep_default_na=False, na_values=[""])
df = df.astype(object).where(df.notna(), None)


def check_key(x_api_key: Optional[str] = Header(None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="API key غلط أو ناقص")


@app.get("/")
def home():
    return {"status": "ok", "rows": len(df), "columns": list(df.columns)}


@app.get("/customers", dependencies=[Depends(check_key)])
def customers(request: Request, skip: int = Query(0, ge=0), limit: int = Query(1000, ge=1, le=5000)):
    """
    أي اسم عمود تبعته كـ query param بيتفلتر عليه (تطابق تام، من غير حساسية لحالة الحروف).
    مثال: /customers?country=Egypt&membership_tier=Gold
    """
    d = df
    for key, val in request.query_params.items():
        if key in ("skip", "limit"):
            continue
        if key not in df.columns:
            raise HTTPException(status_code=400, detail=f"عمود غير موجود: {key}")
        d = d[d[key].astype(str).str.lower() == val.lower()]
    return {"total": len(d), "skip": skip, "limit": limit,
            "data": d.iloc[skip: skip + limit].to_dict(orient="records")}


@app.get("/customers/{customer_id}", dependencies=[Depends(check_key)])
def by_id(customer_id: str):
    """بيرجّع كل الصفوف اللي ليها نفس الـ customer_id (فيه تكرار في الداتا)"""
    d = df[df["customer_id"] == customer_id]
    if d.empty:
        raise HTTPException(status_code=404, detail="مش موجود")
    return {"total": len(d), "data": d.to_dict(orient="records")}
