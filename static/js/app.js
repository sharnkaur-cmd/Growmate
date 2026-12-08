
"use strict";

/**
 * GrowMate frontend entry point.
 * Initializes page functionality after the DOM is ready.
 */

document.addEventListener("DOMContentLoaded", () => {
    initializeHealthCheck();
    initializeBusinessProfileForm();
    initializeProductsPage();
    initializeCustomersPage();
});

/**
 * Checks whether the GrowMate backend is responding.
 * Updates the header status without displaying technical errors.
 */
async function initializeHealthCheck() {
    const statusElement = document.querySelector(".status");

    if (!statusElement) {
        return;
    }

    try {
        const response = await fetch("/api/health", {
            method: "GET",
            headers: {
                Accept: "application/json",
            },
        });

        if (!response.ok) {
            throw new Error("Health check failed.");
        }

        const result = await response.json();

        statusElement.setAttribute(
            "aria-label",
            result.status === "healthy"
                ? "GrowMate system is online"
                : "GrowMate system status unavailable"
        );
    } catch {
        statusElement.setAttribute(
            "aria-label",
            "GrowMate system status unavailable"
        );
    }
}

/**
 * Loads and saves the current business profile.
 * Uses the Flask session and CSRF token for protected submissions.
 */
async function initializeBusinessProfileForm() {
    const form = document.querySelector("#business-profile-form");
    const statusElement = document.querySelector("#profile-status");

    // This page may not contain a business profile form.
    if (!form || !statusElement) {
        return;
    }

    const submitButton = form.querySelector('button[type="submit"]');

    /**
     * Retrieves a CSRF token for the current browser session.
     */
    async function getCsrfToken() {
        const response = await fetch("/api/csrf-token", {
            method: "GET",
            headers: {
                Accept: "application/json",
            },
        });

        if (!response.ok) {
            throw new Error("Could not prepare secure submission.");
        }

        const result = await response.json();

        if (!result.csrf_token) {
            throw new Error("Security token is unavailable.");
        }

        return result.csrf_token;
    }

    /**
     * Loads an existing profile without creating sample information.
     */
    async function loadBusinessProfile() {
        try {
            const response = await fetch("/api/business-profile", {
                method: "GET",
                headers: {
                    Accept: "application/json",
                },
            });

            if (response.status === 404) {
                statusElement.textContent =
                    "Add your business details to get started.";
                return;
            }

            if (!response.ok) {
                throw new Error("Could not load your business profile.");
            }

            const profile = await response.json();

            Object.entries(profile).forEach(([name, value]) => {
                const field = form.elements.namedItem(name);

                if (field) {
                    field.value = value ?? "";
                }
            });

            statusElement.textContent =
                "Your saved business profile is loaded.";
        } catch (error) {
            statusElement.textContent =
                error.message || "Unable to load your business profile.";
        }
    }

    /**
     * Sends the owner's submitted details to the Flask API.
     */
    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        submitButton.disabled = true;
        statusElement.textContent = "Saving your business profile...";

        try {
            const csrfToken = await getCsrfToken();
            const formData = new FormData(form);
            const profile = Object.fromEntries(formData.entries());

            const response = await fetch("/api/business-profile", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Accept: "application/json",
                    "X-CSRF-Token": csrfToken,
                },
                body: JSON.stringify(profile),
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to save your business profile."
                );
            }

            statusElement.textContent =
                "Your business profile was saved successfully.";
        } catch (error) {
            statusElement.textContent =
                error.message || "Something went wrong. Please try again.";
        } finally {
            submitButton.disabled = false;
        }
    });

    await loadBusinessProfile();
}

/**
 * Initializes product and service management.
 * Supports adding, viewing, editing and deleting saved products.
 */
async function initializeProductsPage() {
    const form = document.querySelector("#product-form");
    const productsList = document.querySelector("#products-list");

    if (!form || !productsList) {
        return;
    }

    const statusElement = document.querySelector("#product-status");
    const submitButton = document.querySelector("#product-submit-button");
    const cancelButton = document.querySelector("#cancel-product-edit");
    const productIdField = document.querySelector("#product-id");

    const fields = {
        name: form.elements.namedItem("name"),
        category: form.elements.namedItem("category"),
        description: form.elements.namedItem("description"),
        selling_price: form.elements.namedItem("selling_price"),
        cost_price: form.elements.namedItem("cost_price"),
    };

    async function getCsrfToken() {
        const response = await fetch("/api/csrf-token", {
            headers: { Accept: "application/json" },
        });

        if (!response.ok) {
            throw new Error("Could not prepare secure submission.");
        }

        const result = await response.json();

        if (!result.csrf_token) {
            throw new Error("Security token is unavailable.");
        }

        return result.csrf_token;
    }

    function getProductData() {
        return {
            name: fields.name.value.trim(),
            category: fields.category.value.trim(),
            description: fields.description.value.trim(),
            selling_price: Number(fields.selling_price.value),
            cost_price: Number(fields.cost_price.value),
        };
    }

    function resetForm() {
        form.reset();
        productIdField.value = "";
        submitButton.textContent = "Add product →";
        cancelButton.hidden = true;
    }

    function createTextElement(tag, className, text) {
        const element = document.createElement(tag);
        element.className = className;
        element.textContent = text;
        return element;
    }

    function createProductCard(product) {
        const card = document.createElement("article");
        card.className = "product-item";

        const heading = createTextElement(
            "h3",
            "product-item-name",
            product.name
        );

        const category = createTextElement(
            "p",
            "product-item-category",
            product.category
        );

        const description = createTextElement(
            "p",
            "product-item-description",
            product.description || "No description provided."
        );

        const sellingPrice = createTextElement(
            "p",
            "product-item-price",
            `Selling price: ₹${Number(product.selling_price).toFixed(2)}`
        );

        const costPrice = createTextElement(
            "p",
            "product-item-cost",
            `Cost price: ₹${Number(product.cost_price).toFixed(2)}`
        );

        const profit = Number(product.selling_price) -
            Number(product.cost_price);

        const margin = Number(product.selling_price) > 0
            ? (profit / Number(product.selling_price)) * 100
            : 0;

        const profitElement = createTextElement(
            "p",
            "product-item-profit",
            `Gross profit: ₹${profit.toFixed(2)} (${margin.toFixed(1)}% margin)`
        );

        const actions = document.createElement("div");
        actions.className = "product-item-actions";

        const editButton = document.createElement("button");
        editButton.type = "button";
        editButton.textContent = "Edit";
        editButton.dataset.action = "edit";
        editButton.dataset.id = product.id;

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.textContent = "Delete";
        deleteButton.dataset.action = "delete";
        deleteButton.dataset.id = product.id;

        actions.append(editButton, deleteButton);

        card.append(
            heading,
            category,
            description,
            sellingPrice,
            costPrice,
            profitElement,
            actions
        );

        return card;
    }

    async function loadProducts() {
        productsList.textContent = "Loading your products...";

        try {
            const response = await fetch("/api/products", {
                headers: { Accept: "application/json" },
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Could not load products."
                );
            }

            productsList.replaceChildren();

            if (!result.products || result.products.length === 0) {
                productsList.append(
                    createTextElement(
                        "p",
                        "profile-status",
                        "No products added yet. Add your first product above."
                    )
                );
                return;
            }

            const container = document.createElement("div");
            container.className = "products-grid";

            result.products.forEach((product) => {
                container.append(createProductCard(product));
            });

            productsList.append(container);
        } catch (error) {
            productsList.textContent =
                error.message || "Unable to load your products.";
        }
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        if (!form.reportValidity()) {
            return;
        }

        submitButton.disabled = true;
        statusElement.textContent = "Saving product...";

        try {
            const csrfToken = await getCsrfToken();
            const productId = productIdField.value;

            const response = await fetch(
                productId
                    ? `/api/products/${encodeURIComponent(productId)}`
                    : "/api/products",
                {
                    method: productId ? "PUT" : "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Accept: "application/json",
                        "X-CSRF-Token": csrfToken,
                    },
                    body: JSON.stringify(getProductData()),
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to save product."
                );
            }

            statusElement.textContent = result.message;
            resetForm();
            await loadProducts();
        } catch (error) {
            statusElement.textContent =
                error.message || "Something went wrong.";
        } finally {
            submitButton.disabled = false;
        }
    });

    productsList.addEventListener("click", async (event) => {
        const button = event.target.closest("button[data-action]");

        if (!button) {
            return;
        }

        const productId = button.dataset.id;
        const action = button.dataset.action;

        if (action === "edit") {
            button.disabled = true;

            try {
                const response = await fetch("/api/products", {
                    headers: { Accept: "application/json" },
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Unable to find product."
                    );
                }

                const product = result.products.find(
                    (item) => item.id === productId
                );

                if (!product) {
                    throw new Error("Product not found.");
                }

                productIdField.value = product.id;

                Object.entries(fields).forEach(([key, field]) => {
                    field.value = product[key] ?? "";
                });

                submitButton.textContent = "Update product →";
                cancelButton.hidden = false;
                statusElement.textContent = "Editing " + product.name + ".";

                form.scrollIntoView({
                    behavior: "smooth",
                    block: "start",
                });
            } catch (error) {
                statusElement.textContent = error.message;
            } finally {
                button.disabled = false;
            }

            return;
        }

        if (action === "delete") {
            const confirmed = window.confirm(
                "Are you sure you want to delete this product?"
            );

            if (!confirmed) {
                return;
            }

            button.disabled = true;

            try {
                const csrfToken = await getCsrfToken();

                const response = await fetch(
                    `/api/products/${encodeURIComponent(productId)}`,
                    {
                        method: "DELETE",
                        headers: {
                            Accept: "application/json",
                            "X-CSRF-Token": csrfToken,
                        },
                    }
                );

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Unable to delete product."
                    );
                }

                statusElement.textContent = result.message;

                if (productIdField.value === productId) {
                    resetForm();
                }

                await loadProducts();
            } catch (error) {
                statusElement.textContent = error.message;
                button.disabled = false;
            }
        }
    });

    cancelButton.addEventListener("click", () => {
        resetForm();
        statusElement.textContent = "Editing cancelled.";
    });

    await loadProducts();
}

async function initializeCustomersPage() {
    const form = document.getElementById("customer-form");

    if (!form) return;

    const nameInput = document.getElementById("customer-name");
    const phoneInput = document.getElementById("customer-phone");
    const emailInput = document.getElementById("customer-email");
    const groupInput = document.getElementById("customer-group");
    const customerIdInput = document.getElementById("customer-id");
    const submitButton = document.getElementById("customer-submit-button");
    const cancelButton = document.getElementById("cancel-customer-edit");
    const status = document.getElementById("customer-status");
    const list = document.getElementById("customers-list");
    const searchInput = document.getElementById("customer-search");
    const filterInput = document.getElementById("customer-filter");

    let customers = [];
    let csrfToken = "";

    async function getCsrfToken() {
        const response = await fetch("/api/csrf-token");

        if (!response.ok) {
            throw new Error("Unable to get security token.");
        }

        const data = await response.json();
        csrfToken = data.csrf_token;

        if (!csrfToken) {
            throw new Error("Security token is missing.");
        }
    }

    async function apiRequest(url, options = {}) {
        if (!csrfToken) {
            await getCsrfToken();
        }

        const response = await fetch(url, {
            ...options,
            headers: {
                ...(options.body ? { "Content-Type": "application/json" } : {}),
                ...(options.headers || {}),
                ...(options.method && options.method !== "GET"
                    ? { "X-CSRF-Token": csrfToken }
                    : {})
            }
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        return data;
    }

    async function loadCustomers() {
        try {
            list.textContent = "Loading customers...";

            const data = await apiRequest("/api/customers");
            customers = data.customers || [];

            renderCustomers();
        } catch (error) {
            list.textContent = error.message;
        }
    }

    function renderCustomers() {
        const search = searchInput.value.trim().toLowerCase();
        const selectedGroup = filterInput.value;

        const filtered = customers.filter(customer => {
            const matchesSearch =
                customer.name.toLowerCase().includes(search) ||
                customer.phone.includes(search) ||
                (customer.email || "").toLowerCase().includes(search);

            const matchesGroup =
                selectedGroup === "All" ||
                customer.group === selectedGroup;

            return matchesSearch && matchesGroup;
        });

        list.replaceChildren();

        if (!filtered.length) {
            list.textContent = "No customers found.";
            return;
        }

        filtered.forEach(customer => {
            const card = document.createElement("article");
            card.className = "customer-item";

            const heading = document.createElement("h3");
            heading.textContent = customer.name;

            const phone = document.createElement("p");
            phone.textContent = `Phone: ${customer.phone}`;

            const email = document.createElement("p");
            email.textContent = `Email: ${customer.email || "Not provided"}`;

            const group = document.createElement("p");
            group.textContent = `Group: ${customer.group}`;

            const actions = document.createElement("div");
            actions.className = "customer-actions";

            const editButton = document.createElement("button");
            editButton.type = "button";
            editButton.textContent = "Edit";
            editButton.addEventListener("click", () => editCustomer(customer));

            const deleteButton = document.createElement("button");
            deleteButton.type = "button";
            deleteButton.textContent = "Delete";
            deleteButton.addEventListener("click", () => deleteCustomer(customer.id));

            actions.append(editButton, deleteButton);
            card.append(heading, phone, email, group, actions);
            list.appendChild(card);
        });
    }

    function editCustomer(customer) {
        customerIdInput.value = customer.id;
        nameInput.value = customer.name;
        phoneInput.value = customer.phone;
        emailInput.value = customer.email || "";
        groupInput.value = customer.group;

        document.getElementById("customer-form-heading").textContent =
            "Edit Customer";

        submitButton.textContent = "Update Customer";
        cancelButton.hidden = false;

        form.scrollIntoView({ behavior: "smooth" });
    }

    function resetForm() {
        form.reset();
        customerIdInput.value = "";
        submitButton.textContent = "Add Customer";
        cancelButton.hidden = true;

        document.getElementById("customer-form-heading").textContent =
            "Add a Customer";
    }

    async function deleteCustomer(customerId) {
        if (!confirm("Are you sure you want to delete this customer?")) {
            return;
        }

        try {
            await apiRequest(`/api/customers/${encodeURIComponent(customerId)}`, {
                method: "DELETE"
            });

            status.textContent = "Customer deleted successfully.";
            await loadCustomers();
        } catch (error) {
            status.textContent = error.message;
        }
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();

        if (!form.reportValidity()) return;

        const customer = {
            name: nameInput.value.trim(),
            phone: phoneInput.value.trim(),
            email: emailInput.value.trim(),
            group: groupInput.value
        };

        const customerId = customerIdInput.value;
        const url = customerId
            ? `/api/customers/${encodeURIComponent(customerId)}`
            : "/api/customers";

        try {
            submitButton.disabled = true;

            await apiRequest(url, {
                method: customerId ? "PUT" : "POST",
                body: JSON.stringify(customer)
            });

            status.textContent = customerId
                ? "Customer updated successfully."
                : "Customer added successfully.";

            resetForm();
            await loadCustomers();
        } catch (error) {
            status.textContent = error.message;
        } finally {
            submitButton.disabled = false;
        }
    });

    cancelButton.addEventListener("click", resetForm);
    searchInput.addEventListener("input", renderCustomers);
    filterInput.addEventListener("change", renderCustomers);

    try {
        await getCsrfToken();
        await loadCustomers();
    } catch (error) {
        list.textContent = error.message;
    }
}

