# RankWise 🔍

**Learning-to-Rank E-Commerce Search Engine** – An end-to-end machine learning search platform that retrieves, ranks, evaluates, and explains product search results using a real-world Amazon Electronics product catalog.

RankWise combines **Information Retrieval (TF-IDF + Cosine Similarity)** with **Learning-to-Rank (XGBoost Ranker)** to deliver relevant product search results. The platform demonstrates the complete search ranking pipeline used in modern e-commerce systems:

**Retrieval → Feature Engineering → Ranking → Evaluation → Analytics**

---

## 🚀 Features

✅ **Candidate Retrieval** – TF-IDF vectorization and cosine similarity retrieval over thousands of products

✅ **Learning-to-Rank** – XGBoost Ranker trained using graded relevance labels and ranking objectives

✅ **Feature Engineering** – 11 ranking features spanning text relevance, product quality, and behavioral signals

✅ **Ranking Explainability** – Transparent ranking insights using similarity, rating, and popularity contributions

✅ **Search Analytics** – Query tracking, search volume analysis, and popularity trends

✅ **Evaluation Dashboard** – NDCG@10, MAP, MRR, Precision@5, and Precision@10 metrics

✅ **Interactive Platform** – FastAPI backend with React dashboard and ranking visualizations

---

## 📊 Architecture

```text
User Search Query
        ↓
TF-IDF Retrieval Engine
        ↓
Top 50 Candidate Products
        ↓
Feature Engineering
    ├─ TF-IDF Similarity
    ├─ Keyword Overlap
    ├─ Product Ratings
    ├─ Review Signals
    ├─ Popularity Metrics
    └─ Behavioral Signals
        ↓
XGBoost Learning-to-Rank Model
        ↓
Relevance Score Prediction
        ↓
Ranked Search Results
```

### Search Pipeline

```text
Query
  ↓
TF-IDF Retrieval
  ↓
Top-K Candidate Products
  ↓
Feature Engineering
  ↓
XGBRanker (rank:ndcg)
  ↓
Relevance Scoring
  ↓
Sorted Product Results
```

---

## 📂 Dataset

RankWise is built on a real **Amazon Electronics Product Dataset** containing product metadata including:

- Product Title
- Category
- Brand
- Product Description
- Price
- Rating
- Review Count

The raw dataset is cleaned, normalized, and transformed into a canonical schema before indexing and model training.

### Dataset Source

**Dataset Link:** https://www.kaggle.com/datasets/akeshkumarhp/electronics-products-amazon-10k-items

### Processed Schema

```text
product_id
title
category
brand
description
price
rating
review_count
```

### Data Processing Pipeline

```text
Raw Amazon Dataset
        ↓
Cleaning & Normalization
        ↓
Missing Value Handling
        ↓
Schema Standardization
        ↓
products.csv
        ↓
SQLite Database
        ↓
TF-IDF Indexing
        ↓
Ranking Model Training
```

---

## 🏷️ Relevance Label Generation

Public product catalogs typically do not contain ranking labels. To train the ranking model, RankWise generates graded relevance labels (0–4) using a weighted combination of search and product quality signals.

```text
Relevance Score =
0.45 × TF-IDF Similarity
+ 0.20 × Rating
+ 0.15 × Review Count
+ 0.10 × Popularity
+ 0.10 × Keyword Overlap
```

The final scores are normalized within each query group and converted into graded relevance labels used for ranking model training.

---

## 📊 Model Details

### Retrieval Engine

- Algorithm: TF-IDF Vectorization
- Similarity Metric: Cosine Similarity
- Candidate Pool Size: Top 50 Products
- Purpose: Initial Candidate Retrieval

### Ranking Model

| Model | Purpose |
|---------|---------|
| XGBRanker | Learning-to-Rank using rank:ndcg objective |
| XGBRegressor | Automatic fallback model |

### Feature Engineering

RankWise uses 11 ranking features.

#### Text Features

- TF-IDF Cosine Similarity
- Keyword Overlap
- Overlap Ratio
- Query Length
- Title Length

#### Product Features

- Product Rating
- Review Count
- Price Normalization
- Popularity Score

#### Synthetic Behavioral Features

- Simulated Click Through Rate (CTR)
- Simulated Conversion Rate

---

## 📈 Evaluation Metrics

The ranking model is evaluated using industry-standard search relevance metrics.

- NDCG@10
- MAP (Mean Average Precision)
- MRR (Mean Reciprocal Rank)
- Precision@5
- Precision@10

These metrics are calculated on held-out query groups and surfaced through the analytics dashboard.

---

## 📋 Tech Stack

| Component | Technology |
|------------|------------|
| Backend | FastAPI |
| Server | Uvicorn |
| Ranking Model | XGBoost |
| ML Libraries | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Retrieval Engine | TF-IDF + Cosine Similarity |
| Database | SQLite |
| Frontend | React |
| Styling | Tailwind CSS |
| Animations | Framer Motion |
| Charts | Recharts |

---

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.10+
- Node.js 16+
- Git

### Backend Setup

```bash
cd rankwise

python -m venv venv

# Windows PowerShell
venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt

python run.py
```

Backend:

```text
http://localhost:8000
```

Swagger Documentation:

```text
http://localhost:8000/docs
```

---

### Frontend Setup

```bash
cd frontend

npm install

npm start
```

Frontend:

```text
http://localhost:3000
```

---

## 📁 Project Structure

```text
rankwise/
├── backend/
│   ├── database.py
│   ├── dataset_setup.py
│   ├── data_loader.py
│   ├── retrieval.py
│   ├── features.py
│   ├── ranker.py
│   ├── evaluation.py
│   ├── train.py
│   └── main.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── data/
│   ├── products.csv
│   └── rankwise.db
├── models/
│   ├── ranker.joblib
│   ├── metrics.json
│   └── feature_importance.json
├── run.py
├── requirements.txt
└── README.md
```

---

## 🎯 API Endpoints

| Method | Endpoint | Description |
|----------|-----------|-------------|
| GET | /api/stats | Platform statistics |
| POST | /api/search | Ranked search results |
| GET | /api/metrics | Ranking evaluation metrics |
| GET | /api/feature-importance | Model feature importance |
| GET | /api/analytics | Search analytics |

### Example Search Request

```bash
curl -X POST http://localhost:8000/api/search \
-H "Content-Type: application/json" \
-d '{"query":"wireless headphones","top_n":10}'
```

---

## 🚀 Quick Start

### Terminal 1

```bash
python run.py
```

### Terminal 2

```bash
cd frontend
npm install
npm start
```

Open:

```text
http://localhost:3000
```

---

## 📝 Dashboard Pages

| Page | Functionality |
|--------|-------------|
| Landing | Project overview and architecture |
| Search | Product retrieval and ranked results |
| Dashboard | System statistics and search metrics |
| Ranking Insights | NDCG, MAP, MRR, Precision metrics |
| Feature Importance | Ranking feature analysis |
| Analytics | Query trends and search activity |

---

## 🎯 Resume Highlights

- Built RankWise, an end-to-end learning-to-rank e-commerce search engine using TF-IDF retrieval and XGBoost Ranker on a real Amazon Electronics product catalog.
- Engineered 11 ranking features combining text relevance, product quality, and behavioral signals for search ranking.
- Developed a ranking pipeline with graded relevance label generation and evaluation using NDCG@10, MAP, MRR, and Precision@K metrics.
- Implemented FastAPI-based search APIs, SQLite analytics tracking, and a React dashboard for ranking explainability and search insights.
- Designed a complete retrieval → ranking → evaluation workflow inspired by modern e-commerce search systems.

---

## 📄 License

This project is provided for educational and research purposes.

---

## 🎓 Key Learnings

✅ Information Retrieval using TF-IDF and Cosine Similarity

✅ Learning-to-Rank using XGBoost Ranker

✅ Search Relevance Evaluation using NDCG, MAP, and MRR

✅ Feature Engineering for Ranking Systems

✅ FastAPI Backend Development

✅ SQLite Analytics and Search Logging

✅ End-to-End ML System Design

---

**Built for modern search relevance and ranking systems.**

A practical implementation of retrieval, ranking, evaluation, analytics, and explainability inspired by real-world e-commerce search engines.
