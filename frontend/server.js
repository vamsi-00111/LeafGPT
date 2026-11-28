
const express = require("express");
const path = require("path");

const app = express();

const PORT = process.env.PORT || 3000;
const FRONTEND_DIR = __dirname;
const PUBLIC_DIR = path.join(FRONTEND_DIR, "public");
const VIEWS_DIR = path.join(FRONTEND_DIR, "views");

// Middleware
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Serve CSS, JavaScript and assets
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
app.listen(PORT, () => {
    console.log("---------------------------------------");
    console.log("       AGRODOCTOR AI FRONTEND");
    console.log("---------------------------------------");
    console.log(`Frontend: http://localhost:${PORT}`);
    console.log(`Backend:  http://127.0.0.1:8000`);
    console.log("---------------------------------------");
});
