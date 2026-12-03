# Client Lifetime Value (CLV) 

A production-ready machine learning microservice that predicts the long-term monetary value of enterprise accounts, identifies upsell opportunities, and calculates dynamic cross-sell pitch windows.


---

## 🚀 Features

- **Dual-Model Architecture**: 
  - `XGBRegressor` for predicting quantitative Lifetime Value (CLV).
  - `XGBClassifier` for predicting binary Upsell Opportunity signals.
- **Explainable AI (XAI)**: Uses SHAP (SHapley Additive exPlanations) to provide plain-English reasoning for the top factors driving every forecast.
- **Dynamic Cross-Sell Engine**: Calculates personalized pitch dates based on client engagement, tenure, and purchase frequency.
- **Data-Driven Guardrails**: Implements strict per-industry CLV ceilings (95th percentile caps) to prevent unrealistic forecasts.
- **Automatic Storage**: All predictions are seamlessly logged to a local SQLite database (`database/clv_predictions.db`) for tracking pipeline KPIs and account history.
- **Production CLI**: An interactive, business-ready terminal interface for account managers.

---

## 🛠️ Technology Stack

- **Core ML**: `XGBoost`, `scikit-learn`, `pandas`, `numpy`
- **Explainability**: `shap`
- **API Server**: `FastAPI`, `uvicorn`, `pydantic`
- **Database**: `SQLite` (via standard Python `sqlite3`)
- **CLI & Demo**: `rich`
- **Testing**: `pytest`

---

## 📁 Project Structure

```text
ai-ml-microservice/
├── app/                      # FastAPI setup, routes, and data schemas
│   ├── config.py             # Product catalogs and threshold constants
│   ├── clv_routes.py         # API endpoints
│   └── clv_schemas.py        # Pydantic input/output validation
├── database/                 # SQLite database and query functions
│   └── db.py                 # DB initialization and CRUD operations
├── models_registry/          # Serialized ML artifacts (.pkl)
├── pipelines/                # Machine learning core
│   ├── feature_store.py      # Feature engineering (interaction terms, velocity)
│   └── clv_predictor.py      # Main inference engine (XGBoost + SHAP)
├── tests/                    # Pytest test suite (math, constraints, logic)
├── CLV_ENGINE_REFERENCE.txt  # Complete technical spec (Inputs/Outputs)
├── clv_cli.py                # Production Terminal CLI
├── demo_terminal.py          # Visual presentation demo script
├── generate_dataset.py       # Synthetic training data generator
├── train_clv_model.py        # Model training script
└── main.py                   # FastAPI application entry point
```

---

## ⚙️ How to Run

### 1. Start the API Server

The inference engine runs as a REST API. Start it in your terminal:

```bash
cd "c:\detagenix project(1)\client_lifetime_value_prediction_1\ai-ml-microservice"
uvicorn main:app --reload
```

The API will be live at `http://127.0.0.1:8000`. You can view the interactive Swagger documentation at `http://127.0.0.1:8000/docs`.

### 2. Use the Production CLI

Open a **second terminal** (keep the API running in the first one) to interact with the engine.

**Interactive Single Prediction:**
```bash
python clv_cli.py predict
```

**Batch Prediction (from a JSON file):**
```bash
python clv_cli.py batch --file clients.json
```

**View Prediction History for an Account:**
```bash
python clv_cli.py history <client_id>
```

**View Account Pipeline Dashboard:**
```bash
python clv_cli.py dashboard
```

---

## 🧠 Retraining the Model

The pre-trained `.pkl` artifacts are already included in `models_registry/`. If you need to retrain the models from scratch (e.g., to adjust business logic):

1. Generate new synthetic training data:
   ```bash
   python generate_dataset.py
   ```
2. Train the dual-model system:
   ```bash
   python train_clv_model.py
   ```

---

## 🧪 Testing

The project includes 37 rigorous tests ensuring mathematical correctness, boundary enforcement, and cross-sell logic.

```bash
python -m pytest tests/ -v
```

---

## 📖 Technical Reference

For exact JSON payloads, API endpoints, output schemas, and deep-dive logic on how Upsells and Cross-sells are flagged, please read:
**[`CLV_ENGINE_REFERENCE.txt`](CLV_ENGINE_REFERENCE.txt)** (located in the root directory).
