import { appendFileSync, mkdirSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { dirname } from "node:path";

import type {
    SortingResult,
    LogEntry
} from "./interfaces";

const LOG_PATH = "logs/spam.jsonl";

export class EmailLogger {
    constructor(
        private readonly logPath: string = LOG_PATH
    ) {
        mkdirSync(dirname(this.logPath), {
            recursive: true,
            mode: 0o700
        });
    }

    validate(data: unknown): data is SortingResult {
        if (!data || typeof data !== "object") {
            return false;
        }

        const result = data as SortingResult;

        return (
            ["inbox", "review", "spam", "phishing"]
                .includes(result.category) &&

            typeof result.reason === "string" &&

            result.classification != null &&

            Number.isFinite(
                result.classification.spam_probability
            ) &&

            result.classification.spam_probability >= 0 &&

            result.classification.spam_probability <= 1 &&

            result.security != null &&

            ["none", "low", "medium", "high"]
                .includes(result.security.risk_level) &&

            Number.isInteger(result.security.risk_score) &&

            result.security.risk_score >= 0 &&

            Number.isInteger(
                result.security.suspicious_links
            ) &&

            result.security.suspicious_links >= 0 &&

            Array.isArray(result.security.link_results) &&

            result.security.link_results.every(
                link =>
                    link != null &&
                    Array.isArray(link.indicators) &&
                    link.indicators.every(
                        item => typeof item === "string"
                    )
            ) &&

            result.security.phishing_results != null &&

            Array.isArray(
                result.security.phishing_results.indicators
            ) &&

            result.security.phishing_results.indicators.every(
                item => typeof item === "string"
            )
        );
    }

    log(result: SortingResult): LogEntry | null {
        if (result.category === "inbox") {
            return null;
        }

        const indicators = [
            ...result.security.phishing_results.indicators,

            ...result.security.link_results.flatMap(
                link => link.indicators
            )
        ];

        const entry: LogEntry = {
            timestamp: new Date().toISOString(),
            event_id: randomUUID(),
            category: result.category,
            reason: result.reason,

            spam_probability:
                result.classification.spam_probability,

            risk_level: result.security.risk_level,
            risk_score: result.security.risk_score,

            suspicious_links:
                result.security.suspicious_links,

            indicators: [...new Set(indicators)]
        };

        appendFileSync(
            this.logPath,
            JSON.stringify(entry) + "\n",
            {
                encoding: "utf8",
                mode: 0o600
            }
        );

        return entry;
    }
}

async function main(): Promise<void> {
    let input = "";

    process.stdin.setEncoding("utf8");

    for await (const chunk of process.stdin) {
        input += chunk;
    }

    const data: unknown = JSON.parse(input);

    const logger = new EmailLogger();

    if (!logger.validate(data)) {
        throw new Error("Invalid sorting result");
    }

    const entry = logger.log(data);

    console.log(JSON.stringify({
        success: true,
        logged: entry !== null,
        event_id: entry?.event_id ?? null
    }));
}

main().catch((error: unknown) => {
    console.error(
        error instanceof Error
            ? error.message
            : "Unknown logging error"
    );

    process.exitCode = 1;
});
