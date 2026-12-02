
document.addEventListener("DOMContentLoaded", () => {

    // =========================================
    // DOM ELEMENTS
    // =========================================

    const uploadArea = document.getElementById("uploadArea");
    const fileInput = document.getElementById("plantImage");

    const imagePreview = document.getElementById("imagePreview");
    const imagePreviewWrapper = document.getElementById("imagePreviewWrapper");
    const boundingBoxLayer = document.getElementById("boundingBoxLayer");

    const fileInformation = document.getElementById("fileInformation");

    const predictBtn = document.getElementById("predictBtn");
    const resetBtn = document.getElementById("resetBtn");

    const statusBox = document.getElementById("detectionStatus");
    const resultContent = document.getElementById("resultContent");

    let selectedFile = null;
    let previewUrl = null;

    const MAX_FILE_SIZE = 10 * 1024 * 1024;


    // =========================================
    // STATUS HANDLING
    // =========================================

    function showStatus(message, type) {
        statusBox.textContent = message;
        statusBox.className = `status ${type}`;
    }

    function clearStatus() {
        statusBox.textContent = "";
        statusBox.className = "status";
    }


    // =========================================
    // ELEMENT CREATION
    // =========================================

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


    // =========================================
    // STATISTICS CARD
    // =========================================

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


    // =========================================
    // NORMALIZE BACKEND RESPONSE
    // =========================================

    function normalizeResponse(data) {

        if (typeof data === "string") {

            try {
                data = JSON.parse(data);
            } catch {
                throw new Error(
                    "The prediction response is not valid JSON."
                );
            }
        }

        // Support APIs that wrap results inside a data property.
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


    // =========================================
    // CONFIDENCE FORMATTING
    // =========================================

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


    // =========================================
    // DRAW BOUNDING BOXES
    // =========================================

    function drawBoundingBoxes(detections) {

        // Remove previous bounding boxes.
        boundingBoxLayer.replaceChildren();

        const imageWidth = imagePreview.naturalWidth;
        const imageHeight = imagePreview.naturalHeight;

        if (!imageWidth || !imageHeight) {
            console.warn("Image dimensions are not available.");
            return;
        }

        const containerWidth = imagePreview.clientWidth;
        const containerHeight = imagePreview.clientHeight;

        // Calculate the scaling factor for object-fit: contain.
        const scale = Math.min(
            containerWidth / imageWidth,
            containerHeight / imageHeight
        );

        const renderedWidth = imageWidth * scale;
        const renderedHeight = imageHeight * scale;

        // Calculate empty space around the displayed image.
        const offsetX = (containerWidth - renderedWidth) / 2;
        const offsetY = (containerHeight - renderedHeight) / 2;

        detections.forEach((detection) => {

            if (
                !Array.isArray(detection.bbox) ||
                detection.bbox.length !== 4
            ) {
                console.warn("Invalid bounding box:", detection);
                return;
            }

            const [x1, y1, x2, y2] = detection.bbox.map(Number);

            if (![x1, y1, x2, y2].every(Number.isFinite)) {
                return;
            }

            // Convert original image coordinates into displayed coordinates.
            const left = offsetX + x1 * scale;
            const top = offsetY + y1 * scale;

            const width = (x2 - x1) * scale;
            const height = (y2 - y1) * scale;

            if (width <= 0 || height <= 0) {
                return;
            }

            const box = createElement("div", "detection-box");

            box.style.left = `${left}px`;
            box.style.top = `${top}px`;
            box.style.width = `${width}px`;
            box.style.height = `${height}px`;

            // Disease name and confidence label.
            const confidence = formatConfidence(
                detection.confidence
            );

            const label = createElement(
                "span",
                "detection-box-label"
            );

            label.textContent =
                `${detection.disease || "Unknown"} ${
                    confidence !== null
                        ? confidence.toFixed(1) + "%"
                        : ""
                }`;

            box.appendChild(label);

            boundingBoxLayer.appendChild(box);
        });
    }


    // =========================================
    // DISPLAY PREDICTION RESULT
    // =========================================

    function showResult(rawData) {

        resultContent.replaceChildren();

        const data = normalizeResponse(rawData);
        const detections = data.detections;

        // Draw bounding boxes on uploaded image.
        drawBoundingBoxes(detections);

        // No disease detected.
        if (detections.length === 0) {

            const empty = createElement(
                "div",
                "prediction-empty"
            );

            empty.append(
                createElement(
                    "div",
                    "prediction-empty-icon",
                    "🌿"
                ),

                createElement(
                    "h3",
                    "",
                    "No disease detected"
                ),

                createElement(
                    "p",
                    "",
                    "The model did not identify any disease regions in this image. This does not guarantee that the plant is disease-free."
                )
            );

            resultContent.appendChild(empty);

            return;
        }


        // =====================================
        // GROUP DETECTIONS BY DISEASE
        // =====================================

        const diseaseGroups = new Map();

        detections.forEach((detection) => {

            const disease = detection.disease || "Unknown disease";

            if (!diseaseGroups.has(disease)) {
                diseaseGroups.set(disease, []);
            }

            diseaseGroups.get(disease).push(detection);
        });


        // =====================================
        // CONFIDENCE STATISTICS
        // =====================================

        const validConfidences = detections
            .map(d => formatConfidence(d.confidence))
            .filter(value => value !== null);

        const highestConfidence = validConfidences.length
            ? Math.max(...validConfidences)
            : null;


        // =====================================
        // REPORT HEADER
        // =====================================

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


        // =====================================
        // OVERALL STATISTICS
        // =====================================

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


        // =====================================
        // DISEASE DETAILS
        // =====================================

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


            // Confidence section.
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

                fill.style.width = percentage !== null
                    ? `${percentage}%`
                    : "0%";

                track.appendChild(fill);

                regionItem.append(regionHeader, track);

                confidenceSection.appendChild(regionItem);
            });


            diseaseCard.appendChild(confidenceSection);

            diseaseSection.appendChild(diseaseCard);
        });


        resultContent.appendChild(diseaseSection);


        // =====================================
        // FILENAME
        // =====================================

        if (data.filename) {

            resultContent.appendChild(
                createElement(
                    "p",
                    "prediction-filename",
                    `Analyzed image: ${data.filename}`
                )
            );
        }


        // =====================================
        // DISCLAIMER
        // =====================================

        const note = createElement(
            "div",
            "prediction-disclaimer"
        );

        note.append(

            createElement(
                "strong",
                "",
                "Important: "
            ),

            document.createTextNode(
                "These are AI model predictions, not confirmed laboratory diagnoses. Confidence scores indicate model confidence in its detections, not disease severity."
            )
        );

        resultContent.appendChild(note);
    }


    // =========================================
    // SELECT IMAGE
    // =========================================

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

        // Revoke previous preview URL.
        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
        }

        previewUrl = URL.createObjectURL(file);

        // Display selected image.
        imagePreviewWrapper.style.display = "block";

        imagePreview.src = previewUrl;
        imagePreview.style.display = "block";

        // Clear old bounding boxes.
        boundingBoxLayer.replaceChildren();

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


    // =========================================
    // UPLOAD AREA EVENTS
    // =========================================

    uploadArea.addEventListener("click", () => {
        fileInput.click();
    });


    fileInput.addEventListener("change", (event) => {
        selectFile(event.target.files[0]);
    });


    // Drag over.
    uploadArea.addEventListener("dragover", (event) => {

        event.preventDefault();

        uploadArea.classList.add("dragover");
    });


    // Drag leave.
    uploadArea.addEventListener("dragleave", () => {

        uploadArea.classList.remove("dragover");
    });


    // Drop image.
    uploadArea.addEventListener("drop", (event) => {

        event.preventDefault();

        uploadArea.classList.remove("dragover");

        const file = event.dataTransfer.files[0];

        selectFile(file);
    });


    // =========================================
    // PREDICT DISEASE
    // =========================================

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

            showStatus(
                error.message,
                "error"
            );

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


    // =========================================
    // RESET
    // =========================================

    resetBtn.addEventListener("click", () => {

        selectedFile = null;

        fileInput.value = "";

        if (previewUrl) {

            URL.revokeObjectURL(previewUrl);

            previewUrl = null;
        }

        imagePreview.removeAttribute("src");
        imagePreview.style.display = "none";

        imagePreviewWrapper.style.display = "none";

        boundingBoxLayer.replaceChildren();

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
