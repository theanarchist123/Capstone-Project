# Copyright (c) 2026 Shravanya Andhale, Nikhil Kadam, Sanket Patil, Khushi Shukla,
# Asma Parveen I Siddavatam and Pradnya Karekar
"""
FastAPI service for the Breast Cancer CDSS clinician UI.

Thin transport layer over src.integration.pipeline.CDSSPipeline. It contains no
clinical logic: every result is produced by the guideline, safety and treatment
engines and validated against the JSON-Schema contracts.

Run:  uvicorn api.main:app --reload --port 8000
"""

import json
import os
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.integration.pipeline import CDSSPipeline

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_DIR = os.path.join(WORKSPACE_DIR, "data", "sample")

SCENARIOS = {
    "a": ("scenario_a_complete_profile.json", "Complete profile"),
    "b": ("scenario_b_her2_equivocal.json", "HER2 equivocal (IHC 2+, ISH pending)"),
    "c": ("scenario_c_missing_information.json", "Missing information"),
    "d": ("scenario_d_er_low_notification.json", "ER-low notification"),
    "e": ("scenario_e_temporal_segregation.json", "Temporal segregation"),
}

app = FastAPI(
    title="Breast Cancer CDSS API",
    description="Decision support for clinicians. Never prescribes treatment; all output requires manual review.",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

_pipeline: Optional[CDSSPipeline] = None


def get_pipeline() -> CDSSPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = CDSSPipeline(workspace_dir=WORKSPACE_DIR, validate_schemas=True)
    return _pipeline


def load_scenario(scenario_id: str) -> Dict[str, Any]:
    if scenario_id not in SCENARIOS:
        raise HTTPException(status_code=404, detail=f"Unknown scenario '{scenario_id}'")
    path = os.path.join(SAMPLE_DIR, SCENARIOS[scenario_id][0])
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    # Some scenario fixtures wrap the canonical profile under a "profile" key.
    return data["profile"] if "profile" in data and "patient_id" not in data else data


class AnalyzeRequest(BaseModel):
    patient_profile: Dict[str, Any]
    candidate_medications: Optional[List[str]] = None


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/api/scenarios")
def list_scenarios() -> List[Dict[str, str]]:
    out = []
    for sid, (_, title) in SCENARIOS.items():
        profile = load_scenario(sid)
        out.append({"id": sid, "title": title, "patient_id": profile.get("patient_id", "")})
    return out


@app.get("/api/scenarios/{scenario_id}")
def get_scenario(scenario_id: str) -> Dict[str, Any]:
    return load_scenario(scenario_id)


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest) -> Dict[str, Any]:
    try:
        return get_pipeline().process_patient_profile(req.patient_profile, req.candidate_medications)
    except Exception as exc:  # schema or engine failure -> clear client error
        raise HTTPException(status_code=422, detail=f"{type(exc).__name__}: {exc}")


@app.get("/api/scenarios/{scenario_id}/analysis")
def analyze_scenario(scenario_id: str) -> Dict[str, Any]:
    return analyze(AnalyzeRequest(patient_profile=load_scenario(scenario_id)))
