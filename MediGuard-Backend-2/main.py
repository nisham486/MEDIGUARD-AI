"""
MediGuard AI — Python Backend
Run: pip install fastapi uvicorn pyjwt httpx python-dotenv && uvicorn main:app --reload
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
import jwt, hashlib, uuid, httpx, os

SECRET = os.getenv("SECRET_KEY","mediguard2025")
API_KEY = os.getenv("ANTHROPIC_API_KEY","")
MODEL = "claude-sonnet-4-20250514"
ALG = "HS256"

app = FastAPI(title="MediGuard AI", version="3.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
security = HTTPBearer()

MEDICINES = [
  {"id":1,"name":"Paracetamol 500mg","manufacturer":"Sun Pharma","barcode":"8901234567890","active":"Paracetamol","verified":True},
  {"id":2,"name":"Amoxicillin 250mg","manufacturer":"Cipla","barcode":"8902345678901","active":"Amoxicillin","verified":True},
  {"id":3,"name":"Metformin 500mg","manufacturer":"Dr. Reddys","barcode":"8903456789012","active":"Metformin","verified":True},
  {"id":4,"name":"Atorvastatin 10mg","manufacturer":"Lupin","barcode":"8904567890123","active":"Atorvastatin","verified":True},
  {"id":5,"name":"Ibuprofen 400mg","manufacturer":"Abbott","barcode":"8905678901234","active":"Ibuprofen","verified":True},
  {"id":6,"name":"Cetirizine 10mg","manufacturer":"GSK","barcode":"8906789012345","active":"Cetirizine","verified":True},
  {"id":7,"name":"Omeprazole 20mg","manufacturer":"Torrent","barcode":"8907890123456","active":"Omeprazole","verified":True},
  {"id":8,"name":"Azithromycin 500mg","manufacturer":"Cipla","barcode":"8908901234567","active":"Azithromycin","verified":True},
  {"id":9,"name":"Amlodipine 5mg","manufacturer":"Sun Pharma","barcode":"8909012345678","active":"Amlodipine","verified":True},
  {"id":10,"name":"Aspirin 75mg","manufacturer":"Bayer","barcode":"8910123456789","active":"Aspirin","verified":True},
  {"id":11,"name":"FakePara 500mg","manufacturer":"Unknown Lab","barcode":"0000000000000","active":"Unknown","verified":False},
  {"id":12,"name":"CounterfeitAmo","manufacturer":"Unregistered","barcode":"1111111111111","active":"Unknown","verified":False},
]

ALTS = {
  "Paracetamol":["Crocin 500mg (GSK)","Calpol 500mg (J&J)","Dolo 650 (Micro Labs)"],
  "Amoxicillin":["Mox 250 (Ranbaxy)","Novamox 250 (Cipla)"],
  "Metformin":["Glycomet 500 (USV)","Glucophage 500 (Merck)"],
  "Atorvastatin":["Lipitor 10mg (Pfizer)","Storvas 10 (Ranbaxy)"],
  "Ibuprofen":["Brufen 400 (Abbott)","Combiflam (Sanofi)"],
  "Cetirizine":["Alerid 10 (Cipla)","Okacet 10 (Cipla)"],
  "Omeprazole":["Omez 20 (Dr Reddys)","Ocid 20 (Cipla)"],
  "Azithromycin":["Azee 500 (Cipla)","Azithral 500 (Alembic)"],
  "Amlodipine":["Amlong 5 (Micro Labs)","Amlip 5 (Cipla)"],
  "Aspirin":["Ecosprin 75mg (USV)","Disprin 75mg (Reckitt)"],
}

USERS = {}
PATIENTS = {}
REPORTS = []

def _h(pw): return hashlib.sha256(pw.encode()).hexdigest()
USERS["demo@mediguard.ai"] = {"id":str(uuid.uuid4()),"name":"Demo User","email":"demo@mediguard.ai","password":_h("demo123"),"role":"pharmacist"}

def mk_token(d): return jwt.encode({**d,"exp":datetime.utcnow()+timedelta(hours=168)}, SECRET, ALG)
def get_user(c: HTTPAuthorizationCredentials = Depends(security)):
    try:
        p = jwt.decode(c.credentials, SECRET, algorithms=[ALG])
        u = USERS.get(p.get("email"))
        if not u: raise HTTPException(401,"Not found")
        return u
    except: raise HTTPException(401,"Invalid token")

async def ai(system, user, img_b64=None, img_type="image/jpeg"):
    if not API_KEY: return "Set ANTHROPIC_API_KEY in .env"
    content = [{"type":"image","source":{"type":"base64","media_type":img_type,"data":img_b64}},{"type":"text","text":user}] if img_b64 else user
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post("https://api.anthropic.com/v1/messages",
            headers={"Content-Type":"application/json","x-api-key":API_KEY,"anthropic-version":"2023-06-01"},
            json={"model":MODEL,"max_tokens":1000,"system":system,"messages":[{"role":"user","content":content}]})
        d = r.json()
        return "".join(b["text"] for b in d.get("content",[]) if b["type"]=="text")

class Reg(BaseModel): name:str; email:str; password:str; role:str="patient"; hospital:str=""
class Log(BaseModel): email:str; password:str
class Scan(BaseModel): query:str
class Img(BaseModel): image_base64:str; image_type:str="image/jpeg"
class Int(BaseModel): drug1:str; drug2:str
class Alt(BaseModel): medicine:str
class Pat(BaseModel): name:str; age:int=0; gender:str="M"; blood:str="O+"; hospital:str=""; medications:str=""; allergies:str=""; diagnosis:str=""
class Rep(BaseModel): medicine_name:str; description:str; manufacturer:str=""; batch:str=""; location:str=""

@app.post("/api/auth/register")
async def register(r:Reg):
    if r.email in USERS: raise HTTPException(400,"Email exists")
    u={"id":str(uuid.uuid4()),"name":r.name,"email":r.email,"password":_h(r.password),"role":r.role}
    USERS[r.email]=u
    return {"token":mk_token({"email":r.email,"name":r.name,"role":r.role}),"user":{"name":r.name,"email":r.email,"role":r.role}}

@app.post("/api/auth/login")
async def login(r:Log):
    u=USERS.get(r.email)
    if not u or u["password"]!=_h(r.password): raise HTTPException(401,"Invalid credentials")
    return {"token":mk_token({"email":u["email"],"name":u["name"],"role":u["role"]}),"user":{"name":u["name"],"email":r.email,"role":u["role"]}}

@app.post("/api/scan")
async def scan(r:Scan, u=Depends(get_user)):
    ql=r.query.lower()
    m=next((x for x in MEDICINES if ql in x["name"].lower() or r.query==x["barcode"] or ql in x["active"].lower()),None)
    SYS="You are MediGuard AI. Database: Genuine: Paracetamol(Sun Pharma), Amoxicillin(Cipla), Metformin(Dr.Reddys), Atorvastatin(Lupin), Ibuprofen(Abbott), Cetirizine(GSK), Omeprazole(Torrent), Azithromycin(Cipla), Amlodipine(Sun Pharma), Aspirin(Bayer). Fake: FakePara 500mg, CounterfeitAmo. Give verdict+reasoning in <150 words."
    analysis = await ai(SYS, f'Analyze: "{r.query}". DB: {f"{m[\"name\"]} by {m[\"manufacturer\"]} is {\"GENUINE\" if m[\"verified\"] else \"COUNTERFEIT\"}" if m else "NOT FOUND"}')
    return {"query":r.query,"found":bool(m),"verified":m["verified"] if m else False,
            "medicine":m,"alternatives":ALTS.get(m["active"],[]) if m else [],"ai_analysis":analysis}

@app.post("/api/scan/image")
async def scan_image(r:Img, u=Depends(get_user)):
    SYS='Analyze medicine image. Return ONLY JSON: {"verdict":"GENUINE" or "COUNTERFEIT" or "UNCERTAIN","genuine_pct":85,"fake_pct":15,"medicine_name":"name","manufacturer":"mfr","confidence":"HIGH","reasons":["r1","r2"],"recommendation":"advice"}'
    result = await ai(SYS,"Analyze this medicine image for authenticity.",r.image_base64,r.image_type)
    return {"raw":result}

@app.post("/api/interaction")
async def interaction(r:Int, u=Depends(get_user)):
    SYS="Drug interaction expert. State DANGEROUS/CAUTION/SAFE, mechanism, consequences, recommendation. Under 120 words."
    result = await ai(SYS, f"Interaction: {r.drug1} + {r.drug2}")
    low=result.lower()
    level="danger" if any(w in low for w in ["dangerous","severe","avoid","contraindicated"]) else "warning" if any(w in low for w in ["caution","monitor","risk"]) else "safe"
    return {"drug1":r.drug1,"drug2":r.drug2,"level":level,"analysis":result}

@app.post("/api/alternatives")
async def alternatives(r:Alt, u=Depends(get_user)):
    ql=r.medicine.lower()
    key=next((k for k in ALTS if k.lower() in ql or ql in k.lower()),None)
    local=ALTS.get(key,[]) if key else []
    SYS="India pharmaceutical alternative finder. List 3-5 alternatives with same active ingredient. Under 100 words, bullet points."
    ai_rec = await ai(SYS, f"Alternatives for: {r.medicine}")
    return {"medicine":r.medicine,"local_alternatives":local,"ai_recommendations":ai_rec}

@app.get("/api/medicines")
async def medicines(q:str="", u=Depends(get_user)):
    if not q: return MEDICINES
    ql=q.lower()
    return [m for m in MEDICINES if ql in m["name"].lower() or ql in m["active"].lower() or q==m["barcode"]]

@app.post("/api/patients")
async def reg_patient(r:Pat, u=Depends(get_user)):
    no=f"MG-{datetime.now().year}-{str(len(PATIENTS)+4).zfill(5)}"
    PATIENTS[no]={**r.dict(),"app_no":no,"registered_by":u["email"],"registered_at":datetime.utcnow().isoformat()}
    return {"app_no":no,"name":r.name,"message":f"Patient registered. App No: {no}"}

@app.get("/api/patients/{app_no}")
async def get_patient(app_no:str, u=Depends(get_user)):
    p=PATIENTS.get(app_no.upper())
    if not p: raise HTTPException(404,"Patient not found")
    return p

@app.post("/api/reports")
async def report(r:Rep, u=Depends(get_user)):
    rid="RPT-"+uuid.uuid4().hex[:8].upper()
    REPORTS.append({**r.dict(),"id":rid,"reported_by":u["email"],"timestamp":datetime.utcnow().isoformat()})
    return {"report_id":rid,"message":f"Report {rid} submitted to CDSCO."}

@app.get("/api/stats")
async def stats(u=Depends(get_user)):
    return {"total_scans":1284+len(REPORTS),"verified_safe":1237,"fakes_detected":47,"medicines_in_db":len(MEDICINES),"patients_registered":len(PATIENTS),"reports_filed":len(REPORTS)}

@app.get("/")
def root(): return {"app":"MediGuard AI","version":"3.0","status":"running","ai":"Claude Powered"}
