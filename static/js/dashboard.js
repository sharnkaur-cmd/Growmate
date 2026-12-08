
"use strict";

document.addEventListener("DOMContentLoaded", initializeDashboard);

async function initializeDashboard() {
    const status = document.getElementById("dashboard-status");

    const results = await Promise.allSettled([
        fetchDashboardData("/api/business-profile"),
        fetchDashboardData("/api/analytics/campaigns")
    ]);

    const profileResult = results[0];
    const analyticsResult = results[1];

    if (profileResult.status === "fulfilled") {
        updateBusinessProfile(profileResult.value);
    } else {
        console.info("Business profile is not available yet.");
    }

    if (analyticsResult.status === "fulfilled") {
        updatePerformanceMetrics(analyticsResult.value);

        if (status) {
            status.textContent = analyticsResult.value.message ||
                "Dashboard information loaded successfully.";
        }
    } else {
        console.error(
            "Analytics loading error:",
            analyticsResult.reason
        );

        if (status) {
            status.textContent =
                "Unable to load campaign analytics. Please try again.";
        }
    }
}

async function fetchDashboardData(url) {
    const response = await fetch(url, {
        method: "GET",
        headers: {
            "Accept": "application/json"
        },
        credentials: "same-origin"
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || data.message || "Request failed.");
    }

    return data;
}

function updateBusinessProfile(profile) {
    const nameElement = document.getElementById(
        "dashboard-business-name"
    );

    const categoryElement = document.getElementById(
        "dashboard-business-category"
    );

    if (nameElement) {
        nameElement.textContent =
            profile.business_name || "Your Business";
    }

    if (categoryElement) {
        categoryElement.textContent =
            profile.industry ||
            profile.business_type ||
            "Your marketing workspace at a glance";
    }
        const locationElement = document.getElementById(
        "dashboard-business-location"
    );

    if (locationElement) {
        locationElement.textContent = profile.city
            ? "Location: " + profile.city
            : "";
    }
}

function updatePerformanceMetrics(analytics) {
    setMetric("metric-campaigns", analytics.campaign_count);
    setMetric("metric-impressions", analytics.total_impressions);
    setMetric("metric-clicks", analytics.total_clicks);
    setMetric("metric-conversions", analytics.total_conversions);
}function updatePerformanceMetrics(analytics) {
    setMetric("metric-campaigns", analytics.campaign_count);
    setMetric("metric-impressions", analytics.total_impressions);
    setMetric("metric-clicks", analytics.total_clicks);
    setMetric("metric-conversions", analytics.total_conversions);
    setMetric("metric-reach", analytics.total_reach);

    setMetric(
        "metric-revenue",
        analytics.total_revenue,
        true
    );
}

function setMetric(elementId, value, isCurrency = false) {
    const element = document.getElementById(elementId);

    if (!element) return;

    const number = Number(value);

    if (!Number.isFinite(number)) {
        element.textContent = "0";
        return;
    }

    element.textContent = isCurrency
        ? "₹" + number.toLocaleString("en-IN", {
            maximumFractionDigits: 2
        })
        : number.toLocaleString("en-IN");
}