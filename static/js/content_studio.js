
"use strict";

/**
 * GrowMate Content Studio.
 * Handles content generation, result parsing, rendering and copy actions.
 */

document.addEventListener("DOMContentLoaded", () => {
    initializeContentStudio();
});

function initializeContentStudio() {
    const form = document.getElementById("content-studio-form");

    if (!form) {
        return;
    }

    form.addEventListener("submit", handleContentGeneration);

    document.querySelectorAll("[data-copy]").forEach((button) => {
        button.addEventListener("click", () => {
            copyGeneratedContent(button.dataset.copy, button);
        });
    });
}

async function getCsrfToken() {
    const response = await fetch("/api/csrf-token");

    if (!response.ok) {
        throw new Error("Unable to verify your session. Refresh the page.");
    }

    const data = await response.json();

    if (!data.csrf_token) {
        throw new Error("Security token is unavailable. Refresh the page.");
    }

    return data.csrf_token;
}

async function handleContentGeneration(event) {
    event.preventDefault();

    const form = event.currentTarget;
    const button = document.getElementById("generate-content-button");
    const status = document.getElementById("content-status");

    if (!form.reportValidity()) {
        return;
    }

    const formData = new FormData(form);

    const requestData = {
        business_name: formData.get("business_name").trim(),
        business_type: formData.get("business_type").trim(),
        product_name: formData.get("product_name").trim(),
        product_description: formData.get("product_description").trim(),
        target_audience: formData.get("target_audience").trim(),
        platform: formData.get("platform"),
        language: formData.get("language"),
        offer: formData.get("offer").trim()
    };

    button.disabled = true;
    button.textContent = "Generating...";
    status.textContent = "Creating your marketing content. Please wait.";

    try {
        const csrfToken = await getCsrfToken();

        const response = await fetch("/api/content/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken
            },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Content generation failed.");
        }

        displayGeneratedContent(data.content);
        status.textContent = "Your marketing content is ready!";

    } catch (error) {
        status.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Generate Marketing Content";
    }
}

/**
 * Convert Gemini's plain-text response into separate result sections.
 */
function parseGeneratedContent(content) {
    if (content && typeof content === "object" && !Array.isArray(content)) {
        return content;
    }

    const result = {
        caption: "",
        call_to_action: "",
        hashtags: "",
        whatsapp_message: "",
        post_ideas: "",
        image_prompt: "",
        poster_headline: ""
    };

    if (typeof content !== "string" || !content.trim()) {
        return result;
    }

    const headingMap = {
        "CAPTION": "caption",
        "SOCIAL MEDIA CAPTION": "caption",
        "CALL TO ACTION": "call_to_action",
        "CTA": "call_to_action",
        "HASHTAGS": "hashtags",
        "WHATSAPP MESSAGE": "whatsapp_message",
        "WHATSAPP PROMOTIONAL MESSAGE": "whatsapp_message",
        "POST IDEAS": "post_ideas",
        "IMAGE GENERATION PROMPT": "image_prompt",
        "POSTER HEADLINE": "poster_headline"
    };

    let currentField = null;

    content.split(/\r?\n/).forEach((line) => {
        const match = line.match(
            /^\s*(?:#{1,6}\s*)?(?:\*\*)?(.+?)(?:\*\*)?\s*:\s*(.*)$/
        );

        if (match) {
            const heading = match[1]
                .replace(/[*_`]/g, "")
                .trim()
                .toUpperCase();

            if (headingMap[heading]) {
                currentField = headingMap[heading];

                if (match[2].trim()) {
                    result[currentField] += match[2].trim() + "\n";
                }

                return;
            }
        }

        if (currentField) {
            result[currentField] += line + "\n";
        }
    });

    Object.keys(result).forEach((key) => {
        result[key] = result[key].trim();
    });

    return result;
}

function displayGeneratedContent(content) {
    const placeholder = document.getElementById("results-placeholder");
    const results = document.getElementById("generated-content");

    const parsedContent = parseGeneratedContent(content);

    const fields = {
        "result-caption": parsedContent.caption,
        "result-cta": parsedContent.call_to_action,
        "result-hashtags": parsedContent.hashtags,
        "result-whatsapp": parsedContent.whatsapp_message,
        "result-post-ideas": parsedContent.post_ideas,
        "result-image-prompt": parsedContent.image_prompt,
        "result-poster-headline": parsedContent.poster_headline
    };

    let hasContent = false;

    Object.entries(fields).forEach(([elementId, value]) => {
        const element = document.getElementById(elementId);

        if (element) {
            element.textContent = formatContent(value);

            if (value && String(value).trim()) {
                hasContent = true;
            }
        }
    });

    if (!hasContent) {
        throw new Error(
            "The AI response did not contain recognizable content sections. Please try again."
        );
    }

    placeholder.hidden = true;
    results.hidden = false;
}

function formatContent(value) {
    if (Array.isArray(value)) {
        return value.join("\n");
    }

    if (value === null || value === undefined || !String(value).trim()) {
        return "Not provided.";
    }

    return String(value);
}

async function copyGeneratedContent(elementId, button) {
    const element = document.getElementById(elementId);

    if (
        !element ||
        !element.textContent.trim() ||
        element.textContent === "Not provided."
    ) {
        return;
    }

    try {
        await navigator.clipboard.writeText(element.textContent);

        const originalText = button.textContent;
        button.textContent = "Copied!";
        button.disabled = true;

        window.setTimeout(() => {
            button.textContent = originalText;
            button.disabled = false;
        }, 1200);

    } catch {
        document.getElementById("content-status").textContent =
            "Copy failed. Please select and copy the text manually.";
    }
}
