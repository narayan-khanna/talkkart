# app/main.py
import time
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .schemas import QueryRequest, QueryResponse, FeedbackRequest
from .model_components import PersonaClassifier, FeatureExtractor, ActionMapper, EpsilonGreedyBandit

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Contextual Bandit Service", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize singletons on startup
@app.on_event("startup")
def startup_event():
    global classifier, extractor, mapper, bandit
    classifier = PersonaClassifier()
    extractor = FeatureExtractor()
    mapper = ActionMapper()
    bandit = EpsilonGreedyBandit(epsilon=settings.bandit_epsilon)
    logger.info("Model components initialized.")

@app.get("/health")
def health():
    return {"status": "ok", "service": "contextual-bandit"}

@app.post("/recommend", response_model=QueryResponse)
def recommend(req: QueryRequest):
    start = time.time()
    logger.info("Received recommend request: %s", req.query)
    # Step 1: classify
    persona = classifier.classify(req.query)
    logger.info("Persona Classified: %s", persona)
    # Step 2: extract features
    features = extractor.extract(req.query)
    logger.info("Persona Classified: %s", features)
    
    features["persona"] = persona
    # Step 3: candidate actions
    candidate_actions = mapper.map_actions(persona)
    # Step 4: bandit selection
    actions = bandit.select_top_k_actions(features, candidate_actions, k=req.k)
    duration = time.time() - start
    logger.info("recommend completed in %.3fs for persona=%s", duration, persona)
    return {"persona": persona, "features": features, "actions": actions}

@app.post("/feedback")
def feedback(req: FeedbackRequest):
    logger.info("Received feedback: persona=%s action=%s reward=%s", req.persona, req.action, req.reward)
    # Defensive checks
    if req.reward not in (0, 1):
        raise HTTPException(status_code=400, detail="reward must be 0 or 1")
    # update bandit
    bandit.update(req.features, req.action, req.reward)
    return {"status": "ok", "message": "feedback recorded"}
