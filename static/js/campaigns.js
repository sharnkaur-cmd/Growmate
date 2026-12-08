
"use strict";

/**
 * GrowMate AI - Campaign Planner.
 * Creates, displays and deletes campaigns through the Flask API.
 */

document.addEventListener("DOMContentLoaded", () => {
    initializeCampaignPlanner();
});

function initializeCampaignPlanner() {
    const form = document.getElementById("campaign-form");

    if (!form) {
        return;
    }

    form.addEventListener("submit", handleCampaignCreation);

    loadCampaigns();
}

async function getCsrfToken() {
    const response = await fetch("/api/csrf-token");

    if (!response.ok) {
        throw new Error("Unable to get security token.");
    }

    const data = await response.json();
    return data.csrf_token;
}

async function handleCampaignCreation(event) {
    event.preventDefault();

    const form = event.currentTarget;

    if (!form.reportValidity()) {
        return;
    }

    const button = document.getElementById("create-campaign-btn");
    const message = document.getElementById("campaign-message");

    button.disabled = true;
    button.textContent = "Creating campaign...";
    message.textContent = "";

    try {
        const csrfToken = await getCsrfToken();

        const campaign = {
            campaign_name: form.elements.campaign_name.value.trim(),
            product_id: form.elements.product_id.value.trim(),
            objective: form.elements.objective.value,
            platform: form.elements.platform.value,
            target_group: form.elements.target_group.value,
            budget: Number(form.elements.budget.value),
            duration_days: Number(form.elements.duration_days.value)
        };

        const response = await fetch("/api/campaigns", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken
            },
            body: JSON.stringify(campaign)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Campaign creation failed.");
        }

        message.textContent = "Campaign created successfully!";
        message.style.color = "green";

        form.reset();
        await loadCampaigns();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "#b42318";
    } finally {
        button.disabled = false;
        button.textContent = "Create Campaign";
    }
}

async function loadCampaigns() {
    const container = document.getElementById("campaigns-list");

    if (!container) {
        return;
    }

    container.textContent = "Loading campaigns...";

    try {
        const response = await fetch("/api/campaigns");

        if (!response.ok) {
            throw new Error("Unable to load campaigns.");
        }

        const data = await response.json();

        displayCampaigns(data.campaigns || []);

    } catch (error) {
        container.textContent = error.message;
    }
}

function displayCampaigns(campaigns) {
    const container = document.getElementById("campaigns-list");

    container.replaceChildren();

    if (campaigns.length === 0) {
        const emptyMessage = document.createElement("p");
        emptyMessage.className = "campaign-empty";
        emptyMessage.textContent = "No campaigns created yet.";
        container.appendChild(emptyMessage);
        return;
    }

    campaigns.forEach((campaign) => {
        const card = document.createElement("article");
        card.className = "campaign-card";

        const heading = document.createElement("h3");
        heading.textContent = campaign.campaign_name;

        const details = [
            `Objective: ${campaign.objective}`,
            `Product ID: ${campaign.product_id}`,
            `Platform: ${campaign.platform}`,
            `Target group: ${campaign.target_group}`,
            `Budget: ₹${Number(campaign.budget).toLocaleString("en-IN")}`,
            `Duration: ${campaign.duration_days} days`
        ];

        card.appendChild(heading);

        details.forEach((detail) => {
            const paragraph = document.createElement("p");
            paragraph.textContent = detail;
            card.appendChild(paragraph);
        });

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "campaign-delete-btn";
        deleteButton.textContent = "Delete Campaign";

        deleteButton.addEventListener("click", () => {
            deleteCampaign(campaign.id);
        });

        card.appendChild(deleteButton);
        container.appendChild(card);
    });
}

async function deleteCampaign(campaignId) {
    if (!campaignId) {
        return;
    }

    const confirmed = window.confirm(
        "Are you sure you want to delete this campaign?"
    );

    if (!confirmed) {
        return;
    }

    try {
        const csrfToken = await getCsrfToken();

        const response = await fetch(
            `/api/campaigns/${encodeURIComponent(campaignId)}`,
            {
                method: "DELETE",
                headers: {
                    "X-CSRF-Token": csrfToken
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to delete campaign.");
        }

        await loadCampaigns();

    } catch (error) {
        window.alert(error.message);
    }
}
