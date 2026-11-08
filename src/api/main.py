"""
FastAPI serving app.

PROVIDED: app setup, model/feature-store load at startup, /health, /model/info,
and the request/response schemas (so input validation → HTTP 422 works for free).
YOU IMPLEMENT: the bodies of /predict and /predict_batch (graded: FastAPI Serving, 16 pts).
"""
from __future__ import annotations

import os
import time
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.api.fraud_detector import FraudDetector
from src.streaming.feature_store import FeatureStore

app = FastAPI(title="TrustBank Fraud Detection API")

# Loaded once at startup (do NOT load the model per-request).
detector = FraudDetector()
store = FeatureStore()


class Transaction(BaseModel):
    customer_id: str
    amount: float
    merchant_category: str
    is_online: bool
    timestamp: str
    transaction_id: Optional[str] = None


class FraudPrediction(BaseModel):
    transaction_id: Optional[str] = None
    fraud_probability: float
    is_fraud: int
    model_version: str
    latency_ms: float


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/model/info")
async def model_info():
    return {"model_version": detector.model_version}


@app.post("/predict", response_model=FraudPrediction)
async def predict_fraud(txn: Transaction):
    """TODO (students):
    1. look up customer features:  store.get_customer_features(txn.customer_id)
    2. merge them with the transaction fields into one dict
    3. score:  detector.predict(merged)
    4. measure latency and return a FraudPrediction
    Invalid input already returns HTTP 422 automatically (Pydantic)."""

    start = time.perf_counter() #start a timer

    #read redis
    customer_features = store.get_customer_features(txn.customer_id)
    if customer_features is None: #handle unknown customer, get_customer_features return none
        customer_features = {
            "transaction_count": 0,
            "avg_amount": 0.0,
        }
####combine inputs
    merged = {**customer_features, **txn.model_dump()}
    result = detector.predict(merged) #returns probability, fraud decision and model  version

    latency_ms = (time.perf_counter() - start) * 1000 #measure latency
    print(
        f"[predict] customer={txn.customer_id} latency_ms={latency_ms:.3f}",
        flush=True,
    )

    return FraudPrediction(
        transaction_id=txn.transaction_id,
        **result,
        latency_ms=latency_ms,
    )


@app.post("/predict_batch")
async def predict_fraud_batch(txns: List[Transaction]):
    """TODO (students): batch version of /predict — retrieve features for all
    customers in one call (store.get_customer_features_batch) and score each."""
###Similar to the function above
    start = time.perf_counter()

####get unique customer ids, dict.fromkeys() remove duplicates and preserve order
    customer_ids = list(dict.fromkeys(txn.customer_id for txn in txns))

####this is the one use MGET
    features_by_customer = store.get_customer_features_batch(customer_ids)
####empty predictions
    predictions = []
####the same code from above
    for txn in txns:
        customer_features = features_by_customer.get(txn.customer_id)
        if customer_features is None:
            customer_features = {
                "transaction_count": 0,
                "avg_amount": 0.0,
            }

        merged = {**customer_features, **txn.model_dump()}
        result = detector.predict(merged)
####append to the empty predictions
        predictions.append(
            FraudPrediction(
                transaction_id=txn.transaction_id,
                **result,
                latency_ms=(time.perf_counter() - start) * 1000,
            )
        )

    print(
        f"[predict_batch] count={len(txns)} "
        f"latency_ms={(time.perf_counter() - start) * 1000:.3f}",
        flush=True,
    )

    return predictions

