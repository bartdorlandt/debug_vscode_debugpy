import logging
import os

from fastapi import FastAPI, HTTPException

import pops

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

app = FastAPI(title="PoP health")


@app.get("/pops")
def all_pops():
    return pops.report()


@app.get("/pops/{name}")
def one_pop(name: str):
    match = [p for p in pops.POPS if p["name"] == name]
    if not match:
        raise HTTPException(404, f"unknown PoP {name!r}")
    return pops.report(match)[0]
