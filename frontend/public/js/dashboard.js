
document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("healthCheckBtn");
    const status = document.getElementById("healthStatus");
    const responseBox = document.getElementById("healthResponse");

    button.addEventListener("click", async () => {
        button.disabled = true;
        button.textContent = "Checking...";
        status.textContent = "Connecting to backend...";
        responseBox.style.display = "none";

        try {
            const result = await window.AgroDoctorAPI.getDatabaseHealth();

            status.textContent = "Health check completed";
            status.style.color = "#176b45";

            responseBox.style.display = "block";
            responseBox.textContent = JSON.stringify(result, null, 2);

        } catch (error) {
            status.textContent = "Health check failed";
            status.style.color = "#dc4c4c";

            responseBox.style.display = "block";
            responseBox.textContent = error.message;
        } finally {
            button.disabled = false;
            button.textContent = "Check Database Health";
        }
    });
});
