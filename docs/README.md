# PredictIQ

### Evidence-Aware Industrial Intelligence for Predictive Maintenance

> **Machines generate signals. PredictIQ turns them into evidence for better engineering decisions.**

PredictIQ is an IoT-enabled machine monitoring and diagnostic research platform that brings telemetry, condition assessment, explainable analytics, and human-guided investigation into a unified workflow.

Its research intelligence layer, **MEYPPORUL**, explores a fundamental question in predictive maintenance:

**Is the machine behaving abnormally, or is the measurement itself unreliable?**

The project combines embedded systems, full-stack engineering, statistical machine learning, and uncertainty-aware decision support. Its long-term objective is to help maintenance teams investigate abnormalities with greater confidence, less unnecessary effort, and stronger evidence traceability.

`IoT` · `Industrial AI` · `Condition Monitoring` · `Sensor Integrity` · `Explainable ML` · `Edge Intelligence`

**Project status:** Active research and development. Functional software and computational research prototypes; calibrated physical validation and production qualification remain in progress.

---

## Contents

- [Overview](#overview)
- [Core capabilities](#core-capabilities)
- [System architecture](#system-architecture)
- [MEYPPORUL diagnostic intelligence](#meypporul-diagnostic-intelligence)
- [Research and performance](#research-and-performance)
- [Technology stack](#technology-stack)
- [Hardware and simulation](#hardware-and-simulation)
- [Local development](#local-development)
- [Security and responsible AI](#security-and-responsible-ai)
- [Validation and testing](#validation-and-testing)
- [Development roadmap](#development-roadmap)
- [Project ownership](#project-ownership)

## Overview

Industrial condition monitoring depends on the reliability of the evidence it receives. An abnormal observation can originate from equipment degradation, sensor drift, acquisition errors, changing operating conditions, or a combination of these factors.

Treating every abnormal reading as an equipment fault can create unnecessary maintenance work. Ignoring genuine abnormalities can also delay investigation. PredictIQ addresses this challenge by separating the observation, its interpretation, and the engineering decision.

The platform follows a structured workflow:

**Sense → Validate → Store → Analyse → Investigate → Verify → Review**

Three complementary layers support this workflow:

| Layer | Role |
| --- | --- |
| **PredictIQ monitoring** | Collects telemetry, evaluates machine condition, and presents alerts and maintenance information. |
| **MEYPPORUL research intelligence** | Investigates joint machine and measurement abnormalities, evaluates uncertainty, and supports evidence-guided verification. |
| **Gemini assistance** | Provides optional natural-language interpretation of available machine context where configured. It is not the authoritative diagnostic engine. |

## Core capabilities

| Capability | Scope |
| --- | --- |
| Multi-sensor telemetry | ESP32-S3 acquisition workflow and Wokwi simulation for temperature, vibration-related signals, current, and speed. |
| Data ingestion and persistence | Validated API requests, timestamped readings, and PostgreSQL-backed application records. |
| Machine condition monitoring | Rule-based health assessment, historical readings, and prototype prediction outputs. |
| Explainability | Contributing-factor explanations grounded in available readings and implemented analysis. |
| Alerts and maintenance | Abnormal-condition alerts, acknowledgement and resolution workflows, maintenance records, and technician feedback. |
| Diagnostic research workspace | Separate normalized-data inference, competing hypotheses, uncertainty handling, evidence submission, and investigation review. |
| Local inference | Standalone statistical diagnostic model that does not require an external AI inference API. |
| AI-assisted interpretation | Gemini-based contextual assistance where enabled, distinct from measured evidence and model-generated classifications. |

Feature availability depends on the repository revision, service configuration, authentication, and model artifacts. Prototype prediction outputs are not validated failure forecasts or Remaining Useful Life (RUL) estimates.

## System architecture

```mermaid
flowchart TD
    A["Machine sensors / Wokwi"] --> B["ESP32-S3 firmware"]
    B --> C["Telemetry transport / gateway"]
    C --> D["FastAPI ingestion and validation"]
    D --> E[("PostgreSQL")]
    E --> F["Deterministic condition analysis"]
    F --> G["Health, alerts and maintenance APIs"]
    G --> H["PredictIQ web dashboard"]
    I["Normalized research scenarios"] --> J["MEYPPORUL diagnostic model"]
    J --> K["Assurance and verification workflow"]
    K --> L["Engineer review and investigation record"]
    L --> H
    H -. "Available machine context" .-> M["Optional Gemini assistance"]
    M -. "Generated interpretation" .-> H
```

The monitoring and research paths are intentionally separate. The current live condition engine uses deterministic rules; the research classifier operates on its own normalized input schema. Direct application of the research classifier to arbitrary physical telemetry requires asset-specific training and validation.

### Execution environments

| Environment | Architecture | Scope |
| --- | --- | --- |
| Local connected | Local frontend and FastAPI backend with configured PostgreSQL | Monitoring and investigation workflows; network access is required when using hosted database or authentication services. |
| Hosted monitoring | Vercel frontend, Render backend, Supabase PostgreSQL | Existing cloud architecture; deployment-specific functionality must be verified. |
| Standalone research | Local Python diagnostic model and browser interface | Independent local inference on supported research scenarios; not the complete authenticated fleet-management platform. |

The browser communicates with the application API rather than directly accessing the database. The long-term deployment direction is an authorized on-premises environment with local inference, local records, controlled access, and versioned updates.

## MEYPPORUL diagnostic intelligence

*மெய்ப்பொருள் காண்பது அறிவு* — wisdom lies in discerning the truth.

MEYPPORUL investigates two complementary dimensions: **machine condition** and **measurement integrity**. Its proposed MEGDA framework (MEYPPORUL Evidence-Gated Diagnostic Assurance) combines contextual evidence, uncertainty estimation, verification, and human review.

```mermaid
flowchart TD
    A["Observations + operating context"] --> B["Machine health evidence"]
    A --> C["Measurement integrity evidence"]
    B --> D["CEA: competing hypotheses"]
    C --> D
    D --> E{"Sufficient evidence?"}
    E -->|Yes| F["Supported assessment"]
    E -->|No| G["Abstain / AER: request verification"]
    F --> H["Engineer review"]
    G --> H
    H --> I["Traceable investigation record"]
```

### Joint diagnostic hypotheses

| Hypothesis | Machine abnormality | Measurement abnormality |
| --- | --- | --- |
| H0 | No | No |
| H1 | No | Yes |
| H2 | Yes | No |
| H3 | Yes | Yes |

An unresolved result is an abstention, not an additional trained fault class. Operating context is assessed separately.

### Research mechanisms

- **Contextual Evidence Arbitration (CEA):** compares competing explanations using contextual reference models, statistical features, residuals, and temporal behavior.
- **Diagnostic assurance:** evaluates confidence and model applicability before supporting a classification. Research candidates include probability calibration and conformal prediction sets.
- **Active Evidence Resolution (AER):** investigates which additional independent check may help resolve uncertainty, including simulated information-gain and verification-cost trade-offs.
- **Human review:** retains engineer responsibility for the interpretation of evidence. The current investigation workflow does not automatically convert submitted reference evidence into a confirmed root cause.
- **Machine Health Passport:** target design for preserving evidence provenance, model versions, reviewed outcomes, and maintenance history across investigations.

The integrated architecture remains a research framework. Candidate algorithms and selected investigation functions have been prototyped; complete physical validation of the framework is outstanding.

## Research and performance

MEYPPORUL is evaluated through controlled computational experiments, baseline comparisons, selective classification, and resource-efficiency studies.

### Preliminary results

| Study | Finding | Evaluation scope |
| --- | --- | --- |
| Synthetic diagnostic benchmark | Accepted error reduced from **12.3% to 7.1%**; approximately **42.3% relative reduction** using rounded rates | Conventional vs evidence-enhanced selective Random Forest; coverage 81.4% vs 81.7%. |
| External hydraulic evaluation | **3.07% accepted error** at **77.7% coverage** | Team-reported grouped holdout: 336 cases derived from recorded UCI pump-condition cycles with artificial measurement corruptions. |
| Compact ensemble | **75.49% smaller serialized bundle** and **3.45× faster median warm inference** | Separate exploratory synthetic-model study: development-selected 30-tree prefix vs 120 trees, measured on a CPU environment. |

Accepted error is the fraction of accepted classifications that are incorrect. Coverage is the fraction of evaluated cases for which a classification is accepted. Neither is equivalent to overall accuracy.

In the external evaluation, 261 of 336 cases were accepted, eight accepted classifications were incorrect, and 75 cases were deferred. A temporal Random Forest achieved **1.92% accepted error at the same descriptive coverage**, outperforming the full evidence model. This comparison identifies a clear research improvement opportunity.

The compact study measured warm prediction on precomputed features, not full-pipeline latency, microcontroller execution, or energy consumption. Coverage differs between compact and full candidates. The compact candidate is not the deployed diagnostic model.

### Resource and cost efficiency

The research investigates whether selective verification and compact local inference can reduce unnecessary investigation and computation. An exploratory cost model uses:

`J = Ce × Ne + Cv × Nv`

where `Ce` is the cost of an incorrect diagnosis, `Ne` is the number of incorrect accepted diagnoses, `Cv` is the cost of verification, and `Nv` is the number of referrals.

For the same full Random Forest in the reported external evaluation, the forced policy produced 34 incorrect classifications, while the selective policy produced eight incorrect accepted classifications and 75 referrals. Under the simplifying assumption that every referral resolves correctly and error costs are uniform, the selective policy is less costly when `Cv / Ce < 26 / 75` (approximately 34.67%). This is a conditional model, not measured savings or a comparison against the strongest baseline.

### Research boundaries

- Synthetic studies use generated observations from a shared generator family; they do not represent independent physical assets.
- The external study uses recorded hydraulic data but artificially introduced measurement faults, and its results require independent reproduction.
- Acceptance coverage decreases under unfamiliar operating conditions.
- Physical sensor-fault validation, cross-asset generalization, and operational cost savings remain unestablished.

Research reference: Helwig, Pignanelli and Schütze, [Condition Monitoring of Hydraulic Systems, UCI Machine Learning Repository](https://doi.org/10.24432/C5CW21). Dataset use is subject to its published attribution and license requirements.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Embedded systems | ESP32-S3, sensor acquisition, Wokwi |
| Communication | Wi-Fi, HTTP/HTTPS, local gateway, timestamped telemetry |
| Backend | Python, FastAPI, Uvicorn, SQLAlchemy, Alembic |
| Frontend | React, TypeScript, Node.js |
| Persistence | PostgreSQL, Supabase |
| Authentication | Supabase Auth, JWT-based access controls |
| Diagnostic research | NumPy, pandas, SciPy, scikit-learn, Ridge regression, Random Forest |
| Natural-language assistance | Google Gemini (optional) |
| Hosted infrastructure | Render, Vercel |
| Version control | Git, GitHub |

Use the committed dependency manifests and lockfiles as the source of truth for supported package versions.

## Hardware and simulation

| Component | Function |
| --- | --- |
| ESP32-S3 | Telemetry acquisition, timestamping, and transmission |
| DS18B20 | Temperature signal |
| MPU6050 | Acceleration-based vibration proxy |
| Simulated ADC input | Current-related signal |
| Simulated pulse source | Rotational speed (RPM) |

The firmware workflow includes network connectivity, time synchronization, and authenticated ingestion. Wokwi supports repeatable development and simulated acquisition; it is not equivalent to calibrated industrial instrumentation or physical endurance testing.

## Local development

### Prerequisites

- Git and a supported Python environment
- Node.js and the frontend package manager
- PostgreSQL or an authorized hosted PostgreSQL instance
- Configured authentication and device credentials, as required by the selected environment
- Optional: VS Code with Wokwi, and an approved MEYPPORUL research model artifact

### 1. Clone and configure

```bash
git clone https://github.com/kit29-25bad132/PredictIQ.git
cd PredictIQ
```

Create a local `.env` using the repository's environment template or configuration documentation. Configure the intended database, authentication services, allowed origins, and optional AI credentials. Do not copy production secrets into development environments or commit them to Git.

### 2. Backend setup

**Windows PowerShell — from the repository root:**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

Use the connected-mode launcher when available in your checkout:

```powershell
.\scripts\start-local-connected.ps1 -Python .\.venv\Scripts\python.exe -Port 8000
```

For manual startup, configure the required environment variables first, then run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

**macOS / Linux — manual startup:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

The backend uses `backend.app` imports; start it from the repository root rather than the `backend` directory. Verify the configured database schema against the application migration revision. Apply migrations only to the intended, authorized database after appropriate backup and review.

### 3. Frontend setup

Open another terminal:

```powershell
cd frontend
npm install
$env:BACKEND_ORIGIN = "http://127.0.0.1:8000"
$env:PORT = "3000"
npm run dev
```

Use `npm ci` instead when installing from a valid committed npm lockfile. Configure the frontend authentication settings required by the selected environment.

### 4. Optional telemetry gateway

From the repository root, open another PowerShell terminal:

```powershell
cd deploy\gateway
..\..\.venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 9000
```

Configure the gateway destination and device-ingestion credentials before starting telemetry. Follow the firmware configuration in the checkout and start Wokwi through VS Code. A successful Wi-Fi connection is not proof of successful ingestion; check the API response and persisted records.

### 5. Optional MEYPPORUL research configuration

Use only an approved model artifact with a verified checksum and a compatible dependency environment. The archived research model was tested with scikit-learn 1.8.0. Configure `MEYPPORUL_MODEL_PATH` to the trusted artifact if required by the checkout, before starting the backend.

Never deserialize untrusted joblib or pickle files. Research binaries and runtime investigation records should remain outside the public repository unless explicitly reviewed and approved for distribution.

### Service checks

| Service | Local address / endpoint |
| --- | --- |
| Frontend | `http://localhost:3000` |
| Backend liveness | `http://127.0.0.1:8000/api/health` |
| Database readiness | `http://127.0.0.1:8000/api/ready` |
| Telemetry gateway | Port `9000` |
| Research workspace | `/meypporul` in the configured frontend |

Check both liveness and database readiness. A healthy HTTP process alone does not establish that the full telemetry or investigation workflow is functional.

## Security and responsible AI

PredictIQ is designed as advisory decision support, not a safety-critical control system.

- Keep database passwords, API keys, device credentials, and application secrets in authorized configuration stores.
- Enforce server-side authentication, organization-scoped access, and payload validation.
- Distinguish measured, simulated, manually entered, and generated information.
- Preserve original evidence and model provenance; never treat generated text as a sensor measurement.
- Explicitly acknowledge missing evidence and unsupported operating conditions.
- Do not fabricate failure probabilities, maintenance outcomes, or RUL estimates.
- Use human review for consequential maintenance decisions and preserve independent safety mechanisms.

The standalone statistical model is designed to operate without an external inference API. The connected application and optional Gemini service have different network and privacy dependencies. A complete isolated deployment requires separate security and operational validation.

## Validation and testing

Evaluate changes using repeatable tests and observable system behavior:

```powershell
# From the repository root, using the configured environment
.\.venv\Scripts\python.exe -m pytest backend/tests -q

# From the frontend directory
cd frontend
npm run build
```

Run the lint, type-checking, and other test scripts declared in the current package manifests. Use an isolated test database where appropriate.

An end-to-end acceptance check should confirm telemetry generation, authorized ingestion, persistence, API retrieval, dashboard updates, condition assessment, and alert behavior. Research validation should additionally check model identity, input schema, accepted and deferred cases, evidence provenance, and investigation persistence. Historical test results are not a substitute for checks against the current revision.

## Development roadmap

| Direction | Planned work |
| --- | --- |
| Physical validation | Instrument a controlled motor test bench, use calibrated reference sensors, and collect labeled operating and measurement-fault data. |
| Diagnostic modeling | Compare stronger temporal and contextual baselines, improve measurement integrity assessment, and evaluate under independent operating conditions. |
| Edge intelligence | Qualify compact models for target devices and benchmark end-to-end latency, memory, energy use, and reliability. |
| Local infrastructure | Develop isolated on-premises acquisition, inference, persistence, access control, and audit workflows. |
| Technician feedback | Explore local multilingual speech recognition, structured reporting, readback, correction, and human confirmation. |
| Maintenance intelligence | Extend evidence-linked maintenance records, role-based alert escalation, historical analytics, and controlled model refinement. |
| Economic validation | Measure verification burden, technician time, diagnostic risk, and total cost per resolved investigation against strong baselines. |

## Project ownership

**Rishi V** — Developer and project lead.

PredictIQ is an ongoing engineering and applied AI research project focused on trustworthy industrial monitoring, evidence-aware diagnostics, and practical maintenance intelligence.

**Repository:** [kit29-25bad132/PredictIQ](https://github.com/kit29-25bad132/PredictIQ)

Use the repository's applicable license and contribution guidelines. Report reproducible issues without including credentials, private telemetry, or sensitive deployment configuration.

---

<p align="center">
  <strong>PredictIQ · MEYPPORUL</strong><br/>
  <em>Understand the machine. Question the evidence. Make informed decisions.</em>
</p>
