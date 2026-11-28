
document.addEventListener("DOMContentLoaded", () => {

    const userIdInput = document.getElementById("userIdInput");
    const loadButton = document.getElementById("loadHistoryBtn");

    const historyList = document.getElementById("historyList");
    const historyMessage = document.getElementById("historyMessage");

    const totalDiagnoses = document.getElementById("totalDiagnoses");
    const totalPlants = document.getElementById("totalPlants");

    function showMessage(message, type) {
        historyMessage.textContent = message;
        historyMessage.className = `history-message visible ${type}`;
    }

    function hideMessage() {
        historyMessage.textContent = "";
        historyMessage.className = "history-message";
    }

    function resetSummary() {
        totalDiagnoses.textContent = "0";
        totalPlants.textContent = "0";
    }

    function formatDate(dateString) {
        if (!dateString) {
            return "Date unavailable";
        }

        const date = new Date(dateString);

        if (Number.isNaN(date.getTime())) {
            return "Invalid date";
        }

        return date.toLocaleString(undefined, {
            year: "numeric",
            month: "short",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    function createDetail(label, value) {
        const container = document.createElement("div");
        container.className = "detail-item";

        const heading = document.createElement("label");
        heading.textContent = label;

        const content = document.createElement("p");
        content.textContent = value || "Not available";

        container.append(heading, content);

        return container;
    }

    function createDiagnosisCard(diagnosis) {

        const card = document.createElement("article");
        card.className = "diagnosis-card";

        const header = document.createElement("div");
        header.className = "diagnosis-header";

        const titleContainer = document.createElement("div");

        const title = document.createElement("h3");
        title.textContent = diagnosis.disease_name || "Unknown diagnosis";

        const date = document.createElement("p");
        date.className = "diagnosis-date";
        date.textContent = formatDate(diagnosis.created_at);

        titleContainer.append(title, date);
        header.append(titleContainer);

        const details = document.createElement("div");
        details.className = "diagnosis-details";

        details.append(
            createDetail("Plant", diagnosis.plant_name),
            createDetail("Username", diagnosis.username),
            createDetail(
                "Prescribed Treatment",
                diagnosis.prescribed_medication
            ),
            createDetail("Diagnosis ID", String(diagnosis.id ?? ""))
        );

        card.append(header, details);

        return card;
    }

    function displayHistory(records) {

        historyList.replaceChildren();

        if (!Array.isArray(records)) {
            throw new Error("Unexpected history response from backend.");
        }

        totalDiagnoses.textContent = records.length;

        const uniquePlants = new Set(
            records
                .map(record => record.plant_name)
                .filter(Boolean)
                .map(name => name.toLowerCase())
        );

        totalPlants.textContent = uniquePlants.size;

        if (records.length === 0) {
            showMessage(
                "No diagnosis records were found for this user.",
                "empty"
            );
            return;
        }

        hideMessage();

        records.forEach(record => {
            historyList.appendChild(createDiagnosisCard(record));
        });
    }

    async function loadHistory() {

        const userId = userIdInput.value.trim();

        if (!userId) {
            showMessage("Please enter your user ID.", "error");
            return;
        }

        loadButton.disabled = true;
        loadButton.textContent = "Loading...";

        historyList.replaceChildren();
        resetSummary();

        showMessage("Retrieving your diagnosis records...", "loading");

        try {

            const records =
                await window.AgroDoctorAPI.getDiagnosisHistory(userId);

            displayHistory(records);

        } catch (error) {

            console.error("Diagnosis history error:", error);

            showMessage(
                `Unable to load diagnosis history: ${error.message}`,
                "error"
            );

        } finally {

            loadButton.disabled = false;
            loadButton.textContent = "Load History";

        }
    }

    loadButton.addEventListener("click", loadHistory);

    userIdInput.addEventListener("keydown", event => {
        if (event.key === "Enter") {
            loadHistory();
        }
    });

});
