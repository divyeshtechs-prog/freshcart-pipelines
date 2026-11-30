# FreshCart Pipelines

An end-to-end Data Engineering project demonstrating Git-based collaboration, CI/CD automation, ELT pipeline development, machine learning orchestration, and event-driven messaging.

## Project Overview

This project explores multiple stages of a modern data engineering workflow:

- **Git & CI/CD:** Version control using Git and automated testing through GitHub Actions.
- **FreshCart ELT:** Extracting, cleaning, validating, deduplicating, and enriching order data using a Bronze-Silver-Gold architecture.
- **Machine Learning:** Building and evaluating an Iris classification pipeline using Mage and Scikit-learn.
- **Event Streaming:** Implementing RabbitMQ topic-based event routing and streaming FreshCart orders into Snowflake.
- **Testing:** Validating data transformations, event routing, and pipeline behavior using Pytest.

## Repository Structure

```text
freshcart-pipelines/
│
├── elt/
│   ├── src/
│   │   ├── mock_data.py
│   │   ├── extract.py
│   │   ├── normalize.py
│   │   ├── load_bronze.py
│   │   ├── transform_silver.py
│   │   ├── deduplicate.py
│   │   ├── load_silver.py
│   │   ├── enrich_fx.py
│   │   ├── enrich_customer.py
│   │   ├── enrich_pincode.py
│   │   ├── load_enriched.py
│   │   └── build_gold.py
│   ├── data/
│   └── tests/
│
├── iris_project/
│   ├── data_loaders/
│   ├── transformers/
│   └── pipelines/
│
├── stream/
│   ├── dispatcher.py
│   ├── driver.py
│   ├── routing_config.py
│   ├── freshcart_publisher.py
│   └── freshcart_consumer.py
│
├── tests/
│   ├── test_prepare_data.py
│   ├── test_etl_pipeline.py
│   └── test_stream_routing.py
│
├── report/
├── .github/
│   └── workflows/
│
├── .gitignore
├── requirements.txt
└── README.md
```

The Mage project is included in `iris_project/`, containing pipeline metadata and its block definitions.

## Technologies Used

| Area | Technologies |
|---|---|
| Programming | Python |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |
| Data Warehouse | Snowflake SQL |
| Machine Learning | Mage, Scikit-learn |
| Messaging | RabbitMQ, Pika |
| Data Processing | Pandas |
| Testing | Pytest |
| Containerization | Docker |

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/divyeshtechs-prog/freshcart-pipelines.git
cd freshcart-pipelines
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Part A: Git and CI/CD

The project uses Git for version control and GitHub Actions for continuous integration.

The CI workflow automatically runs automated tests when changes are pushed to GitHub.

Key activities:

- Repository initialization and structured commits.
- Git push and pull operations.
- Automated testing with Pytest.
- GitHub Actions workflow execution.

The CI workflow uses Python 3.12, installs project dependencies, and executes the test suite.

## Part B: FreshCart ELT Pipeline

The FreshCart pipeline demonstrates a Bronze-Silver-Gold data architecture.

### Pipeline stages

1. **Extract:** Collect order data from simulated web, mobile, CRM, FX, and pincode sources.
2. **Bronze:** Store raw order data.
3. **Silver:** Normalize records, validate data, and separate rejected records.
4. **Deduplication:** Retain the latest order record, using source priority as a tie-breaker.
5. **Enrichment:** Apply currency conversion, customer-tier history, and geographical information.
6. **Gold:** Calculate revenue and loyalty points and produce an analytics-ready dataset.

The local implementation uses mock source data. The Snowflake implementation uses the `FRESHCART_DB` database, with Bronze, Silver, and Gold schemas.

The Gold fact table is:

```text
FRESHCART_DB.GOLD.FCT_ORDERS
```

## Part C: Mage Machine Learning Pipeline

The Iris classification workflow uses Mage and Scikit-learn.

### Pipeline blocks

1. `load_iris` – Load the Iris dataset.
2. `prepare_data` – Split the dataset into training and testing sets.
3. `train_model` – Train a Decision Tree classifier.
4. `evaluate_model` – Calculate accuracy, precision, recall, F1-score, and confusion matrix.
5. `save_results` – Save evaluation results as JSON.
6. `feature_importance` – Rank features by their importance.

The model's `max_depth` parameter is evaluated across values from 1 to 5.

## Part D: RabbitMQ Event Streaming

The project contains two RabbitMQ workflows.

### D.1 Rapido event-routing implementation

The original streaming implementation uses a durable RabbitMQ topic exchange named `rapido-dispatch`.

**Components**

- `dispatcher.py` – Publishes ride and food delivery events.
- `driver.py` – Creates driver consumers and processes messages from their respective queues.
- `routing_config.py` – Stores driver-to-routing-pattern configuration.

**Driver routing configuration**

| Driver | Routing pattern |
|---|---|
| Ravi | `bangalore.koramangala.*` |
| Priya | `bangalore.indiranagar.*` |
| Arjun | `bangalore.*.ride` |
| Meena | `bangalore.*.food` |
| Karthik | `chennai.tnagar.food` |
| Control | `bangalore.#` |

The consumer uses manual acknowledgements:

- Valid messages are acknowledged using `basic_ack()`.
- Messages with missing zone information are rejected using `basic_nack(requeue=False)`.

### D.2 FreshCart RabbitMQ-to-Snowflake integration

The bonus streaming implementation connects RabbitMQ order events to the existing FreshCart ELT pipeline in Snowflake.

**Architecture**

```text
FreshCart Order Publisher
          |
          v
RabbitMQ Exchange
freshcart-orders
          |
          v
freshcart-stream-queue
          |
          v
60-second Consumer
          |
          v
JSONL Landing Batch
          |
          v
CSV Conversion
          |
          v
Snowflake Bronze
RAW_ORDERS
          |
          v
Silver Enrichment
STG_GOLD_ORDERS
          |
          v
Gold MERGE
FCT_ORDERS
```

**Components**

| Component | Responsibility |
|---|---|
| `freshcart_publisher.py` | Publishes FreshCart-like order events to RabbitMQ. |
| `freshcart_consumer.py` | Consumes messages during a 60-second collection window and persists a JSONL batch. |
| JSONL landing file | Preserves the collected raw event batch. |
| CSV conversion | Maps streamed orders to the existing Bronze table structure. |
| Snowflake `COPY INTO` | Loads the batch into `BRONZE.RAW_ORDERS`. |
| Silver transformation | Enriches orders using customer-tier history and pincode geography. |
| Gold `MERGE` | Publishes enriched records into `GOLD.FCT_ORDERS`. |

**Snowflake processing**

The streaming batch is loaded into:

```text
FRESHCART_DB.BRONZE.RAW_ORDERS
```

The enriched records are prepared in:

```text
FRESHCART_DB.SILVER.STG_GOLD_ORDERS
```

The final records are published into:

```text
FRESHCART_DB.GOLD.FCT_ORDERS
```

Customer tiers are resolved using effective-dated customer history. Loyalty points are calculated using the tier multiplier:

| Customer tier | Multiplier |
|---|---:|
| Silver | 1 |
| Gold | 2 |
| Platinum | 3 |

The calculation is:

```text
Loyalty Points = FLOOR(Amount in INR / 100) × Tier Multiplier
```

**Idempotent Gold publishing**

The Gold publication uses a conditional Snowflake `MERGE`:

- `ORDER_ID` identifies an existing order.
- `ROW_HASH` detects changes in the business data.
- New orders are inserted.
- Existing orders are updated only when their row hash changes.
- Replaying unchanged records does not insert duplicate orders or update unchanged records.

**Verified streaming results**

The completed streaming batch contained 26 unique orders.

| Metric | Result |
|---|---:|
| Messages consumed | 26 |
| Unique streaming orders | 26 |
| Streaming revenue | ₹61,831 |
| Streaming loyalty points | 1,369 |
| Final Gold orders | 30 |
| Final Gold revenue | ₹69,616 |
| Final Gold loyalty points | 1,530 |

**Replay validation**

The same staged batch was processed again using the Gold `MERGE`.

| Replay operation | Rows |
|---|---:|
| Inserted | 0 |
| Updated | 0 |

This demonstrates idempotent publishing for the tested sequential replay.

**Implementation limitation:** The current consumer acknowledges messages before the landing file is durably persisted. A production-grade implementation should acknowledge messages only after successful persistence, with suitable retry and recovery handling.

### Starting RabbitMQ

Docker can be used to run RabbitMQ with the management plugin:

```bash
docker run -d \
  --name freshcart-rabbitmq \
  --restart unless-stopped \
  -p 5672:5672 \
  -p 15672:15672 \
  rabbitmq:4-management
```

Check RabbitMQ health:

```bash
docker exec freshcart-rabbitmq rabbitmq-diagnostics -q ping
```

RabbitMQ Management UI:

```text
http://localhost:15672
```

The default credentials for this local development container are `guest` / `guest`.

The FreshCart publisher and consumer are implemented separately from the Rapido dispatcher and driver workflow. Snowflake loading additionally requires a configured Snowflake account and authentication.

## Running Tests

Run the complete automated test suite:

```bash
python -m pytest -v
```

Run individual test modules:

```bash
python -m pytest tests/test_prepare_data.py -v
python -m pytest tests/test_etl_pipeline.py -v
python -m pytest tests/test_stream_routing.py -v
```

## Author

**Divyesh Shivdas Swarge**

B.Tech – Computer Science and Engineering  
IIITDM Jabalpur

GitHub: https://github.com/divyeshtechs-prog  
Portfolio: https://divytechs.vercel.app
