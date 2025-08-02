from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from traceroute_utils import perform_traceroute, geo_resolve

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/traceroute/{host}")
def traceroute(host: str):
    hops = perform_traceroute(host)
    hops = geo_resolve(hops)
    return hops
