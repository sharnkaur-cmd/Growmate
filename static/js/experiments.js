
"use strict";

// Experiment form elements
const experimentForm = document.getElementById("experiment-form");
const campaignSelect = document.getElementById("campaign-id");
const formMessage = document.getElementById("experiment-form-message");
const experimentsMessage = document.getElementById("experiments-message");
const experimentsList = document.getElementById("experiments-list");

// Result elements
const resultSection = document.getElementById("result-entry-section");
const resultForm = document.getElementById("result-form");
const resultMessage = document.getElementById("result-form-message");
const resultList = document.getElementById("recorded-results");
const comparisonResult = document.getElementById("comparison-result");

// Buttons
const createButton = document.getElementById("create-experiment-btn");
const saveResultButton = document.getElementById("save-result-btn");
const compareButton = document.getElementById("compare-experiment-btn");

// Application state
let csrfToken = "";
let selectedExperimentId = "";
let experiments = [];

const MAX_COUNT = 1_000_000_000;
const MAX_REVENUE = 1_000_000_000_000;


// -------------------- API HELPERS --------------------

async function fetchJSON(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            ...(options.body ? { "Content-Type": "application/json" } : {}),
            ...(options.headers || {})
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || data.message || "Request failed.");
    }

    return data;
}

async function loadCSRFToken() {
    const data = await fetchJSON("/api/csrf-token");

    csrfToken = data.csrf_token || data.csrfToken || "";

    if (!csrfToken) {
        throw new Error("Security token unavailable. Refresh the page.");
    }
}


// -------------------- UI HELPERS --------------------

function showMessage(element, message, isError = false) {
    element.textContent = message;
    element.classList.toggle("error-message", isError);
    element.classList.toggle(
        "success-message",
        !isError && Boolean(message)
    );
}

function createTextElement(tag, text, className = "") {
    const element = document.createElement(tag);
    element.textContent = String(text ?? "");

    if (className) {
        element.className = className;
    }

    return element;
}

function formatCurrency(value) {
    return `₹${Number(value).toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })}`;
}


// -------------------- CAMPAIGNS --------------------

async function loadCampaigns() {
    campaignSelect.replaceChildren();

    const initialOption = document.createElement("option");
    initialOption.value = "";
    initialOption.textContent = "Select a campaign";
    campaignSelect.appendChild(initialOption);

    try {
        const data = await fetchJSON("/api/campaigns");

        const campaigns = Array.isArray(data)
            ? data
            : (data.campaigns || []);

        campaigns.forEach((campaign) => {
            const id = campaign.id || campaign.campaign_id;

            if (!id) return;

            const option = document.createElement("option");
            option.value = id;
            option.textContent =
                campaign.campaign_name || "Unnamed campaign";

            campaignSelect.appendChild(option);
        });

        if (campaignSelect.options.length === 1) {
            initialOption.textContent = "Create a campaign first";
            campaignSelect.disabled = true;
        } else {
            campaignSelect.disabled = false;
        }
    } catch (error) {
        campaignSelect.disabled = true;
        initialOption.textContent = "Unable to load campaigns";

        showMessage(
            formMessage,
            `Campaigns could not be loaded: ${error.message}`,
            true
        );
    }
}


// -------------------- EXPERIMENT LIST --------------------

function renderExperiments() {
    experimentsList.replaceChildren();

    if (!experiments.length) {
        experimentsMessage.textContent =
            "No experiments created yet. Create your first experiment above.";
        return;
    }

    experimentsMessage.textContent = "";

    experiments.forEach((experiment) => {
        const card = document.createElement("article");
        card.className = "experiment-card";

        const heading = createTextElement(
            "h3",
            experiment.experiment_name || "Untitled experiment"
        );

        const hypothesis = createTextElement(
            "p",
            experiment.hypothesis || ""
        );

        const details = createTextElement(
            "p",
            `Variable: ${experiment.variable_to_test} | ` +
            `Metric: ${experiment.success_metric} | ` +
            `Duration: ${experiment.duration_days} days`
        );

        const variationA = createTextElement(
            "p",
            `Variation A: ${experiment.variant_a}`
        );

        const variationB = createTextElement(
            "p",
            `Variation B: ${experiment.variant_b}`
        );

        const selectButton = document.createElement("button");
        selectButton.type = "button";
        selectButton.textContent = "Record Results & Compare";

        selectButton.addEventListener("click", () => {
            selectExperiment(experiment);
        });

        card.append(
            heading,
            hypothesis,
            details,
            variationA,
            variationB,
            selectButton
        );

        experimentsList.appendChild(card);
    });
}

async function loadExperiments() {
    experimentsMessage.textContent = "Loading experiments...";

    const data = await fetchJSON("/api/experiments");

    experiments = Array.isArray(data)
        ? data
        : (data.experiments || []);

    renderExperiments();
}


// -------------------- CREATE EXPERIMENT --------------------

experimentForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!experimentForm.reportValidity()) return;

    const formData = new FormData(experimentForm);

    const payload = {
        experiment_name: formData.get("experiment_name").trim(),
        campaign_id: formData.get("campaign_id"),
        hypothesis: formData.get("hypothesis").trim(),
        variable_to_test: formData.get("variable_to_test"),
        variant_a: formData.get("variant_a").trim(),
        variant_b: formData.get("variant_b").trim(),
        success_metric: formData.get("success_metric"),
        duration_days: Number(formData.get("duration_days"))
    };

    createButton.disabled = true;
    showMessage(formMessage, "Creating experiment...");

    try {
        await fetchJSON("/api/experiments", {
            method: "POST",
            headers: {
                "X-CSRF-Token": csrfToken
            },
            body: JSON.stringify(payload)
        });

        showMessage(formMessage, "Experiment created successfully.");

        experimentForm.reset();
        document.getElementById("duration").value = "7";

        await loadExperiments();
    } catch (error) {
        showMessage(formMessage, error.message, true);
    } finally {
        createButton.disabled = false;
    }
});


// -------------------- SELECT EXPERIMENT --------------------

async function selectExperiment(experiment) {
    selectedExperimentId = experiment.id || experiment.experiment_id;

    if (!selectedExperimentId) {
        showMessage(
            experimentsMessage,
            "Experiment ID is missing.",
            true
        );
        return;
    }

    resultSection.hidden = false;

    document.getElementById("result-experiment-id").value =
        selectedExperimentId;

    document.getElementById("selected-experiment-name").textContent =
        `Recording results for: ${experiment.experiment_name}`;

    resultForm.reset();

    document.getElementById("result-clicks").value = "0";
    document.getElementById("result-conversions").value = "0";
    document.getElementById("result-revenue").value = "0";
    document.getElementById("result-engagement").value = "0";

    showMessage(resultMessage, "");
    comparisonResult.replaceChildren();

    try {
        await loadRecordedResults();
    } catch (error) {
        showMessage(resultMessage, error.message, true);
    }

    resultSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// -------------------- SAVE ACTUAL RESULTS --------------------

resultForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (!resultForm.reportValidity()) return;

    if (!selectedExperimentId) {
        showMessage(resultMessage, "Select an experiment first.", true);
        return;
    }

    const payload = {
        variant: document.getElementById("result-variant").value,
        clicks: Number(document.getElementById("result-clicks").value),
        conversions: Number(
            document.getElementById("result-conversions").value
        ),
        revenue: Number(
            document.getElementById("result-revenue").value
        ),
        engagement: Number(
            document.getElementById("result-engagement").value
        )
    };

    const counts = [
        payload.clicks,
        payload.conversions,
        payload.engagement
    ];

    if (
        counts.some(
            (value) =>
                !Number.isInteger(value) ||
                value < 0 ||
                value > MAX_COUNT
        ) ||
        !Number.isFinite(payload.revenue) ||
        payload.revenue < 0 ||
        payload.revenue > MAX_REVENUE
    ) {
        showMessage(
            resultMessage,
            "Enter valid non-negative result values within the allowed limits.",
            true
        );
        return;
    }

    if (payload.conversions > payload.clicks) {
        showMessage(
            resultMessage,
            "Conversions cannot exceed clicks.",
            true
        );
        return;
    }

    saveResultButton.disabled = true;
    showMessage(resultMessage, "Saving actual results...");

    try {
        await fetchJSON(
            `/api/experiments/${encodeURIComponent(selectedExperimentId)}/results`,
            {
                method: "POST",
                headers: {
                    "X-CSRF-Token": csrfToken
                },
                body: JSON.stringify(payload)
            }
        );

        showMessage(
            resultMessage,
            `Variation ${payload.variant} results saved successfully.`
        );

        await loadRecordedResults();
    } catch (error) {
        showMessage(resultMessage, error.message, true);
    } finally {
        saveResultButton.disabled = false;
    }
});


// -------------------- LOAD RECORDED RESULTS --------------------

async function loadRecordedResults() {
    resultList.replaceChildren();
    comparisonResult.replaceChildren();

    const data = await fetchJSON(
        `/api/experiments/${encodeURIComponent(selectedExperimentId)}/results`
    );

    const results = data.results || [];

    if (!results.length) {
        resultList.appendChild(
            createTextElement("p", "No actual results recorded yet.")
        );
        return;
    }

    ["A", "B"].forEach((variant) => {
        const result = results.find(
            (item) => item.variant === variant
        );

        const section = document.createElement("div");
        section.className = "experiment-result-item";

        section.appendChild(
            createTextElement("h4", `Variation ${variant}`)
        );

        if (!result) {
            section.appendChild(
                createTextElement("p", "Results not recorded yet.")
            );
        } else {
            section.append(
                createTextElement("p", `Clicks: ${result.clicks}`),
                createTextElement(
                    "p",
                    `Conversions: ${result.conversions}`
                ),
                createTextElement(
                    "p",
                    `Revenue: ${formatCurrency(result.revenue)}`
                ),
                createTextElement(
                    "p",
                    `Engagement: ${result.engagement}`
                )
            );
        }

        resultList.appendChild(section);
    });
}


// -------------------- COMPARE VARIATIONS --------------------

compareButton.addEventListener("click", async () => {
    if (!selectedExperimentId) {
        showMessage(
            comparisonResult,
            "Select an experiment first.",
            true
        );
        return;
    }

    compareButton.disabled = true;
    comparisonResult.textContent = "Comparing saved results...";

    try {
        const data = await fetchJSON(
            `/api/experiments/${encodeURIComponent(selectedExperimentId)}/compare`,
            {
                method: "POST",
                headers: {
                    "X-CSRF-Token": csrfToken
                },
                body: JSON.stringify({})
            }
        );

        renderComparison(data.comparison);
    } catch (error) {
        showMessage(comparisonResult, error.message, true);
    } finally {
        compareButton.disabled = false;
    }
});

function renderComparison(comparison) {
    comparisonResult.replaceChildren();

    if (!comparison) {
        showMessage(
            comparisonResult,
            "The comparison response was empty.",
            true
        );
        return;
    }

    if (comparison.status === "insufficient_data") {
        comparisonResult.appendChild(
            createTextElement(
                "p",
                comparison.message ||
                "Record actual results for both variations before comparing."
            )
        );
        return;
    }

    const heading = createTextElement(
        "h3",
        comparison.winner === "Tie"
            ? "Both variations recorded the same result"
            : `Higher recorded result: Variation ${comparison.winner}`
    );

    const metric = createTextElement(
        "p",
        `Success metric: ${comparison.success_metric}`
    );

    const valueA = comparison.variant_a?.value;
    const valueB = comparison.variant_b?.value;

    const detailsA = createTextElement(
        "p",
        `Variation A: ${valueA ?? "Unavailable"}`
    );

    const detailsB = createTextElement(
        "p",
        `Variation B: ${valueB ?? "Unavailable"}`
    );

    const difference = createTextElement(
        "p",
        `Difference: ${comparison.difference ?? "Unavailable"}`
    );

    const percentage = comparison.percentage_difference;

    const percentageText = percentage === null ||
        percentage === undefined
        ? "Percentage improvement: Not available"
        : `Percentage difference: ${percentage}%`;

    const percentageElement = createTextElement(
        "p",
        percentageText
    );

    const message = createTextElement(
        "p",
        comparison.message || "Comparison based on saved actual results."
    );

    comparisonResult.append(
        heading,
        metric,
        detailsA,
        detailsB,
        difference,
        percentageElement,
        message
    );

    if (comparison.note) {
        comparisonResult.appendChild(
            createTextElement("p", comparison.note)
        );
    }

    comparisonResult.appendChild(
        createTextElement(
            "p",
            "This comparison reflects recorded results only; " +
            "it does not establish statistical significance."
        )
    );
}


// -------------------- INITIALIZE --------------------

async function initializeExperimentLab() {
    try {
        await loadCSRFToken();
    } catch (error) {
        showMessage(experimentsMessage, error.message, true);
        return;
    }

    // Load these independently so a campaign loading error
    // does not prevent existing experiments from appearing.
    await Promise.allSettled([
        loadCampaigns(),
        loadExperiments()
    ]);
}

initializeExperimentLab();
