
document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chatForm");
    const questionInput = document.getElementById("questionInput");
    const sendBtn = document.getElementById("sendBtn");
    const newChatBtn = document.getElementById("newChatBtn");

    const chatMessages = document.getElementById("chatMessages");
    const chatStatus = document.getElementById("chatStatus");
    const sourcesContainer = document.getElementById("sourcesContainer");

    let sessionId = createSessionId();
    let isSending = false;

    function createSessionId() {
        if (window.crypto && typeof window.crypto.randomUUID === "function") {
            return window.crypto.randomUUID();
        }

        return `session-${Date.now()}-${Math.random().toString(36).slice(2)}`;
    }

    function showStatus(message, type) {
        chatStatus.textContent = message;
        chatStatus.className = `status ${type}`;
    }

    function clearStatus() {
        chatStatus.textContent = "";
        chatStatus.className = "status";
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function addMessage(role, content, label) {
        const message = document.createElement("div");
        message.className = `message ${role}`;

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = role === "user" ? "👤" : "🌿";

        const wrapper = document.createElement("div");

        const messageContent = document.createElement("div");
        messageContent.className = "message-content";
        messageContent.textContent = content;

        const time = document.createElement("div");
        time.className = "message-time";
        time.textContent = label || new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit"
        });

        wrapper.append(messageContent, time);
        message.append(avatar, wrapper);

        chatMessages.appendChild(message);
        scrollToBottom();

        return message;
    }

    function showSources(sources) {
        sourcesContainer.replaceChildren();

        if (!Array.isArray(sources) || sources.length === 0) {
            const empty = document.createElement("div");
            empty.className = "empty-state";
            empty.textContent = "No source documents were returned for this answer.";
            sourcesContainer.appendChild(empty);
            return;
        }

        sources.forEach((source, index) => {
            const item = document.createElement("div");
            item.className = "source-item";

            const filename = document.createElement("div");
            filename.className = "source-name";
            filename.textContent = source.filename || `Source ${index + 1}`;

            const details = document.createElement("div");
            details.className = "source-detail";

            const chunk = Number.isInteger(source.chunk_index)
                ? source.chunk_index
                : "Not provided";

            const score = typeof source.score === "number"
                ? source.score.toFixed(4)
                : "Not provided";

            details.textContent = `Chunk: ${chunk} · Score: ${score}`;

            item.append(filename, details);
            sourcesContainer.appendChild(item);
        });
    }

    async function sendQuestion(question) {
        if (isSending) return;

        const cleanedQuestion = question.trim();

        if (!cleanedQuestion) {
            showStatus("Please enter a question.", "error");
            return;
        }

        if (cleanedQuestion.length > 2000) {
            showStatus("Your question must be 2000 characters or fewer.", "error");
            return;
        }

        isSending = true;
        sendBtn.disabled = true;
        questionInput.disabled = true;
        sendBtn.textContent = "Sending...";

        clearStatus();

        addMessage("user", cleanedQuestion);

        const loadingMessage = addMessage(
            "assistant",
            "Thinking... Searching the knowledge base."
        );

        sourcesContainer.replaceChildren();

        const loadingSource = document.createElement("div");
        loadingSource.className = "empty-state";
        loadingSource.textContent = "Retrieving relevant documents...";
        sourcesContainer.appendChild(loadingSource);

        try {
            const response = await window.AgroDoctorAPI.askAgroDoctor(
                cleanedQuestion,
                sessionId
            );

            loadingMessage.remove();

            if (!response || typeof response.answer !== "string") {
                throw new Error("The backend response does not contain a valid answer.");
            }

            addMessage("assistant", response.answer);
            showSources(response.sources);

        } catch (error) {
            loadingMessage.remove();

            addMessage(
                "assistant",
                `Sorry, I couldn't process your question. ${error.message}`
            );

            showSources([]);

            showStatus(error.message, "error");

            console.error("AI Assistant error:", error);

        } finally {
            isSending = false;
            sendBtn.disabled = false;
            questionInput.disabled = false;
            sendBtn.textContent = "Send ➤";
            questionInput.focus();
        }
    }

    chatForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const question = questionInput.value;
        questionInput.value = "";

        await sendQuestion(question);
    });

    questionInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            chatForm.requestSubmit();
        }
    });

    newChatBtn.addEventListener("click", () => {
        if (isSending) return;

        sessionId = createSessionId();

        chatMessages.replaceChildren();

        addMessage(
            "assistant",
            "Hello! I'm your AgroDoctor AI assistant. What agricultural question can I help you with?",
            "New conversation"
        );

        sourcesContainer.replaceChildren();

        const empty = document.createElement("div");
        empty.className = "empty-state";
        empty.textContent = "Sources will appear after your first question.";

        sourcesContainer.appendChild(empty);

        clearStatus();
        questionInput.value = "";
        questionInput.focus();
    });

    document.querySelectorAll(".suggestion").forEach((button) => {
        button.addEventListener("click", () => {
            if (isSending) return;

            const question = button.dataset.question;

            if (question) {
                questionInput.value = question;
                chatForm.requestSubmit();
            }
        });
    });
});
