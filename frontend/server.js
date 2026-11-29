``
const express = require("express");
const path = require("path");
const http = require("http");
const https = require("https");

const app = express();

const PORT = process.env.PORT || 3000;
const BACKEND_URL = process.env.BACKEND_URL || "http://127.0.0.1:8000";;

const FRONTEND_DIR = __dirname;
const PUBLIC_DIR = path.join(FRONTEND_DIR, "public");
const VIEWS_DIR = path.join(FRONTEND_DIR, "views");

const backend = new URL(BACKEND_URL);
const proxyTransport = backend.protocol === "https:" ? https : http;

// API reverse proxy
app.use("/api", (req, res) => {
    const proxyRequest = proxyTransport.request(
        {
            hostname: backend.hostname,
            port: backend.port || (backend.protocol === "https:" ? 443 : 80),
            path: req.originalUrl,
            method: req.method,
            headers: {
                ...req.headers,
                host: backend.host
            }
        },
        (proxyResponse) => {
            res.writeHead(
                proxyResponse.statusCode || 502,
                proxyResponse.headers
            );

            proxyResponse.pipe(res);
        }
    );

    proxyRequest.on("error", (error) => {
        console.error("Backend proxy error:", error.message);

        if (!res.headersSent) {
            res.status(502).json({
                detail: "Backend service is currently unavailable."
            });
        } else {
            res.end();
        }
    });

    req.pipe(proxyRequest);
});

// Serve frontend assets
app.use(express.static(PUBLIC_DIR));

// Page routes
const pages = {
    "/": "dashboard.html",
    "/detection": "detection.html",
    "/assistant": "assistant.html",
    "/knowledge": "knowledge.html",
    "/history": "history.html"
};

Object.entries(pages).forEach(([route, file]) => {
    app.get(route, (req, res) => {
        res.sendFile(path.join(VIEWS_DIR, file));
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).send("Page not found");
});

// Start server
app.listen(PORT, "0.0.0.0", () => {
    console.log("---------------------------------------");
    console.log("       AGRODOCTOR AI FRONTEND");
    console.log("---------------------------------------");
    console.log(`Frontend port: ${PORT}`);
    console.log(`Backend target: ${BACKEND_URL}`);
    console.log("---------------------------------------");
});
``