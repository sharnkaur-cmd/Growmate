
"use strict";

/**
 * GrowMate Smart Budget Advisor.
 * Submits budget details and displays the API recommendation.
 */

document.addEventListener("DOMContentLoaded", () => {
    initializeBudgetAdvisor();
});

function initializeBudgetAdvisor() {
    const form = document.getElementById("budget-form");

    if (!form) {
        return;
    }

    form.addEventListener("submit", handleBudgetSubmission);
}

async function getCsrfToken() {
    const response = await fetch("/api/csrf-token");

    if (!response.ok) {
        throw new Error("Could not initialize secure form submission.");
    }

    const data = await response.json();
    return data.csrf_token;
}

async function handleBudgetSubmission(event) {
    event.preventDefault();

    const form = event.currentTarget;
    const message = document.getElementById("budget-message");
    const resultSection = document.getElementById("budget-result-section");
    const submitButton = document.getElementById("budget-submit");

    if (!form.reportValidity()) {
        return;
    }

    const selectedPlatforms = Array.from(
        form.querySelectorAll('input[name="platforms"]:checked')
    ).map((checkbox) => checkbox.value);

    if (selectedPlatforms.length === 0) {
        message.textContent = "Select at least one marketing platform.";
        resultSection.hidden = true;
        return;
    }

    const payload = {
        total_budget: Number(form.elements.total_budget.value),
        objective: form.elements.objective.value,
        target_group: form.elements.target_group.value,
        platforms: selectedPlatforms
    };

    submitButton.disabled = true;
    message.textContent = "Preparing your budget recommendation...";
    resultSection.hidden = true;

    try {
        const csrfToken = await getCsrfToken();

        const response = await fetch("/api/budget/recommend", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not generate recommendation.");
        }

        displayBudgetRecommendation(data);
        message.textContent = "Budget recommendation generated successfully.";
    } catch (error) {
        message.textContent = error.message;
    } finally {
        submitButton.disabled = false;
    }
}

function displayBudgetRecommendation(data) {
    const resultSection = document.getElementById("budget-result-section");
    const totalElement = document.getElementById("budget-total");
    const allocationsElement = document.getElementById("budget-allocations");
    const noteElement = document.getElementById("budget-note");

    totalElement.textContent =
        `Total budget: ₹${Number(data.total_budget).toLocaleString("en-IN")}`;

    allocationsElement.replaceChildren();

    Object.entries(data.allocations).forEach(([platform, amount]) => {
        const item = document.createElement("p");
        item.textContent =
            `${platform}: ₹${Number(amount).toLocaleString("en-IN")}`;
        allocationsElement.appendChild(item);
    });

    noteElement.textContent = data.note;
    resultSection.hidden = false;
}
