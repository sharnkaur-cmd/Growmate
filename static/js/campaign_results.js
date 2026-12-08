
"use strict";

document.addEventListener("DOMContentLoaded", initializeCampaignResults);

let savedCampaigns = [];

function initializeCampaignResults() {
    const form = document.getElementById("campaign-results-form");

    if (!form) return;

    loadSavedCampaigns();
    form.addEventListener("submit", handleResultsSubmission);
}

async function getCsrfToken() {
    const response = await fetch("/api/csrf-token");

    if (!response.ok) {
        throw new Error("Could not initialize secure submission.");
    }

    const data = await response.json();
    return data.csrf_token;
}

async function loadSavedCampaigns() {
    const select = document.getElementById("result-campaign");

    try {
        showResultsMessage("Loading your saved campaigns...");

        const response = await fetch("/api/campaigns");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not load campaigns.");
        }

        savedCampaigns = Array.isArray(data)
            ? data
            : data.campaigns || [];

        select.replaceChildren();

        const placeholder = document.createElement("option");
        placeholder.value = "";
        placeholder.textContent = savedCampaigns.length
            ? "Select an existing campaign"
            : "No saved campaigns found";

        select.appendChild(placeholder);

        savedCampaigns.forEach((campaign) => {
            const option = document.createElement("option");

            option.value = campaign.id;
            option.textContent =
                `${campaign.campaign_name} — ${campaign.objective} — ${campaign.platform}`;

            select.appendChild(option);
        });

        showResultsMessage(
            savedCampaigns.length
                ? `${savedCampaigns.length} saved campaign(s) loaded.`
                : "Create a campaign in Campaign Planner first."
        );

    } catch (error) {
        select.replaceChildren();

        const option = document.createElement("option");
        option.value = "";
        option.textContent = "Unable to load campaigns";
        select.appendChild(option);

        showResultsMessage(error.message);
    }
}

async function handleResultsSubmission(event) {
    event.preventDefault();

    const form = event.currentTarget;

    if (!form.reportValidity()) return;

    const button = document.getElementById("save-results-btn");

    const payload = {
        campaign_id: form.elements.campaign_id.value,
        spend: Number(form.elements.spend.value),
        impressions: Number(form.elements.impressions.value),
        reach: Number(form.elements.reach.value),
        clicks: Number(form.elements.clicks.value),
        conversions: Number(form.elements.conversions.value),
        revenue: Number(form.elements.revenue.value)
    };

    button.disabled = true;
    showResultsMessage("Saving actual campaign results...");

    try {
        const csrfToken = await getCsrfToken();

        const response = await fetch("/api/analytics/results", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not save campaign results.");
        }

        showResultsMessage("Campaign results saved successfully.");

        form.reset();
        await loadSavedCampaigns();

    } catch (error) {
        showResultsMessage(error.message);
    } finally {
        button.disabled = false;
    }
}

function showResultsMessage(message) {
    const element = document.getElementById("results-message");

    if (element) {
        element.textContent = message;
    }
}
