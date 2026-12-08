
"use strict";

/**
 * GrowMate AI - Margin-Safe Offer Engine.
 * Loads saved products and calculates discount profitability.
 */

document.addEventListener("DOMContentLoaded", initializeOfferEngine);

function initializeOfferEngine() {
    const form = document.getElementById("offer-form");

    if (!form) {
        return;
    }

    form.addEventListener("submit", handleOfferCalculation);

    loadProducts();
}

async function loadProducts() {
    const select = document.getElementById("offer-product");

    try {
        const response = await fetch("/api/products");

        if (!response.ok) {
            throw new Error("Unable to load saved products.");
        }

        const data = await response.json();
        const products = data.products || [];

        select.replaceChildren();

        if (products.length === 0) {
            addOption(select, "", "No saved products found");
            select.disabled = true;
            return;
        }

        addOption(select, "", "Select a product");

        products.forEach((product) => {
            addOption(select, product.id, product.name);
        });

    } catch (error) {
        select.replaceChildren();
        addOption(select, "", error.message);
        select.disabled = true;
    }
}

function addOption(select, value, label) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    select.appendChild(option);
}

async function getCsrfToken() {
    const response = await fetch("/api/csrf-token");

    if (!response.ok) {
        throw new Error("Unable to get security token.");
    }

    const data = await response.json();
    return data.csrf_token;
}

async function handleOfferCalculation(event) {
    event.preventDefault();

    const form = event.currentTarget;

    if (!form.reportValidity()) {
        return;
    }

    const button = document.getElementById("calculate-offer-btn");
    const message = document.getElementById("offer-message");

    button.disabled = true;
    button.textContent = "Calculating...";
    message.textContent = "";

    try {
        const csrfToken = await getCsrfToken();

        const offer = {
            product_id: form.elements.product_id.value,
            discount_percent: Number(form.elements.discount_percent.value),
            minimum_profit_margin: Number(
                form.elements.minimum_profit_margin.value
            )
        };

        const response = await fetch("/api/offers/calculate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken
            },
            body: JSON.stringify(offer)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Offer calculation failed.");
        }

        displayOfferResult(data.result);

        message.textContent = "Offer analysis completed.";
        message.style.color = "green";

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "#b42318";

        document.getElementById("offer-result-section").hidden = true;
    } finally {
        button.disabled = false;
        button.textContent = "Check Offer Safety";
    }
}

function displayOfferResult(result) {
    const section = document.getElementById("offer-result-section");
    const container = document.getElementById("offer-result");

    container.replaceChildren();

    const status = document.createElement("h3");
    status.textContent = `Status: ${result.status}`;

    const details = [
        ["Product", result.product_name],
        ["Original Price", formatCurrency(result.original_price)],
        ["Cost Price", formatCurrency(result.cost_price)],
        ["Discount", `${result.discount_percent}%`],
        ["Discounted Price", formatCurrency(result.discounted_price)],
        ["Profit After Discount", formatCurrency(result.profit)],
        ["Profit Margin", `${result.profit_margin}%`],
        ["Minimum Required Margin", `${result.minimum_profit_margin}%`],
        ["Maximum Safe Discount", `${result.maximum_safe_discount}%`]
    ];

    const list = document.createElement("div");
    list.className = "campaign-card";

    details.forEach(([label, value]) => {
        const paragraph = document.createElement("p");
        paragraph.textContent = `${label}: ${value}`;
        list.appendChild(paragraph);
    });

    const recommendation = document.createElement("p");

    if (!result.is_profitable) {
        recommendation.textContent =
            "Warning: This discount causes a loss. Do not use this offer.";
    } else if (!result.meets_target_margin) {
        recommendation.textContent =
            `This offer is below your target margin. Consider a discount of ${result.maximum_safe_discount}% or less.`;
    } else {
        recommendation.textContent =
            "This offer meets your minimum profit margin.";
    }

    container.append(status, list, recommendation);
    section.hidden = false;
}

function formatCurrency(value) {
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2
    }).format(Number(value));
}
