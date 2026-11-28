
document.addEventListener("DOMContentLoaded", () => {

    const uploadZone = document.getElementById("uploadZone");
    const documentInput = document.getElementById("documentInput");

    const fileDetails = document.getElementById("fileDetails");
    const fileName = document.getElementById("fileName");
    const fileSize = document.getElementById("fileSize");

    const uploadBtn = document.getElementById("uploadBtn");
    const resetBtn = document.getElementById("resetBtn");
    const removeFileBtn = document.getElementById("removeFileBtn");

    const uploadStatus = document.getElementById("uploadStatus");
    const responseCard = document.getElementById("responseCard");
    const responseContent = document.getElementById("responseContent");

    const MAX_FILE_SIZE = 20 * 1024 * 1024;

    const ALLOWED_EXTENSIONS = ["pdf", "docx", "txt"];

    let selectedFile = null;

    function formatFileSize(bytes) {

        if (bytes < 1024) {
            return `${bytes} Bytes`;
        }

        if (bytes < 1024 * 1024) {
            return `${(bytes / 1024).toFixed(2)} KB`;
        }

        return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
    }

    function showStatus(message, type) {

        uploadStatus.textContent = message;

        uploadStatus.className = `upload-status visible ${type}`;
    }

    function hideStatus() {

        uploadStatus.textContent = "";
        uploadStatus.className = "upload-status";
    }

    function validateFile(file) {

        if (!file) {
            return "Please select a document.";
        }

        const extension = file.name.split(".").pop().toLowerCase();

        if (!ALLOWED_EXTENSIONS.includes(extension)) {
            return "Unsupported file format. Please upload PDF, DOCX, or TXT.";
        }

        if (file.size === 0) {
            return "The selected file is empty.";
        }

        if (file.size > MAX_FILE_SIZE) {
            return "File size exceeds the 20 MB limit.";
        }

        return null;
    }

    function selectFile(file) {

        const error = validateFile(file);

        if (error) {
            selectedFile = null;
            fileDetails.classList.remove("visible");
            uploadBtn.disabled = true;
            showStatus(error, "error");
            return;
        }

        selectedFile = file;

        fileName.textContent = file.name;
        fileSize.textContent = formatFileSize(file.size);

        fileDetails.classList.add("visible");

        uploadBtn.disabled = false;

        hideStatus();
        responseCard.classList.remove("visible");
    }

    function resetUpload() {

        selectedFile = null;

        documentInput.value = "";

        fileDetails.classList.remove("visible");

        uploadBtn.disabled = true;

        responseCard.classList.remove("visible");

        hideStatus();
    }

    // Open file selector
    uploadZone.addEventListener("click", () => {
        documentInput.click();
    });

    // File selection
    documentInput.addEventListener("change", (event) => {

        const file = event.target.files[0];

        if (file) {
            selectFile(file);
        }
    });

    // Drag over
    uploadZone.addEventListener("dragover", (event) => {

        event.preventDefault();

        uploadZone.classList.add("dragging");
    });

    // Drag leave
    uploadZone.addEventListener("dragleave", () => {

        uploadZone.classList.remove("dragging");
    });

    // Drop file
    uploadZone.addEventListener("drop", (event) => {

        event.preventDefault();

        uploadZone.classList.remove("dragging");

        const file = event.dataTransfer.files[0];

        if (file) {
            selectFile(file);
        }
    });

    // Remove selected file
    removeFileBtn.addEventListener("click", resetUpload);

    // Reset
    resetBtn.addEventListener("click", resetUpload);

    // Upload document
    uploadBtn.addEventListener("click", async () => {

        if (!selectedFile) {
            showStatus("Please select a document first.", "error");
            return;
        }

        uploadBtn.disabled = true;
        resetBtn.disabled = true;
        removeFileBtn.disabled = true;

        uploadBtn.textContent = "Uploading...";

        responseCard.classList.remove("visible");

        showStatus(
            "Uploading document to AgroDoctor AI. Please wait...",
            "loading"
        );

        try {

            const result =
                await window.AgroDoctorAPI.uploadKnowledgeDocument(
                    selectedFile
                );

            showStatus(
                "Document upload request completed successfully.",
                "success"
            );

            responseContent.textContent =
                typeof result === "string"
                    ? result
                    : JSON.stringify(result, null, 2);

            responseCard.classList.add("visible");

            selectedFile = null;
            documentInput.value = "";

            fileDetails.classList.remove("visible");

        } catch (error) {

            console.error("Document upload error:", error);

            showStatus(
                `Document upload failed: ${error.message}`,
                "error"
            );

        } finally {

            uploadBtn.disabled = true;
            resetBtn.disabled = false;
            removeFileBtn.disabled = false;

            uploadBtn.textContent = "Upload Document";
        }

    });

});
