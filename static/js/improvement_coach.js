
"use strict";

document.addEventListener("DOMContentLoaded", initializeImprovementCoach);

async function initializeImprovementCoach() {
    const campaignSelect = document.getElementById("improvement-campaign");
    const form = document.getElementById("improvement-form");
    const message = document.getElementById("improvement-message");

    try {
        const response = await fetch("/api/analytics/campaigns");

        if (!response.ok) {
            throw new Error("Could not load campaigns.");
        }

        const data = await response.json();

        const campaigns = (data.campaigns || []).filter(
            campaign => campaign.results_recorded && campaign.actual_results
        );

        campaignSelect.innerHTML = '<option value="">Select a campaign</option>';

        campaigns.forEach(campaign => {
            const option = document.createElement("option");
            option.value = campaign.id;
            option.textContent = campaign.campaign_name;
            campaignSelect.appendChild(option);
        });

        if (campaigns.length === 0) {
            campaignSelect.innerHTML =
                '<option value="">No campaigns with recorded results</option>';
            message.textContent =
                "Record actual results before requesting AI improvements.";
        }
    } catch (error) {
        campaignSelect.innerHTML =
            '<option value="">Unable to load campaigns</option>';
        message.textContent = error.message;
    }

    form.addEventListener("submit", generateImprovements);
}

async function generateImprovements(event) {
    event.preventDefault();

    const campaignId = document.getElementById("improvement-campaign").value;
    const message = document.getElementById("improvement-message");
    const button = document.getElementById("improvement-submit");
    const resultSection = document.getElementById("improvement-result-section");
    const resultContainer = document.getElementById("improvement-result");

    if (!campaignId) {
        message.textContent = "Please select a campaign with recorded results.";
        return;
    }

    button.disabled = true;
    button.textContent = "Generating...";
    message.textContent = "Analyzing your campaign performance...";
    resultSection.hidden = true;
    resultContainer.replaceChildren();

    try {
        const csrfResponse = await fetch("/api/csrf-token");

        if (!csrfResponse.ok) {
            throw new Error("Could not verify security token.");
        }

        const csrfData = await csrfResponse.json();

        const response = await fetch("/api/analytics/improvement", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfData.csrf_token
            },
            body: JSON.stringify({ campaign_id: campaignId })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not generate improvements.");
        }

        renderRecommendations(data.recommendations, resultContainer);

        resultSection.hidden = false;
        message.textContent = "Your campaign improvement report is ready.";
    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Generate Improvements";
    }
}

function renderRecommendations(content, container) {
    container.replaceChildren();

    const lines = String(content || "")
        .replace(/\\([*#_])/g, "$1")
        .split(/\r?\n/);

    let currentList = null;

    function finishList() {
        currentList = null;
    }

    function addInlineText(element, text) {
        const parts = text.split(/(\*\*[^*]+\*\*)/g);

        parts.forEach(part => {
            if (part.startsWith("**") && part.endsWith("**")) {
                const strong = document.createElement("strong");
                strong.textContent = part.slice(2, -2);
                element.appendChild(strong);
            } else if (part) {
                element.appendChild(document.createTextNode(part));
            }
        });
    }

    lines.forEach(rawLine => {
        const line = rawLine.trim();

        if (!line || /^---+$/.test(line)) {
            finishList();
            return;
        }

        const heading = line.match(/^#{1,3}\s+(.+)$/);

        if (heading) {
            finishList();
            const title = document.createElement("h3");
            addInlineText(title, heading[1].replace(/\*+/g, ""));
            title.className = "improvement-heading";
            container.appendChild(title);
            return;
        }

        const numbered = line.match(/^\d+[.)]\s+(.+)$/);

        if (numbered) {
            if (!currentList || currentList.tagName !== "OL") {
                finishList();
                currentList = document.createElement("ol");
                currentList.className = "improvement-list";
                container.appendChild(currentList);
            }

            const item = document.createElement("li");
            addInlineText(item, numbered[1]);
            currentList.appendChild(item);
            return;
        }

        const bullet = line.match(/^[-*•]\s+(.+)$/);

        if (bullet) {
            if (!currentList || currentList.tagName !== "UL") {
                finishList();
                currentList = document.createElement("ul");
                currentList.className = "improvement-list";
                container.appendChild(currentList);
            }

            const item = document.createElement("li");
            addInlineText(item, bullet[1]);
            currentList.appendChild(item);
            return;
        }

        finishList();

        const paragraph = document.createElement("p");
        paragraph.className = "improvement-paragraph";
        addInlineText(paragraph, line);
        container.appendChild(paragraph);
    });
}
