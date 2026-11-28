
const API_BASE_URL = "http://127.0.0.1:8000";

async function handleResponse(response) {
    const contentType = response.headers.get("content-type") || "";

    let data;

    if (contentType.includes("application/json")) {
        data = await response.json();
    } else {
        data = await response.text();
    }

    if (!response.ok) {
        let message = `Request failed: ${response.status}`;

        if (typeof data === "object" && data !== null) {
            message = data.detail || data.message || JSON.stringify(data);
        } else if (data) {
            message = data;
        }

        throw new Error(message);
    }

    return data;
}

async function apiGet(endpoint) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`);
    return handleResponse(response);
}

async function apiPost(endpoint, body) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(body)
    });

    return handleResponse(response);
}

async function apiUpload(endpoint, formData) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: "POST",
        body: formData
    });

    return handleResponse(response);
}

// 1. Disease prediction
async function predictDisease(file) {
    const formData = new FormData();
    formData.append("file", file);

    return apiUpload("/api/prediction/predict", formData);
}

// 2. RAG chat
async function askAgroDoctor(question, sessionId) {
    return apiPost("/api/chat/ask", {
        question,
        session_id: sessionId
    });
}

// 3. Database health
async function getDatabaseHealth() {
    return apiGet("/api/database/health");
}

// 4. Save diagnosis
async function saveDiagnosis(diagnosis) {
    return apiPost("/api/diagnoses/", diagnosis);
}

// 5. Analyze plant and diagnosis workflow
async function analyzePlant(file, details) {
    const formData = new FormData();

    formData.append("file", file);
    formData.append("user_id", details.user_id);
    formData.append("username", details.username);
    formData.append("plant_name", details.plant_name);
    formData.append("session_id", details.session_id);

    return apiUpload("/api/diagnoses/analyze", formData);
}

// 6. Diagnosis history
async function getDiagnosisHistory(userId) {
    const params = new URLSearchParams({
        user_id: userId
    });

    return apiGet(`/api/diagnoses/history?${params.toString()}`);
}

// 7. Knowledge document upload
async function uploadKnowledgeDocument(file) {
    const formData = new FormData();
    formData.append("file", file);

    return apiUpload("/api/documents/upload", formData);
}

// Expose functions to browser pages
window.AgroDoctorAPI = {
    predictDisease,
    askAgroDoctor,
    getDatabaseHealth,
    saveDiagnosis,
    analyzePlant,
    getDiagnosisHistory,
    uploadKnowledgeDocument
};
