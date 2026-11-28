
document.addEventListener("DOMContentLoaded", () => {
    const uploadArea = document.getElementById("uploadArea");
    const fileInput = document.getElementById("plantImage");
    const imagePreview = document.getElementById("imagePreview");
    const fileInformation = document.getElementById("fileInformation");

    const predictBtn = document.getElementById("predictBtn");
    const resetBtn = document.getElementById("resetBtn");

    const statusBox = document.getElementById("detectionStatus");
    const resultContent = document.getElementById("resultContent");

    let selectedFile = null;
    let previewUrl = null;

    const MAX_FILE_SIZE = 10 * 1024 * 1024;

    function showStatus(message, type) {
        statusBox.textContent = message;
        statusBox.className = `status ${type}`;
    }

    function clearStatus() {
        statusBox.textContent = "";
        statusBox.className = "status";
    }

    function createElement(tag, className, text) {
        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;
    }

    function createStatCard(label, value, color) {
        const card = createElement("div", "prediction-stat-card");

        const heading = createElement(
            "div",
            "prediction-stat-label",
            label
        );

        const number = createElement(
            "div",
            "prediction-stat-value",
            value
        );

        if (color) {
            number.style.color = color;
        }

        card.append(heading, number);

        return card;
    }

    function normalizeResponse(data) {
        if (typeof data === "string") {
            try {
                data = JSON.parse(data);
            } catch {
                throw new Error("The prediction response is not valid JSON.");
            }
        }

        // Support APIs that wrap their result inside a data property.
        if (
            data &&
            typeof data === "object" &&
            !Array.isArray(data) &&
            !Array.isArray(data.detections) &&
            data.data
        ) {
            data = data.data;
        }

        if (!data || !Array.isArray(data.detections)) {
            throw new Error(
                "The backend response does not contain a valid detections array."
            );
        }

        return data;
    }

    function formatConfidence(value) {
        const confidence = Number(value);

        if (!Number.isFinite(confidence)) {
            return null;
        }

        const percentage = confidence <= 1
            ? confidence * 100
            : confidence;

        return Math.min(100, Math.max(0, percentage));
    }

    function showResult(rawData) {
        resultContent.replaceChildren();

        const data = normalizeResponse(rawData);
        const detections = data.detections;

        if (detections.length === 0) {
            const empty = createElement(
                "div",
                "prediction-empty"
            );

            empty.append(
                createElement("div", "prediction-empty-icon", "🌿"),
                createElement("h3", "", "No disease detected"),
                createElement(
                    "p",
                    "",
                    "The model did not identify any disease regions in this image. This does not guarantee that the plant is disease-free."
                )
            );

            resultContent.appendChild(empty);
            return;
        }

        // Group detections by disease name.
        const diseaseGroups = new Map();

        detections.forEach((detection) => {
            const disease = detection.disease || "Unknown disease";

            if (!diseaseGroups.has(disease)) {
                diseaseGroups.set(disease, []);
            }

            diseaseGroups.get(disease).push(detection);
        });

        const validConfidences = detections
            .map(d => formatConfidence(d.confidence))
            .filter(value => value !== null);

        const highestConfidence = validConfidences.length
            ? Math.max(...validConfidences)
            : null;

        // Header
        const header = createElement(
            "div",
            "prediction-report-header"
        );

        const titleArea = createElement("div");

        titleArea.append(
            createElement(
                "div",
                "prediction-eyebrow",
                "AI ANALYSIS REPORT"
            ),
            createElement(
                "h2",
                "prediction-report-title",
                "Plant Disease Analysis"
            ),
            createElement(
                "p",
                "prediction-report-subtitle",
                "Your uploaded image has been analyzed successfully."
            )
        );

        const completed = createElement(
            "span",
            "prediction-completed",
            "✓ Analysis complete"
        );

        header.append(titleArea, completed);

        resultContent.appendChild(header);

        // Overall statistics
        const stats = createElement(
            "div",
            "prediction-stats"
        );

        stats.append(
            createStatCard(
                "Detected diseases",
                diseaseGroups.size
            ),
            createStatCard(
                "Detected regions",
                detections.length
            ),
            createStatCard(
                "Highest confidence",
                highestConfidence !== null
                    ? `${highestConfidence.toFixed(2)}%`
                    : "N/A",
                "#16a34a"
            )
        );

        resultContent.appendChild(stats);

        // Disease details
        const diseaseSection = createElement(
            "div",
            "prediction-disease-section"
        );

        diseaseSection.appendChild(
            createElement(
                "h3",
                "prediction-section-title",
                "Detection Details"
            )
        );

        diseaseGroups.forEach((regions, diseaseName) => {
            const diseaseCard = createElement(
                "div",
                "prediction-disease-card"
            );

            const diseaseHeader = createElement(
                "div",
                "prediction-disease-header"
            );

            const diseaseInfo = createElement("div");

            diseaseInfo.append(
                createElement(
                    "span",
                    "prediction-disease-label",
                    "IDENTIFIED DISEASE"
                ),
                createElement(
                    "h3",
                    "prediction-disease-name",
                    diseaseName
                ),
                createElement(
                    "p",
                    "prediction-region-count",
                    `${regions.length} detected region${regions.length === 1 ? "" : "s"}`
                )
            );

            diseaseHeader.appendChild(diseaseInfo);
            diseaseCard.appendChild(diseaseHeader);

            const confidenceSection = createElement(
                "div",
                "prediction-confidence-section"
            );

            confidenceSection.appendChild(
                createElement(
                    "h4",
                    "prediction-confidence-title",
                    "Detection confidence"
                )
            );

            regions.forEach((region, index) => {
                const percentage = formatConfidence(
                    region.confidence
                );

                const regionItem = createElement(
                    "div",
                    "prediction-region"
                );

                const regionHeader = createElement(
                    "div",
                    "prediction-region-header"
                );

                regionHeader.append(
                    createElement(
                        "span",
                        "",
                        `Region ${index + 1}`
                    ),
                    createElement(
                        "strong",
                        "",
                        percentage !== null
                            ? `${percentage.toFixed(2)}%`
                            : "Unavailable"
                    )
                );

                const track = createElement(
                    "div",
                    "prediction-progress-track"
                );

                const fill = createElement(
                    "div",
                    "prediction-progress-fill"
                );

                if (percentage !== null) {
                    fill.style.width = `${percentage}%`;
                } else {
                    fill.style.width = "0%";
                }

                track.appendChild(fill);
                regionItem.append(regionHeader, track);
                confidenceSection.appendChild(regionItem);
            });

            diseaseCard.appendChild(confidenceSection);
            diseaseSection.appendChild(diseaseCard);
        });

        resultContent.appendChild(diseaseSection);

        // Filename
        if (data.filename) {
            resultContent.appendChild(
                createElement(
                    "p",
                    "prediction-filename",
                    `Analyzed image: ${data.filename}`
                )
            );
        }

        // Safety and interpretation note
        const note = createElement(
            "div",
            "prediction-disclaimer"
        );

        note.append(
            createElement("strong", "", "Important: "),
            document.createTextNode(
                "These are AI model predictions, not confirmed laboratory diagnoses. Confidence scores indicate model confidence in its detections, not disease severity."
            )
        );

        resultContent.appendChild(note);
    }

    function selectFile(file) {
        clearStatus();

        if (!file) return;

        const allowedTypes = [
            "image/jpeg",
            "image/png",
            "image/webp"
        ];

        if (!allowedTypes.includes(file.type)) {
            showStatus(
                "Please select a JPG, JPEG, PNG or WEBP image.",
                "error"
            );
            return;
        }

        if (file.size > MAX_FILE_SIZE) {
            showStatus(
                "Image size must be below 10 MB.",
                "error"
            );
            return;
        }

        selectedFile = file;

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
        }

        previewUrl = URL.createObjectURL(file);

        imagePreview.src = previewUrl;
        imagePreview.style.display = "block";

        fileInformation.textContent =
            `${file.name} · ${(file.size / (1024 * 1024)).toFixed(2)} MB`;

        predictBtn.disabled = false;

        resultContent.replaceChildren(
            createElement(
                "div",
                "result-placeholder",
                "Image selected successfully. Click Detect Disease to analyze it."
            )
        );
    }

    uploadArea.addEventListener("click", () => {
        fileInput.click();
    });

    fileInput.addEventListener("change", (event) => {
        selectFile(event.target.files[0]);
    });

    uploadArea.addEventListener("dragover", (event) => {
        event.preventDefault();
        uploadArea.classList.add("dragover");
    });

    uploadArea.addEventListener("dragleave", () => {
        uploadArea.classList.remove("dragover");
    });

    uploadArea.addEventListener("drop", (event) => {
        event.preventDefault();
        uploadArea.classList.remove("dragover");

        selectFile(event.dataTransfer.files[0]);
    });

    predictBtn.addEventListener("click", async () => {
        if (!selectedFile) {
            showStatus(
                "Please select an image first.",
                "error"
            );
            return;
        }

        predictBtn.disabled = true;
        predictBtn.textContent = "Analyzing...";

        showStatus(
            "Analyzing your plant image...",
            "loading"
        );

        resultContent.textContent =
            "Analyzing image. Please wait...";

        try {
            const result = await window.AgroDoctorAPI.predictDisease(
                selectedFile
            );

            showResult(result);

            showStatus(
                "Plant image analysis completed.",
                "success"
            );

        } catch (error) {
            showStatus(error.message, "error");

            resultContent.replaceChildren(
                createElement(
                    "div",
                    "prediction-error",
                    `Unable to analyze the image: ${error.message}`
                )
            );

            console.error(
                "Disease prediction error:",
                error
            );

        } finally {
            predictBtn.disabled = false;
            predictBtn.textContent = "Detect Disease";
        }
    });

    resetBtn.addEventListener("click", () => {
        selectedFile = null;
        fileInput.value = "";

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = null;
        }

        imagePreview.removeAttribute("src");
        imagePreview.style.display = "none";

        fileInformation.textContent = "";

        predictBtn.disabled = true;
        predictBtn.textContent = "Detect Disease";

        clearStatus();

        resultContent.replaceChildren(
            createElement(
                "div",
                "result-placeholder",
                "Your prediction results will appear here after analysis."
            )
        );
    });
});
