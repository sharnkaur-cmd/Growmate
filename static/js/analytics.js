
"use strict";

document.addEventListener("DOMContentLoaded", initializeAnalytics);

let allCampaigns = [];

function initializeAnalytics() {
    const filter = document.getElementById("campaign-filter");

    if (filter) {
        filter.addEventListener("change", handleCampaignFilter);
    }

    loadAnalytics();
}

// Load campaign analytics from backend
async function loadAnalytics() {
    const message = document.getElementById("analytics-message");
    const dashboard = document.getElementById("analytics-dashboard");

    try {
        message.textContent = "Loading campaign analytics...";
        dashboard.hidden = true;

        const response = await fetch("/api/analytics/campaigns", {
            method: "GET",
            headers: {
                "Accept": "application/json"
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not load analytics.");
        }

        allCampaigns = Array.isArray(data.campaigns)
            ? data.campaigns
            : [];

        if (allCampaigns.length === 0) {
            dashboard.hidden = true;
            message.textContent =
                "No campaigns found. Create a campaign first.";
            return;
        }

        populateCampaignFilter();
        displayAnalytics(allCampaigns);

    } catch (error) {
        dashboard.hidden = true;

        message.textContent =
            error.message || "Unable to load campaign analytics.";
    }
}

// Populate campaign dropdown
function populateCampaignFilter() {
    const filter = document.getElementById("campaign-filter");

    if (!filter) return;

    filter.replaceChildren();

    addOption(filter, "all", "All Campaigns");

    allCampaigns.forEach((campaign) => {
        addOption(
            filter,
            String(campaign.id),
            campaign.campaign_name || "Unnamed Campaign"
        );
    });
}

function addOption(select, value, label) {
    const option = document.createElement("option");

    option.value = value;
    option.textContent = label;

    select.appendChild(option);
}

// Filter campaigns
function handleCampaignFilter() {
    const filter = document.getElementById("campaign-filter");

    if (!filter) return;

    const selectedId = filter.value;

    const filteredCampaigns = selectedId === "all"
        ? allCampaigns
        : allCampaigns.filter(
            (campaign) => String(campaign.id) === selectedId
        );

    displayAnalytics(filteredCampaigns);
}

// Display dashboard metrics
function displayAnalytics(campaigns) {
    const dashboard = document.getElementById("analytics-dashboard");
    const message = document.getElementById("analytics-message");

    if (!dashboard || !message) return;

    dashboard.hidden = false;

    const recordedResults = campaigns
        .filter((campaign) =>
            campaign.results_recorded &&
            campaign.actual_results
        )
        .map((campaign) => campaign.actual_results);

    const totals = recordedResults.reduce((sum, result) => {
        sum.spend += toNumber(result.spend);
        sum.revenue += toNumber(result.revenue);
        sum.reach += toNumber(result.reach);
        sum.impressions += toNumber(result.impressions);
        sum.clicks += toNumber(result.clicks);
        sum.conversions += toNumber(result.conversions);

        return sum;
    }, {
        spend: 0,
        revenue: 0,
        reach: 0,
        impressions: 0,
        clicks: 0,
        conversions: 0
    });

    // Calculate performance metrics
    const ctr = totals.impressions > 0
        ? (totals.clicks / totals.impressions) * 100
        : null;

    const conversionRate = totals.clicks > 0
        ? (totals.conversions / totals.clicks) * 100
        : null;

    const roas = totals.spend > 0
        ? totals.revenue / totals.spend
        : null;

    // Update summary cards
    setText("total-spend", formatCurrency(totals.spend));
    setText("total-revenue", formatCurrency(totals.revenue));
    setText("total-reach", formatNumber(totals.reach));
    setText("total-impressions", formatNumber(totals.impressions));
    setText("total-clicks", formatNumber(totals.clicks));
    setText("total-conversions", formatNumber(totals.conversions));

    setText("click-through-rate", formatPercent(ctr));
    setText("conversion-rate", formatPercent(conversionRate));

    setText(
        "return-on-ad-spend",
        roas === null ? "Not available" : `${roas.toFixed(2)}x`
    );

    // Update status message
    if (recordedResults.length === 0) {
        message.textContent =
            "No campaign results have been recorded for this selection yet.";
    } else {
        message.textContent =
            `${recordedResults.length} campaign result(s) included in these metrics.`;
    }

    displayCampaignList(campaigns);
}

// Display individual campaign cards
function displayCampaignList(campaigns) {
    const container = document.getElementById("campaign-results-list");

    if (!container) return;

    container.replaceChildren();

    if (campaigns.length === 0) {
        const emptyMessage = document.createElement("p");

        emptyMessage.textContent =
            "No campaigns match the selected filter.";

        container.appendChild(emptyMessage);
        return;
    }

    campaigns.forEach((campaign) => {
        const card = document.createElement("article");

        card.className = "result-card";

        const heading = document.createElement("h3");

        heading.textContent =
            campaign.campaign_name || "Unnamed Campaign";

        card.appendChild(heading);

        addDetail(card, "Objective", campaign.objective);
        addDetail(card, "Platform", campaign.platform);
        addDetail(card, "Target Group", campaign.target_group);

        addDetail(
            card,
            "Planned Budget",
            formatCurrency(campaign.budget)
        );

        addDetail(
            card,
            "Duration",
            campaign.duration_days == null
                ? "Not available"
                : `${campaign.duration_days} days`
        );

        if (campaign.results_recorded && campaign.actual_results) {
            const result = campaign.actual_results;

            addDetail(card, "Actual Spend", formatCurrency(result.spend));
            addDetail(card, "Actual Revenue", formatCurrency(result.revenue));
            addDetail(card, "Reach", formatNumber(result.reach));
            addDetail(card, "Impressions", formatNumber(result.impressions));
            addDetail(card, "Clicks", formatNumber(result.clicks));
            addDetail(card, "Conversions", formatNumber(result.conversions));

            addStatus(card, "Actual results: Recorded");
        } else {
            addStatus(card, "Actual results: Not recorded yet.");
        }

        container.appendChild(card);
    });
}

// Add campaign details
function addDetail(container, label, value) {
    const paragraph = document.createElement("p");

    paragraph.textContent =
        `${label}: ${value ?? "Not available"}`;

    container.appendChild(paragraph);
}

// Add result status
function addStatus(container, text) {
    const status = document.createElement("p");

    status.textContent = text;
    status.className = "analytics-status";

    container.appendChild(status);
}

// Safely convert values to numbers
function toNumber(value) {
    const number = Number(value);

    return Number.isFinite(number) ? number : 0;
}

// Update HTML text
function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value;
    }
}

// Currency formatting
function formatCurrency(value) {
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(toNumber(value));
}

// Number formatting
function formatNumber(value) {
    return toNumber(value).toLocaleString("en-IN");
}

// Percentage formatting
function formatPercent(value) {
    return value === null
        ? "Not available"
        : `${value.toFixed(2)}%`;
}
