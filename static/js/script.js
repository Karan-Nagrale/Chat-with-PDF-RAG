// DOM Elements
const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");

const chatMessages = document.getElementById("chatMessages");
const welcomeScreen = document.getElementById("welcomeScreen");

const fileInput = document.getElementById("fileInput");
const uploadStatus = document.getElementById("uploadStatus");

const documentList = document.getElementById("documentList");
const modelSelect = document.getElementById("modelSelect");

const newChatBtn = document.getElementById("newChatBtn");


// Load available models
async function loadModels() {

    try {

        const response = await fetch("/api/models");
        const data = await response.json();

        modelSelect.innerHTML = "";

        if (!response.ok || !data.models || data.models.length === 0) {

            modelSelect.innerHTML =
                '<option value="">No models available</option>';

            return;
        }

        data.models.forEach(model => {

            const option = document.createElement("option");

            option.value = model;
            option.textContent = model;

            modelSelect.appendChild(option);

        });

        if (data.default && data.models.includes(data.default)) {
            modelSelect.value = data.default;
        }

    } catch (error) {

        console.error("Model loading error:", error);

        modelSelect.innerHTML =
            '<option value="">Unable to load models</option>';
    }
}


// Load uploaded documents
async function loadDocuments() {

    try {

        const response = await fetch("/api/documents");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load documents.");
        }

        documentList.innerHTML = "";

        if (!data.documents || data.documents.length === 0) {

            documentList.innerHTML =
                '<p class="empty-documents">No documents uploaded yet.</p>';

            return;
        }

        data.documents.forEach(document => {

            const item = document.createElement("div");
            item.className = "document-item";

            const icon = document.createElement("i");
            icon.className = "fa-solid fa-file-pdf";

            const name = document.createElement("span");
            name.className = "document-name";
            name.textContent = document.filename || "Unknown document";
            name.title = name.textContent;

            item.appendChild(icon);
            item.appendChild(name);

            documentList.appendChild(item);

        });

    } catch (error) {

        console.error("Document loading error:", error);
    }
}


// Add a message to chat
function addMessage(role, text, sources = []) {

    if (welcomeScreen) {
        welcomeScreen.remove();
    }

    const message = document.createElement("div");

    message.className =
        role === "user"
            ? "message user-message"
            : "message ai-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";

    const icon = document.createElement("i");

    icon.className =
        role === "user"
            ? "fa-solid fa-user"
            : "fa-solid fa-robot";

    avatar.appendChild(icon);

    const content = document.createElement("div");
    content.className = "message-content";

    const heading = document.createElement("h4");

    heading.textContent =
        role === "user" ? "You" : "AI Assistant";

    const messageText = document.createElement("div");
    messageText.className = "message-text";
    messageText.textContent = text;

    content.appendChild(heading);
    content.appendChild(messageText);

    // Display source information
    if (sources && sources.length > 0) {

        const sourceContainer = document.createElement("div");
        sourceContainer.className = "sources";

        const sourceHeading = document.createElement("h4");
        sourceHeading.textContent = "Sources";

        sourceContainer.appendChild(sourceHeading);

        sources.forEach(source => {

            const sourceItem = document.createElement("span");
            sourceItem.className = "source-item";

            const filename = source.filename || source.document_id || "Document";
            const page = source.page ? ` · Page ${source.page}` : "";

            sourceItem.textContent = `${filename}${page}`;

            sourceContainer.appendChild(sourceItem);

        });

        content.appendChild(sourceContainer);
    }

    message.appendChild(avatar);
    message.appendChild(content);

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Display loading animation
function showLoading() {

    const loadingMessage = document.createElement("div");

    loadingMessage.className = "message ai-message";
    loadingMessage.id = "loadingMessage";

    loadingMessage.innerHTML = `
        <div class="message-avatar">
            <i class="fa-solid fa-robot"></i>
        </div>

        <div class="message-content">
            <h4>AI Assistant</h4>

            <div class="loading">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;

    chatMessages.appendChild(loadingMessage);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Remove loading animation
function removeLoading() {

    const loadingMessage =
        document.getElementById("loadingMessage");

    if (loadingMessage) {
        loadingMessage.remove();
    }
}


// Send question to Flask backend
chatForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const question = questionInput.value.trim();

    if (!question) {
        return;
    }

    const selectedModel = modelSelect.value;

    addMessage("user", question);

    questionInput.value = "";
    sendBtn.disabled = true;

    showLoading();

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                question: question,
                model: selectedModel

            })

        });

        const data = await response.json();

        removeLoading();

        if (!response.ok) {

            throw new Error(
                data.error || "Something went wrong."
            );
        }

        addMessage(
            "ai",
            data.answer,
            data.sources || []
        );

    } catch (error) {

        removeLoading();

        addMessage(
            "ai",
            error.message
        );

        const lastMessage =
            chatMessages.lastElementChild;

        const errorText =
            lastMessage.querySelector(".message-text");

        if (errorText) {
            errorText.classList.add("error");
        }

    } finally {

        sendBtn.disabled = false;
        questionInput.focus();

    }

});


// Upload document
fileInput.addEventListener("change", async function () {

    const file = fileInput.files[0];

    if (!file) {
        return;
    }

    const allowedExtensions = [".pdf", ".txt", ".md"];

    const extension =
        "." + file.name.split(".").pop().toLowerCase();

    if (!allowedExtensions.includes(extension)) {

        showUploadStatus(
            "Please upload a PDF, TXT, or Markdown file.",
            "error"
        );

        fileInput.value = "";
        return;
    }

    if (file.size > 25 * 1024 * 1024) {

        showUploadStatus(
            "File size must be less than 25 MB.",
            "error"
        );

        fileInput.value = "";
        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    showUploadStatus(
        "Uploading and processing your document...",
        "loading"
    );

    try {

        const response = await fetch("/upload", {

            method: "POST",

            body: formData

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Document upload failed."
            );
        }

        showUploadStatus(
            `${data.filename} uploaded successfully! ${data.chunks} chunks created.`,
            "success"
        );

        await loadDocuments();

    } catch (error) {

        showUploadStatus(
            error.message,
            "error"
        );

    } finally {

        fileInput.value = "";

    }

});


// Upload status message
function showUploadStatus(message, type) {

    uploadStatus.textContent = message;

    uploadStatus.className = "upload-status " + type;

}


// New Chat button
newChatBtn.addEventListener("click", function () {

    chatMessages.innerHTML = `
        <div class="welcome-screen" id="welcomeScreen">

            <div class="welcome-icon">
                <i class="fa-solid fa-file-circle-question"></i>
            </div>

            <h1>Chat with your documents</h1>

            <p>
                Upload a document and ask anything about its content.
                Your AI assistant will find relevant information and answer your questions.
            </p>

        </div>
    `;

    uploadStatus.textContent = "";
    questionInput.value = "";

});


// Initialize application
document.addEventListener("DOMContentLoaded", function () {

    loadModels();

    loadDocuments();

});