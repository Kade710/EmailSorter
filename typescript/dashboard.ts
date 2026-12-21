import { existsSync, readFileSync } from "node:fs";

import type { LogEntry } from "./interfaces";

const LOG_PATH = "logs/spam.jsonl";

export class EmailDashboard {
    constructor(
        private readonly logPath: string = LOG_PATH
    ) {}

    private invalidEntries = 0;

    loadEntries(): LogEntry[] {
        this.invalidEntries = 0;

        if (!existsSync(this.logPath)) {
            return [];
        }

        const content = readFileSync(
            this.logPath,
            "utf8"
        );

        const entries: LogEntry[] = [];

        for (const line of content.split("\n")) {
            if (!line.trim()) {
                continue;
            }

            try {
                const entry = JSON.parse(line) as LogEntry;

                if (
                    !entry ||
                    !["review", "spam", "phishing"]
                        .includes(entry.category) ||
                    !["none", "low", "medium", "high"]
                        .includes(entry.risk_level) ||
                    !Number.isFinite(entry.spam_probability) ||
                    entry.spam_probability < 0 ||
                    entry.spam_probability > 1 ||
                    !Number.isInteger(entry.risk_score) ||
                    entry.risk_score < 0 ||
                    !Number.isInteger(entry.suspicious_links) ||
                    entry.suspicious_links < 0 ||
                    !Array.isArray(entry.indicators) ||
                    !entry.indicators.every(
                        item => typeof item === "string"
                    )
                ) {
                    this.invalidEntries++;
                    continue;
                }

                entries.push(entry);

            } catch {
                this.invalidEntries++;
            }
        }

        return entries;
    }

    generateReport(): void {
        const entries = this.loadEntries();

        const categories = {
            review: 0,
            spam: 0,
            phishing: 0
        };

        const riskLevels = {
            none: 0,
            low: 0,
            medium: 0,
            high: 0
        };

        const indicators = new Map<string, number>();

        let totalSpamProbability = 0;
        let totalRiskScore = 0;
        let totalSuspiciousLinks = 0;

        for (const entry of entries) {
            if (entry.category !== "inbox") {
                categories[entry.category]++;
            }

            riskLevels[entry.risk_level]++;

            totalSpamProbability += entry.spam_probability;
            totalRiskScore += entry.risk_score;
            totalSuspiciousLinks += entry.suspicious_links;

            for (const indicator of entry.indicators) {
                indicators.set(
                    indicator,
                    (indicators.get(indicator) ?? 0) + 1
                );
            }
        }

        const total = entries.length;

        const averageSpamProbability = total
            ? totalSpamProbability / total
            : 0;

        const averageRiskScore = total
            ? totalRiskScore / total
            : 0;

        console.log("\n====================================");
        console.log("       EMAILSORTER DASHBOARD");
        console.log("====================================");

        console.log("\nEvent Summary");
        console.log("------------------------------------");
        console.log("Total logged events:", total);
        console.log("Invalid entries:", this.invalidEntries);
        console.log("Spam:", categories.spam);
        console.log("Phishing:", categories.phishing);
        console.log("Review:", categories.review);

        console.log("\nSecurity Risk Levels");
        console.log("------------------------------------");
        console.log("None:", riskLevels.none);
        console.log("Low:", riskLevels.low);
        console.log("Medium:", riskLevels.medium);
        console.log("High:", riskLevels.high);

        console.log("\nClassification Statistics");
        console.log("------------------------------------");

        console.log(
            "Average AI spam score:",
            `${(averageSpamProbability * 100).toFixed(2)}%`
        );

        console.log(
            "Average risk score:",
            averageRiskScore.toFixed(2)
        );

        console.log(
            "Total suspicious links:",
            totalSuspiciousLinks
        );

        console.log("\nDetected Security Indicators");
        console.log("------------------------------------");

        const rankedIndicators = [...indicators.entries()]
            .sort((a, b) => b[1] - a[1]);

        for (const [indicator, count] of rankedIndicators) {
            console.log(`${indicator}: ${count}`);
        }

        if (rankedIndicators.length === 0) {
            console.log("No indicators recorded.");
        }

        console.log("\n====================================");
    }
}

const dashboard = new EmailDashboard();

dashboard.generateReport();
