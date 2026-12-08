
"use strict";

document.addEventListener("DOMContentLoaded", loadExperimentAnalytics);

async function loadExperimentAnalytics() {
    const message = document.getElementById("experiment-analytics-message");
    const resultsList = document.getElementById("experiment-results-list");

    if (!message || !resultsList) return;

    try {
        message.textContent = "Loading experiment analytics...";

        const response = await fetch("/api/analytics/experiments", {
            method: "GET",
            headers: {
                "Accept": "application/json"
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load experiment analytics.");
        }

        document.getElementById("total-experiments").textContent =
            data.total_experiments ?? 0;

        document.getElementById("completed-experiments").textContent =
            data.completed_experiments ?? 0;

        resultsList.replaceChildren();

        if (!data.experiments || data.experiments.length === 0) {
            message.textContent = "No experiments found yet.";
            return;
        }

        message.textContent = "Experiment analytics loaded successfully.";

        data.experiments.forEach(experiment => {
            const card = document.createElement("article");
            card.className = "experiment-result-card";

            const heading = document.createElement("h3");
            heading.textContent = experiment.experiment_name || "Unnamed Experiment";
            card.appendChild(heading);

            addDetail(card, "Variable tested", experiment.variable_to_test);
            addDetail(card, "Success metric", experiment.success_metric);

            const variantA = createVariantSection("Variant A", experiment.variant_a);
            const variantB = createVariantSection("Variant B", experiment.variant_b);

            card.appendChild(variantA);
            card.appendChild(variantB);

            const winner = document.createElement("p");
            winner.className = "experiment-winner";
            winner.textContent = `Winner: ${experiment.winner || "Insufficient data"}`;
            card.appendChild(winner);

            resultsList.appendChild(card);
        });

    } catch (error) {
        console.error("Experiment analytics error:", error);
        message.textContent = error.message ||
            "Unable to load experiment analytics.";
    }
}

function addDetail(container, label, value) {
    const paragraph = document.createElement("p");
    paragraph.textContent = `${label}: ${value ?? "—"}`;
    container.appendChild(paragraph);
}

function createVariantSection(title, metrics) {
    const section = document.createElement("div");
    section.className = "experiment-variant";

    const heading = document.createElement("h4");
    heading.textContent = title;
    section.appendChild(heading);

    if (!metrics) {
        const unavailable = document.createElement("p");
        unavailable.textContent = "Results not recorded yet.";
        section.appendChild(unavailable);
        return section;
    }

    addDetail(section, "Clicks", metrics.clicks);
    addDetail(section, "Conversions", metrics.conversions);
    addDetail(section, "Conversion Rate", `${metrics.conversion_rate ?? 0}%`);
    addDetail(section, "Engagement", metrics.engagement);

    const revenue = Number(metrics.revenue || 0);

    addDetail(
        section,
        "Revenue",
        new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }).format(revenue)
    );

    return section;
}
