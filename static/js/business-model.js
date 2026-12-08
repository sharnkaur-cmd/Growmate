
"use strict";

document.addEventListener("DOMContentLoaded", initializeBusinessModel);

function initializeBusinessModel() {
    const form = document.getElementById("business-model-form");

    if (!form) return;

    loadBusinessModel();

    form.addEventListener("submit", saveBusinessModel);
}

async function loadBusinessModel() {
    const message = document.getElementById("business-model-message");

    try {
        const response = await fetch("/api/business-model", {
            method: "GET",
            headers: {
                "Accept": "application/json"
            },
            credentials: "same-origin"
        });

        const data = await response.json();

        if (response.status === 404) {
            return;
        }

        if (!response.ok) {
            throw new Error(data.message || "Unable to load business model.");
        }

        populateBusinessModelForm(data);

        if (message) {
            message.textContent = "Saved business model loaded.";
        }
    } catch (error) {
        console.error("Business model loading error:", error);

        if (message) {
            message.textContent = "Could not load your saved business model.";
        }
    }
}

function populateBusinessModelForm(data) {
    const fields = [
        "business_name",
        "business_model",
        "description",
        "target_customers",
        "customer_problem",
        "value_proposition",
        "pricing_strategy",
        "average_price",
        "revenue_streams",
        "growth_goals"
    ];

    fields.forEach((field) => {
        const input = document.getElementById(
            field === "business_name" ? "model-name" :
            field === "business_model" ? "model-type" :
            field === "description" ? "model-description" :
            field === "target_customers" ? "target-customers" :
            field === "customer_problem" ? "customer-problem" :
            field === "value_proposition" ? "value-proposition" :
            field === "pricing_strategy" ? "pricing-strategy" :
            field === "average_price" ? "average-price" :
            field === "revenue_streams" ? "revenue-streams" :
            "growth-goals"
        );

        if (input && data[field] !== undefined && data[field] !== null) {
            input.value = data[field];
        }
    });
}

async function getCsrfToken() {
    const response = await fetch("/api/csrf-token", {
        credentials: "same-origin"
    });

    const data = await response.json();

    if (!response.ok || !data.csrf_token) {
        throw new Error("Unable to retrieve security token.");
    }

    return data.csrf_token;
}

async function saveBusinessModel(event) {
    event.preventDefault();

    const form = event.currentTarget;
    const message = document.getElementById("business-model-message");
    const button = document.getElementById("save-business-model");

    const formData = new FormData(form);
    const businessModel = Object.fromEntries(formData.entries());

    businessModel.average_price =
        businessModel.average_price === ""
            ? null
            : Number(businessModel.average_price);

    try {
        button.disabled = true;
        button.textContent = "Saving...";

        const csrfToken = await getCsrfToken();

        const response = await fetch("/api/business-model", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "X-CSRF-Token": csrfToken
            },
            credentials: "same-origin",
            body: JSON.stringify(businessModel)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.message || data.error || "Unable to save business model."
            );
        }

        message.textContent = "Business model saved successfully!";
    } catch (error) {
        console.error("Business model saving error:", error);
        message.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Save Business Model";
    }
}
