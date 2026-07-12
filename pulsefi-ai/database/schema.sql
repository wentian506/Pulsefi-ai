-- PulseFi AI — PostgreSQL schema (Supabase or any Postgres host)
-- Raw DDL equivalent of backend/app/models/db_models.py.
--
-- You don't need to run this by hand: the backend's startup event calls
-- Base.metadata.create_all(), which creates these tables automatically the
-- first time the app connects. This file exists for teams that prefer to
-- review/run migrations explicitly (e.g. via Supabase's SQL editor) instead.
--
-- Run with:  psql $DATABASE_URL -f database/schema.sql
-- Or: paste into Supabase Dashboard -> SQL Editor -> Run.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    firebase_uid VARCHAR UNIQUE NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    name VARCHAR NOT NULL,
    role VARCHAR DEFAULT 'owner',
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS businesses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR NOT NULL,
    gstin VARCHAR,
    sector VARCHAR,
    location VARCHAR,
    latest_features JSONB,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    doc_type VARCHAR NOT NULL,
    filename VARCHAR NOT NULL,
    storage_url VARCHAR,
    ocr_data JSONB,
    status VARCHAR DEFAULT 'processing',
    uploaded_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS score_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    momentum_score FLOAT NOT NULL,
    stability FLOAT NOT NULL,
    growth FLOAT NOT NULL,
    cashflow FLOAT NOT NULL,
    digital FLOAT NOT NULL,
    compliance FLOAT NOT NULL,
    liquidity FLOAT NOT NULL,
    fraud_risk FLOAT NOT NULL,
    loan_readiness FLOAT NOT NULL,
    explainability JSONB,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS momentum_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    month_label VARCHAR NOT NULL,
    score FLOAT NOT NULL,
    trend VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS fraud_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    alert_type VARCHAR NOT NULL,
    title VARCHAR NOT NULL,
    vendor VARCHAR,
    severity VARCHAR NOT NULL,
    reason TEXT NOT NULL,
    recommended_action TEXT NOT NULL,
    resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS coach_recommendations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    title VARCHAR NOT NULL,
    why TEXT NOT NULL,
    impact_label VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'open',
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    file_url VARCHAR NOT NULL,
    generated_at TIMESTAMP DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_businesses_user ON businesses(user_id);
CREATE INDEX IF NOT EXISTS idx_documents_business ON documents(business_id);
CREATE INDEX IF NOT EXISTS idx_snapshots_business ON score_snapshots(business_id);
CREATE INDEX IF NOT EXISTS idx_momentum_business ON momentum_history(business_id);
CREATE INDEX IF NOT EXISTS idx_fraud_business ON fraud_alerts(business_id);
CREATE INDEX IF NOT EXISTS idx_coach_business ON coach_recommendations(business_id);
