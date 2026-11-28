# 🌿 AgroDoctor AI

### AI-Powered Plant Disease Detection & Agricultural Assistance Platform

AgroDoctor AI is an agricultural assistance platform that combines computer vision, Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs). It detects plant diseases from photos, suggests medicines, and answers farming questions from an uploaded knowledge base.

---

## 🚀 Project Overview

Plant diseases can seriously reduce crop yield. Finding a disease early, and knowing what to treat it with, makes a large difference.

AgroDoctor AI provides two AI capabilities behind one web interface:

1. **Computer vision:** an object detection model analyses an uploaded plant image and returns the disease classes, confidence scores and bounding boxes.
2. **Generative AI:** a RAG assistant retrieves relevant passages from an agricultural knowledge base and uses an LLM to write a grounded answer.

## ✨ Key Features

| Feature | What it does | Where data goes |
|---|---|---|
| **Disease detection** | The CV model detects diseases in the image the user uploads | Diagnosis saved in PostgreSQL |
| **Medicine recommendation** | Medicines and treatments prescribed for the detected disease are attached to the diagnosis | Saved in PostgreSQL with the diagnosis |
| **Knowledge base upload** | Uploaded documents are stored in the cloud, then processed for search | Original file in AWS S3, vectors in Qdrant |
| **Embeddings** | A Hugging Face model converts document chunks and questions into vectors | Vectors in Qdrant |
| **AI assistant** | Answers questions using retrieved context and returns the sources | Chat history in PostgreSQL |
| **Diagnosis history** | Lists past diagnoses with their medicines | Read from PostgreSQL |

---

# 🏗️ System Architecture

The platform separates the frontend, the API layer, the AI services and the storage layer. Every client request goes through the FastAPI backend, so credentials never reach the browser.

## High-Level Architecture

```mermaid
flowchart TB
    U["User / Browser"] --> FE["Frontend<br/>HTML, CSS, JavaScript"]
    FE --> NODE["Node.js + Express<br/>port 3000"]
    NODE --> API["FastAPI Backend<br/>port 8000"]

    subgraph SERVICES["Backend services"]
        CV["Computer Vision<br/>disease detection"]
        RAG["RAG Pipeline<br/>chat + retrieval"]
        INGEST["Document Ingestion<br/>upload, chunk, embed"]
        DBL["Database Layer<br/>SQLAlchemy"]
    end

    API --> CV
    API --> RAG
    API --> INGEST
    API --> DBL

    subgraph AI["AI models"]
        MODEL["PyTorch Detection Model<br/>best_model.pth"]
        HF["Hugging Face<br/>Embedding Model"]
        LLM["Groq LLM"]
    end

    CV --> MODEL
    INGEST --> HF
    RAG --> HF
    RAG --> LLM

    subgraph STORE["Storage"]
        S3["AWS S3<br/>uploaded documents"]
        QD["Qdrant<br/>document vectors"]
        PG["PostgreSQL<br/>diagnoses, medicines, chats"]
    end

    INGEST --> S3
    HF --> QD
    QD --> RAG
    DBL --> PG

    API --> FE
```

## Architecture Components

| Component | Responsibility |
|---|---|
| Frontend | Pages for dashboard, detection, assistant, knowledge base and history |
| Node.js + Express | Serves the frontend pages and static assets |
| FastAPI | Backend API, validation and request routing |
| Computer Vision | Runs the disease detection model on uploaded images |
| Document Ingestion | Stores the file in S3, splits the text into chunks and creates embeddings |
| Hugging Face embedding model | Converts document chunks and user questions into vectors |
| Qdrant | Stores embeddings and performs similarity search |
| RAG Pipeline | Retrieves context from Qdrant and builds the prompt for the LLM |
| Groq LLM | Generates the final answer |
| PostgreSQL | Stores diagnoses, prescribed medicines and chat messages |
| AWS S3 | Stores the original uploaded documents |

---

# ⚙️ Architecture Functions

Each user action has its own pipeline. This section describes what happens, and where the data ends up.

## 1. Knowledge Base Upload: AWS S3, Hugging Face embeddings, Qdrant

When a user uploads a document, the original file is stored in AWS S3. The text is then split into chunks, a Hugging Face model converts each chunk into an embedding, and the embeddings are stored in Qdrant.

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant API as FastAPI
    participant S3 as AWS S3
    participant HF as Hugging Face<br/>Embedding Model
    participant QD as Qdrant

    User->>FE: Upload agricultural document
    FE->>API: POST /api/documents/upload
    API->>S3: Store original file
    S3-->>API: Object stored
    API->>API: Extract text and split into chunks
    API->>HF: Embed each chunk
    HF-->>API: Vectors
    API->>QD: Upsert vectors with chunk text and source
    QD-->>API: Stored
    API-->>FE: Upload complete
    FE-->>User: Document is searchable
```

**What is stored where**

| Data | Storage |
|---|---|
| Original document file | AWS S3 |
| Chunk embeddings (vectors) | Qdrant |
| Chunk text and source metadata | Qdrant payload |

## 2. Disease Detection: computer vision, medicines, database

The computer vision model detects the disease in the image the user uploads. The diagnosis and the medicines prescribed for it are stored in PostgreSQL, so they appear later in the diagnosis history.

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant API as FastAPI
    participant CV as Computer Vision
    participant M as PyTorch Model<br/>best_model.pth
    participant PG as PostgreSQL

    User->>FE: Upload plant image
    FE->>API: POST /api/diagnoses/analyze
    API->>CV: Send image
    CV->>CV: Preprocess image
    CV->>M: Run object detection
    M-->>CV: Disease classes, confidence scores, bounding boxes
    CV-->>API: Detection result
    API->>API: Look up medicines for the detected disease
    API->>PG: Save diagnosis and prescribed medicines
    PG-->>API: Saved
    API-->>FE: Diagnosis report with medicines
    FE-->>User: Show disease, confidence, boxes and medicines
```

**What is stored where**

| Data | Storage |
|---|---|
| Detected disease, confidence, bounding boxes | PostgreSQL (diagnosis record) |
| Medicines prescribed for the disease | PostgreSQL (linked to the diagnosis) |

## 3. AI Assistant Chat: retrieval from Qdrant, answer from Groq, history in PostgreSQL

User questions are embedded with the same Hugging Face model. Qdrant returns the closest chunks, and the LLM writes an answer using them. Both the question and the answer are stored in PostgreSQL under the chat session ID.

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant API as FastAPI
    participant HF as Hugging Face<br/>Embedding Model
    participant QD as Qdrant
    participant LLM as Groq LLM
    participant PG as PostgreSQL

    User->>FE: Ask a question
    FE->>API: POST /api/chat/ask (question + session ID)
    API->>PG: Load previous messages for this session
    API->>HF: Embed the question
    HF-->>API: Query vector
    API->>QD: Similarity search
    QD-->>API: Top-k relevant chunks with sources
    API->>LLM: Question + chat history + retrieved context
    LLM-->>API: Generated answer
    API->>PG: Save user message and assistant answer
    API-->>FE: Answer + sources
    FE-->>User: Show answer and sources
```

**What is stored where**

| Data | Storage |
|---|---|
| User questions and assistant answers | PostgreSQL (chat messages, keyed by session ID) |
| Knowledge used for the answer | Read from Qdrant |

## Data Storage Summary

```mermaid
flowchart LR
    A["Uploaded document"] --> S3["AWS S3<br/>original file"]
    A --> HF["Hugging Face model<br/>embeddings"]
    HF --> QD["Qdrant<br/>vectors + chunk text"]

    B["Uploaded plant image"] --> CV["Computer Vision<br/>disease detection"]
    CV --> PG["PostgreSQL<br/>diagnosis + medicines"]

    C["User chat"] --> PG2["PostgreSQL<br/>chat messages"]
```

---

# 🗄️ Data Model (PostgreSQL)

The tables below show what the database needs to hold. They are a suggested layout. Match the names and columns to `database/schema.py` in your project.

| Table | Purpose | Main columns |
|---|---|---|
| `diagnoses` | One row per analysed image | id, image reference, disease class, confidence, bounding boxes, created_at |
| `diagnosis_medicines` | Medicines prescribed for a diagnosis | id, diagnosis_id, medicine name, dosage or usage notes |
| `chat_sessions` | One row per conversation | id (session ID), created_at |
| `chat_messages` | Every question and answer | id, session_id, role (user or assistant), content, sources, created_at |

```mermaid
erDiagram
    DIAGNOSES ||--o{ DIAGNOSIS_MEDICINES : "prescribes"
    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : "contains"

    DIAGNOSES {
        int id
        string disease_class
        float confidence
        json bounding_boxes
        datetime created_at
    }
    DIAGNOSIS_MEDICINES {
        int id
        int diagnosis_id
        string medicine_name
        string usage_notes
    }
    CHAT_SESSIONS {
        string id
        datetime created_at
    }
    CHAT_MESSAGES {
        int id
        string session_id
        string role
        text content
        json sources
        datetime created_at
    }
```

---

# 🛠️ Technology Stack

## Backend

| Technology | Purpose |
|---|---|
| Python | Primary backend language |
| FastAPI | REST API |
| Pydantic | Request validation and schemas |
| SQLAlchemy | Database ORM |
| Uvicorn | ASGI server |

## AI and Machine Learning

| Technology | Purpose |
|---|---|
| PyTorch | Disease detection model |
| Hugging Face | Embedding model |
| LangChain | LLM integration and message handling |
| Groq | LLM inference |
| RAG | Answers grounded in the knowledge base |

## Database and Storage

| Technology | Purpose |
|---|---|
| PostgreSQL | Diagnoses, medicines and chat history |
| Qdrant | Vector storage and similarity search |
| AWS S3 | Storage for uploaded documents |

## Frontend

| Technology | Purpose |
|---|---|
| HTML5, CSS3, JavaScript | Pages and interaction |
| Node.js + Express | Serves the frontend |

## Development Tools

| Tool | Purpose |
|---|---|
| uv | Python dependency and environment management |
| npm | Node.js dependencies |
| Git | Version control |
| Jupyter Notebook | Model experiments |
| Swagger UI | API testing and documentation |

---

# 📁 Project Structure

```text
PLANT_DISEASE_CLASSIFICATION/
│
├── api/
│   ├── routes/
│   │   ├── chat.py
│   │   ├── database.py
│   │   ├── diagnosis.py
│   │   ├── document_routes.py
│   │   └── prediction.py
│   └── __init__.py
│
├── app/
│   ├── aws.py
│   ├── chat_model.py
│   ├── embed.py
│   └── main.py
│
├── config/
│   ├── CONFIG.py
│   └── __init__.py
│
├── database/
│   ├── chat_repository.py
│   ├── crud_operations.py
│   ├── dependencies.py
│   ├── qdrant.py
│   └── schema.py
│
├── frontend/
│   ├── public/
│   │   ├── css/style.css
│   │   └── js/
│   │       ├── api.js
│   │       ├── app.js
│   │       ├── assistant.js
│   │       ├── dashboard.js
│   │       ├── detection.js
│   │       ├── history.js
│   │       └── knowledge.js
│   ├── views/
│   │   ├── assistant.html
│   │   ├── dashboard.html
│   │   ├── detection.html
│   │   ├── history.html
│   │   └── knowledge.html
│   ├── package.json
│   └── server.js
│
├── helper/
│   ├── logs.py
│   └── predicter.py
│
├── model_training/
│   └── model_train.py
│
├── services/
│   ├── diagnosis_service.py
│   ├── embedding_service.py
│   └── retriever.py
│
├── utils/
│   └── custom_dataset.py
│
├── sample_docs/
│   └── plant_disease_guide.pdf
│
├── best_model.pth
├── experiments.ipynb
├── openapi.json
├── pyproject.toml
├── requirements.txt
├── README.md
└── uv.lock
```

---

# 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/prediction/predict` | Detect plant diseases in an image |
| POST | `/api/diagnoses/analyze` | Detect the disease, attach medicines and save the diagnosis |
| POST | `/api/diagnoses/` | Save a diagnosis |
| GET | `/api/diagnoses/history` | Retrieve diagnosis history |
| POST | `/api/chat/ask` | Ask an agricultural question |
| POST | `/api/documents/upload` | Upload a knowledge document (S3, embeddings, Qdrant) |
| GET | `/api/database/health` | Check database health |

### API Documentation

After starting the backend:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI specification: `http://localhost:8000/openapi.json`

---

# ⚙️ Installation and Setup

## Prerequisites

- Python 3.10+ (use the version in `pyproject.toml`)
- Node.js and npm
- uv
- PostgreSQL database
- Qdrant instance
- Groq API key
- AWS account with an S3 bucket

## 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd PLANT_DISEASE_CLASSIFICATION
```

## 2. Backend Setup

```bash
uv sync
```

Or, with `requirements.txt`:

```bash
uv pip install -r requirements.txt
```

## 3. Environment Configuration

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key

QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key

DATABASE_URL=your_postgresql_connection_string

AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=your_aws_region
AWS_BUCKET_NAME=your_s3_bucket_name
```

**Important**

- Use the exact variable names expected by `config/CONFIG.py`.
- Never commit `.env` files or API keys to GitHub.
- Keep cloud credentials on the backend. Never expose them in frontend JavaScript.

## 4. Start the Backend

```bash
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend: `http://localhost:8000`

## 5. Start the Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:3000`

---

# 🖥️ Application Modules

| Page | Functionality |
|---|---|
| Dashboard | Application overview and service status |
| Disease Detection | Upload an image, view detections and prescribed medicines |
| AI Assistant | Ask questions and see sources |
| Knowledge Base | Upload documents to S3 and index them in Qdrant |
| Diagnosis History | View stored diagnoses and their medicines |

---

# 🔒 Security Considerations

- API credentials are managed on the backend and loaded from environment variables.
- The frontend never accesses the database, Qdrant or S3 directly.
- Uploaded files should be validated for type and size before processing.
- S3 buckets should block public access.
- Production deployments should use HTTPS, authentication and authorization.
- Medicine suggestions are decision support. A qualified agronomist should confirm treatments before large-scale use.

---

# 🔮 Future Improvements

- Bounding-box overlays drawn on the uploaded image.
- Richer treatment recommendations with dosage and safety information.
- Model evaluation and performance monitoring.
- User authentication and role-based access control.
- Search and filters for diagnosis history.
- Retrieval quality evaluation.
- Containerised deployment, automated tests and CI/CD.
- Logging, monitoring and observability.

---

# 🎯 Project Objective

AgroDoctor AI brings disease detection, medicine recommendation, knowledge retrieval and conversational AI into one platform to support plant health monitoring and agricultural decision-making.

---

## 👨‍💻 Author

**Vamsi**

B.Tech – Computer Science and Engineering

---

*AgroDoctor AI — Intelligent Plant Healthcare Through Artificial Intelligence.*