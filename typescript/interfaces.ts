export type EmailCategory =
    | "inbox"
    | "review"
    | "spam"
    | "phishing";

export type RiskLevel =
    | "none"
    | "low"
    | "medium"
    | "high";

export interface ClassificationResult {
    label: "ham" | "spam";
    class_id: 0 | 1;
    confidence: number;
    spam_probability: number;
    ham_probability: number;
}

export interface LinkResult {
    url: string;
    hostname: string;
    suspicious: boolean;
    risk_score: number;
    indicators: string[];
}

export interface PhishingResult {
    suspicious: boolean;
    risk_score: number;
    risk_level: RiskLevel;
    indicators: string[];
}

export interface SecurityResult {
    suspicious: boolean;
    risk_score: number;
    risk_level: RiskLevel;
    total_links: number;
    suspicious_links: number;
    link_score: number;
    phishing_score: number;
    link_results: LinkResult[];
    phishing_results: PhishingResult;
}

export interface SortingResult {
    message_id: string;
    uid: string;
    sender: string;
    subject: string;
    category: EmailCategory;
    reason: string;
    classification: ClassificationResult;
    security: SecurityResult;
}

export interface LogEntry {
    timestamp: string;
    event_id: string;
    category: EmailCategory;
    reason: string;
    spam_probability: number;
    risk_level: RiskLevel;
    risk_score: number;
    suspicious_links: number;
    indicators: string[];
}
