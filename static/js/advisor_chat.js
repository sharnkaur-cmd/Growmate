
"use strict";

document.addEventListener("DOMContentLoaded", initializeAdvisorChat);

function initializeAdvisorChat() {
    const form = document.getElementById("advisor-chat-form");
    const input = document.getElementById("advisor-message");
    const messages = document.getElementById("advisor-chat-messages");
    const button = document.getElementById("advisor-send-button");
    const status = document.getElementById("advisor-chat-status");
    const suggestions = document.getElementById("advisor-suggestions");

    if (!form || !input || !messages || !button || !status) {
        console.error("Advisor chatbot elements are missing.");
        return;
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = input.value.trim();

        if (!message) {
            status.textContent = "Please enter a message.";
            return;
        }

        addMessage(message, "user");
        input.value = "";

        button.disabled = true;
        button.querySelector("span").textContent = "Sending...";
        status.textContent = "GrowMate AI is preparing your answer...";

        const loadingMessage = addLoadingMessage();

        try {
            const csrfResponse = await fetch("/api/csrf-token");

            if (!csrfResponse.ok) {
                throw new Error("Could not verify your session. Refresh and try again.");
            }

            const csrfData = await csrfResponse.json();

            const response = await fetch("/api/advisor/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": csrfData.csrf_token
                },
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Could not generate a response.");
            }

            loadingMessage.remove();

            addMessage(data.answer, "assistant");
            status.textContent = "Your answer is ready.";

        } catch (error) {
            loadingMessage.remove();

            addMessage(error.message, "assistant");
            status.textContent = "Something went wrong. Please try again.";

        } finally {
            button.disabled = false;
            button.querySelector("span").textContent = "Send";
            input.focus();
        }
    });

    if (suggestions) {
        suggestions.addEventListener("click", (event) => {
            const suggestion = event.target.closest("[data-question]");

            if (!suggestion) {
                return;
            }

            input.value = suggestion.dataset.question;
            input.focus();
        });
    }

    function addMessage(text, sender) {
        const message = document.createElement("div");

        message.className = sender === "user"
            ? "advisor-message user-message"
            : "advisor-message assistant-message";

        const avatar = document.createElement("div");
        avatar.className = "advisor-message-avatar";
        avatar.textContent = sender === "user" ? "You" : "G";

        const content = document.createElement("div");
        content.className = "advisor-message-content";

        const name = document.createElement("span");
        name.className = "advisor-sender";
        name.textContent = sender === "user" ? "You" : "GrowMate AI";

        const bubble = document.createElement("div");
        bubble.className = "advisor-bubble";

        if (sender === "assistant") {
            renderMarkdown(bubble, String(text || "No response received."));
        } else {
            bubble.textContent = String(text);
        }

        content.append(name, bubble);
        message.append(avatar, content);
        messages.appendChild(message);

        messages.scrollTop = messages.scrollHeight;

        return message;
    }

    function renderMarkdown(container, markdown) {
        const lines = markdown.replace(/\r\n/g, "\n").split("\n");

        let list = null;
        let listType = null;

        function closeList() {
            if (list) {
                container.appendChild(list);
                list = null;
                listType = null;
            }
        }

        function appendInlineText(parent, text) {
            const pattern = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g;
            let lastIndex = 0;
            let match;

            while ((match = pattern.exec(text)) !== null) {
                parent.appendChild(
                    document.createTextNode(text.slice(lastIndex, match.index))
                );

                const value = match[0];

                if (value.startsWith("**")) {
                    const strong = document.createElement("strong");
                    strong.textContent = value.slice(2, -2);
                    parent.appendChild(strong);

                } else if (value.startsWith("`")) {
                    const code = document.createElement("code");
                    code.textContent = value.slice(1, -1);
                    parent.appendChild(code);

                } else {
                    const italic = document.createElement("em");
                    italic.textContent = value.slice(1, -1);
                    parent.appendChild(italic);
                }

                lastIndex = pattern.lastIndex;
            }

            parent.appendChild(
                document.createTextNode(text.slice(lastIndex))
            );
        }

        for (const rawLine of lines) {
            const line = rawLine.trim();

            if (!line) {
                closeList();
                continue;
            }

            if (/^---+$/.test(line) || /^\*\*\*+$/.test(line)) {
                closeList();

                const separator = document.createElement("hr");
                container.appendChild(separator);
                continue;
            }

            const heading = line.match(/^(#{1,3})\s+(.+)$/);

            if (heading) {
                closeList();

                const level = heading[1].length;
                const element = document.createElement(`h${level}`);

                appendInlineText(element, heading[2]);
                container.appendChild(element);
                continue;
            }

            const unordered = line.match(/^[-*•]\s+(.+)$/);
            const ordered = line.match(/^\d+[.)]\s+(.+)$/);

            if (unordered || ordered) {
                const type = unordered ? "ul" : "ol";

                if (listType !== type) {
                    closeList();

                    list = document.createElement(type);
                    listType = type;
                }

                const item = document.createElement("li");

                appendInlineText(item, (unordered || ordered)[1]);
                list.appendChild(item);
                continue;
            }

            closeList();

            const paragraph = document.createElement("p");
            appendInlineText(paragraph, line);
            container.appendChild(paragraph);
        }

        closeList();
    }

    function addLoadingMessage() {
        const message = addMessage("Thinking...", "assistant");
        message.classList.add("advisor-loading-message");
        return message;
    }
}
