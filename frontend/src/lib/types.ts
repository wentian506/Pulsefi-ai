export type ScoreStatus = "strong" | "moderate" | "risk";

export interface ScoreDetail {
  label: string;
  value: number;
  status: ScoreStatus;
  reason: string;
  confidence: number;
  suggestion: string;
  top_factors: { feature: string; impact: number; value: number }[];
}

export interface LivingIdentity {
  momentum_score: number;
  stability: ScoreDetail;
  growth: ScoreDetail;
  cashflow: ScoreDetail;
  digital: ScoreDetail;
  compliance: ScoreDetail;
  liquidity: ScoreDetail;
  fraud_risk: ScoreDetail;
  loan_readiness: ScoreDetail;
}

export const SCORE_ORDER: (keyof Omit<LivingIdentity, "momentum_score">)[] = [
  "stability", "growth", "cashflow", "digital", "compliance", "liquidity", "fraud_risk", "loan_readiness",
];

export interface MomentumPoint { month_label: string; score: number; trend: string }
export interface MomentumData {
  current_score: number; trend: string; projected_next: number; projected_range: number;
  history: MomentumPoint[];
}

export interface LoanData { probability: number; drivers: { label: string; weight: number }[] }

export interface FraudAlert {
  id: string; alert_type: string; title: string; vendor?: string;
  severity: "high" | "medium" | "low"; reason: string; recommended_action: string;
  resolved: boolean; created_at: string;
}

export interface CoachItem { id: string; title: string; why: string; impact_label: string; status: string }

export const STATUS_COLOR: Record<ScoreStatus, string> = {
  strong: "#1ABC9C", moderate: "#F39C12", risk: "#F0435A",
};
export const STATUS_RGB: Record<ScoreStatus, string> = {
  strong: "26,188,156", moderate: "243,156,18", risk: "240,67,90",
};
export const SEV_TO_STATUS: Record<string, ScoreStatus> = {
  high: "risk", medium: "moderate", low: "strong",
};
