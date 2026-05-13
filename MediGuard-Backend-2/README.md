# 🛡️ MediGuard AI — Submission Ready
## Team VOID · AI4India Hackathon

### INSTANT START (No backend needed)
1. Open `frontend/index.html` in browser
2. Login: demo@mediguard.ai / demo123
3. All features work immediately!

### Features
- ✅ Login / Register page
- ✅ Live QR/Barcode scanner (real jsQR library)
- ✅ Image upload with fake/genuine percentage
- ✅ Medicine search + alternatives
- ✅ Real Claude AI analysis
- ✅ Drug interaction checker
- ✅ Live alerts dashboard
- ✅ Patient history with App No.
- ✅ Hospital registration system
- ✅ Report fake medicines

### Backend (Python)
```
cd backend
pip install -r requirements.txt
# Edit .env → add ANTHROPIC_API_KEY
uvicorn main:app --reload
```

### Demo Barcodes
- 8901234567890 → Paracetamol ✅ Genuine
- 8903456789012 → Metformin ✅ Genuine  
- 0000000000000 → FakePara ⚠️ FAKE
- 1111111111111 → CounterfeitAmo ⚠️ FAKE

### Demo Patient App Numbers
- MG-2025-00001 → Anjali Sharma
- MG-2025-00002 → Rahul Menon
- MG-2025-00003 → Deepak Iyer

*ShareKnowledge & BuildTogether 🚀*
