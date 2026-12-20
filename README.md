# MargRakshak
### AI-Based Traffic Risk Intelligence & Police Deployment Decision Support for Nagpur City

<p align="center">
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react" alt="React 19" />
  <img src="https://img.shields.io/badge/TypeScript-5.8-3178C6?style=for-the-badge&logo=typescript" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Vite-6-646CFF?style=for-the-badge&logo=vite" alt="Vite" />
  <img src="https://img.shields.io/badge/AI-Assisted%20Decision%20Support-16845b?style=for-the-badge" alt="AI-assisted decision support" />
  <img src="https://img.shields.io/badge/Status-Prototype-e87524?style=for-the-badge" alt="Prototype" />
</p>

<p align="center">
  <strong>Smarter traffic intelligence. Better-informed response. Safer journeys.</strong>
  <br />
  A civic technology concept designed around the traffic and operational needs of Nagpur City.
</p>

<p align="center">
  <img src="public/images/hero/hero.jpg" alt="MargRakshak application preview" width="100%" />
</p>

---

## 1. Overview

**MargRakshak** is an AI-assisted traffic risk intelligence and police deployment decision-support platform designed to help authorized personnel understand changing road conditions, identify high-priority locations and assess where field coverage may be insufficient.

Traffic risk is dynamic. Congestion, collisions, road obstructions, weather, public events and changing traffic patterns can quickly alter the situation at a junction or road stretch. MargRakshak brings these signals into a unified operational workflow through:

- A location-based city intelligence map and risk heatmap.
- Junction and road-stretch risk ranking.
- Citizen incident reporting and feedback.
- Police roster and field-status visibility.
- AI-assisted risk assessment and deployment proposals.
- Human review, approval and decision tracking.

> **Core principle: AI recommends. Authorized officers decide.**
>
> MargRakshak is a decision-support system, not an autonomous dispatch authority. Final operational decisions remain with authorized personnel and established emergency-response procedures.

## 2. The Problem

Traffic and public-safety teams need to make decisions with incomplete, changing information and limited field resources. A location that is usually manageable may become a priority due to a collision, sudden congestion, a blocked road, adverse weather or a public event.

Decision-makers need to know:

1. Which locations currently need the most attention?
2. What factors are contributing to a location's risk?
3. Are high-priority locations adequately covered?
4. Which available personnel could be considered for redeployment?
5. How should the operational picture change after a new incident or field update?

MargRakshak aims to connect these questions in one map-led command workflow.

## 3. Goals and Expected Value

| Goal | Platform capability |
|---|---|
| Identify priority locations | Location-level risk scoring and hotspot ranking |
| Improve situational awareness | Map-based view of risk, incidents and field coverage |
| Surface coverage gaps | Compare location priority with current deployment status |
| Support resource allocation | Explainable deployment and redeployment proposals |
| React to new information | Reassess affected locations when new signals arrive |
| Maintain accountability | Accept, modify or reject proposals with a recorded decision |
| Include citizens | Public incident reporting and feedback |

The expected value is clearer prioritization, improved visibility of coverage gaps and a more structured response workflow. Actual operational impact must be established through local validation and an approved pilot.

## 4. Users and Role-Based Access

```mermaid
flowchart TB
    P["MargRakshak Platform"]
    P --> C["Citizen Experience"]
    P --> O["Command Centre / Control Room"]
    P --> F["Field Traffic Officer"]
    P --> A["Senior Administrator"]

    C --> C1["Public information"]
    C --> C2["Incident reporting"]
    C --> C3["Citizen feedback"]

    O --> O1["City intelligence map"]
    O --> O2["Junction risk ranking"]
    O --> O3["Roster and report review"]
    O --> O4["AI deployment proposals"]

    F --> F1["Duty schedule"]
    F --> F2["Current deployment"]
    F --> F3["Field updates and notifications"]

    A --> A1["Authorized administration"]
    A --> A2["Staff and access oversight"]
```

| Role | Intended access |
|---|---|
| Citizen | Public pages, incident reporting and feedback; no staff login required |
| Control-room operator | Command dashboard, risk map, roster, report review and deployment proposals |
| Police officer | Personal duty schedule, current deployment, relevant incidents and command updates |
| Senior administrator | Authorized administrative and access-management functions |

Operational routes and data must be protected with server-side authorization. Hiding a login button from public navigation is not a security control by itself.

## 5. System Architecture

The application is organized into three experience areas supported by shared application services.

```mermaid
flowchart TB
    subgraph USERS["User Experience"]
      CIT["Citizen pages"]
      CMD["Command dashboard"]
      OFF["Officer portal"]
      ADM["Administrator access"]
    end

    subgraph FRONTEND["Frontend Application"]
      ROUTE["App routing"]
      STATE["Shared application state"]
      AUTH["Staff authentication and role checks"]
      REPORT["Incident and feedback workflows"]
      MAP["Map and hotspot views"]
      OPS["Roster, report review and AI proposal views"]
    end

    subgraph SERVICES["Shared Services and Integrations"]
      CITY["Nagpur location / demo data"]
      MAPAPI["Map and routing services"]
      WEATHER["Weather provider"]
      FIREBASE["Firebase services"]
      MEDIA["Evidence media storage"]
      AI["Risk prediction service (prototype / integration)"]
    end

    CIT --> ROUTE
    CMD --> ROUTE
    OFF --> ROUTE
    ADM --> ROUTE
    ROUTE --> STATE
    ROUTE --> AUTH
    ROUTE --> REPORT
    ROUTE --> MAP
    ROUTE --> OPS
    STATE <--> CITY
    AUTH <--> FIREBASE
    REPORT <--> FIREBASE
    REPORT <--> MEDIA
    MAP <--> MAPAPI
    STATE <--> WEATHER
    OPS <--> AI
```

The diagram is a logical architecture. Actual live integrations and AI-service availability should be confirmed against the current environment and source code.

### Main modules

| Module | Responsibility |
|---|---|
| Shared services | Application state, routing, authentication, city data and external service access |
| Citizen experience | Public information, incident submission and feedback |
| Command operations | City map, risk ranking, roster, report review and AI proposals |
| Field response | Officer portal, assignment information and field-status updates |
| Intelligence layer | Risk assessment, hotspot prioritization and coverage analysis |

## 6. Core Features

### 6.1 City Intelligence Map

The map is the main situational-awareness interface. It is intended to display Nagpur locations with a color-coded risk layer and supporting operational context.

| Risk level | Illustrative score | Interpretation |
|---|---:|---|
| Low | 0–30 | Routine monitoring |
| Moderate | 31–55 | Monitor conditions and changes |
| High | 56–75 | Prioritized attention may be required |
| Critical | 76–100 | Urgent review by authorized personnel |

These are initial prototype thresholds. They must be calibrated using validated local observations and operational feedback.

### 6.2 Junction Risk Ranking

Authorized users can compare locations, search for a junction and filter by zone. Each location should expose its risk score, level, last-updated time and contributing factors.

Potential signals include traffic density, congestion, average speed, recent incidents, road obstructions, weather, roadwork, time of day and public events.

### 6.3 Citizen Incident Reporting

Citizens can submit a report with details such as incident category, location, time, description and supporting media. Reports should enter a review queue and remain unverified until reviewed.

Automated checks may flag duplicates, incomplete submissions or suspicious media. An automated flag must not, by itself, be treated as proof that a report is false.

### 6.4 Police Roster and Officer Portal

The command view provides an overview of personnel availability and assignments. The officer portal is intended to show the individual's duty schedule, current deployment, relevant incidents and command-center notifications.

### 6.5 AI-Based Deployment Proposals

The system combines location priority with operational constraints to generate proposals for an authorized officer to review. A proposal should explain why the location is prioritized, what resource is suggested and which data timestamp was considered.

## 7. AI / ML Approach

MargRakshak separates **risk prediction** from **deployment optimization**. The ML model estimates location risk; a separate decision-support layer considers staffing, coverage and operational constraints.

```mermaid
flowchart TD
    A["Historical and current location data"] --> B["Validation and preprocessing"]
    B --> C["Feature engineering"]
    C --> D["Trained risk prediction model"]
    D --> E["Risk score: 0–100"]
    E --> F["Risk category and contributing factors"]
    F --> G["Hotspot ranking"]
    G --> H["Coverage-gap analysis"]
    H --> I["Deployment optimization"]
    I --> J["Explainable proposal"]
    J --> K["Authorized officer review"]
    K -->|Accept or modify| L["Approved field assignment"]
    K -->|Reject| M["Record decision and reason"]
    L --> N["Field feedback"]
    M --> N
    N --> B
```

### 7.1 Candidate models

- **Random Forest:** practical baseline for nonlinear relationships in tabular data.
- **XGBoost:** candidate model for stronger tabular prediction after validation and tuning.
- **Future research:** graph-based or spatiotemporal models could represent connected road segments and changing traffic patterns.

The final model should be selected based on evaluation results rather than model popularity.

### 7.2 Feature groups

| Group | Example features |
|---|---|
| Location | `location_id`, `zone`, `junction_type`, latitude, longitude |
| Time | timestamp, hour, weekday, month, weekend, rush hour, night |
| Traffic | traffic density, average speed, congestion level |
| Road context | weather, obstruction, roadwork, road condition |
| Incident context | incident count, incident type, reported severity |
| Event context | public event or festival indicator |
| Operations | available personnel, deployed personnel, coverage status |

Only use fields that can be collected or generated consistently. Distinguish measured, reported, inferred and synthetic values.

### 7.3 Training versus inference

Training data is used to fit and evaluate the model. Current traffic, incident and contextual data is passed to the trained model to produce a fresh prediction.

**A new incident does not automatically require model retraining.** It can update the current location state and trigger inference using the existing trained model. Retraining should be a controlled maintenance activity using sufficient reviewed data.

For a prototype, public reference data and clearly labelled synthetic operational records can support demonstrations. Synthetic records must never be presented as verified Nagpur traffic or police records.

### 7.4 Model evaluation

Recommended evaluation measures include:

- Classification: precision, recall, F1-score and confusion matrix.
- Continuous risk score: MAE and RMSE, where applicable.
- Operational usefulness: hotspot detection quality, false-alert frequency and coverage-gap detection.
- Validation: held-out and time-based testing to reduce data leakage.

A strong model metric alone does not prove public-safety effectiveness. Local calibration and operational review are essential.

## 8. Incident-to-Response Workflow

```mermaid
sequenceDiagram
    actor Citizen
    participant UI as Citizen Interface
    participant API as Application Services
    participant DB as Data Store
    participant AI as Risk Engine
    participant OPS as Coverage and Deployment Engine
    actor Officer as Command Officer
    participant Field as Officer Portal

    Citizen->>UI: Submit incident report
    UI->>API: Send report and location
    API->>DB: Store report as pending review
    API-->>UI: Acknowledge submission
    Officer->>API: Review and verify report
    API->>DB: Update report status
    API->>AI: Refresh affected location features
    AI-->>API: Return updated risk estimate
    API->>OPS: Assess priority and field coverage
    OPS-->>API: Return explainable proposal
    API-->>Officer: Present proposal for review
    Officer->>API: Accept, modify or reject
    API->>DB: Record decision and assignment
    API-->>Field: Notify relevant personnel
    Field-->>API: Return field-status update
    API-->>UI: Refresh operational views
```

### Dynamic update loop

```mermaid
flowchart LR
    A["Routine monitoring"] --> B{"New signal?"}
    B -->|No| A
    B -->|Incident, congestion, obstruction or weather| C["Validate and update location state"]
    C --> D["Recalculate risk"]
    D --> E["Recheck field coverage"]
    E --> F["Generate proposal if warranted"]
    F --> G["Officer review"]
    G --> H["Approved response and field update"]
    H --> A
```

If a live feed is unavailable, the prototype can demonstrate this workflow using controlled simulated events, clearly labelled as simulated.

## 9. Deployment Decision Support

Risk is only one input to a deployment decision. A useful proposal also considers personnel availability, existing assignments, current coverage, location priority, travel distance or time (if reliable), shift constraints and the impact of moving personnel away from another location.

```mermaid
flowchart TD
    A["Ranked locations"] --> C["Prioritize coverage gaps"]
    B["Roster and personnel availability"] --> D["Eligible resource set"]
    C --> E["Deployment decision-support logic"]
    D --> E
    F["Distance, travel and duty constraints"] --> E
    E --> G["Candidate deployment options"]
    G --> H["Explain trade-offs and expected coverage"]
    H --> I["Command officer decision"]
    I -->|Approve| J["Assignment issued"]
    I -->|Modify| K["Revised assignment"]
    I -->|Decline| L["Decision logged"]
```

MargRakshak should display assumptions and limitations with each proposal. It must not autonomously dispatch personnel or override command authority.

## 10. Data Strategy

| Data category | Intended use | Important limitation |
|---|---|---|
| Nagpur road and junction geography | Map locations, road segments and zones | Verify coordinates and naming |
| Public road-safety statistics | Background patterns and context | Often aggregated; may not support hourly junction prediction |
| Other-city traffic datasets | Baseline experimentation | Not a substitute for Nagpur ground truth |
| Weather information | Context for changing road conditions | Preserve source and observation time |
| Citizen reports | Incident signals and feedback | Require review and duplicate handling |
| Police roster and field status | Coverage analysis | Authorized, access-controlled data only |
| Synthetic prototype data | End-to-end demonstration | Must be clearly labelled as synthetic |

### Data quality principles

1. Preserve source and timestamp for each observation.
2. Distinguish measured, reported, inferred and synthetic values.
3. Validate coordinates and normalize location identifiers.
4. Handle missing values explicitly.
5. Prevent future information from leaking into historical training features.
6. Protect personal and operationally sensitive information.
7. Record model version, input snapshot and recommendation decision.

## 11. Technology Stack

The current application is organized around a React and TypeScript frontend. The exact integration status of each external service should be checked against environment configuration and implementation.

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 19, TypeScript 5.8 | Citizen, command and officer interfaces |
| Build tooling | Vite 6 | Development and production builds |
| Styling | Tailwind CSS | Responsive interface styling |
| Maps | Leaflet | Geographic visualization |
| Icons | Lucide | Interface icons |
| Authentication / data integration | Firebase-ready integration | Staff access and application data |
| Evidence media | Cloudinary integration support | Incident media handling |
| ML prototype | Python, scikit-learn / XGBoost (candidate) | Risk prediction experiments |

## 12. Project Structure

The following is a logical overview; the actual repository may contain additional files and modules.

```text
MargRakshak/
├── public/
│   └── images/
├── src/
│   ├── App.tsx
│   ├── components/
│   │   ├── command/
│   │   ├── map/
│   │   ├── officer/
│   │   └── public/
│   ├── context/
│   ├── data/
│   ├── services/
│   └── types/
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
├── MARGRAKSHAK_BACKEND_SETUP.md
└── README.md
```

## 13. Getting Started

### Prerequisites

- Node.js compatible with the project dependencies.
- npm (or the package manager used by the repository).
- Firebase and Cloudinary configuration if those integrations are enabled.

### Run locally

```bash
# Clone the repository
git clone https://github.com/Aafreen-Khan7/MargRakshak.git
cd MargRakshak

# Install dependencies
npm install

# Start the development server
npm run dev
```

### Build and preview

```bash
npm run build
npm run preview
```

### Environment configuration

Create a local `.env` file using the variable names expected by the application. Example placeholders:

```env
VITE_FIREBASE_API_KEY=
VITE_FIREBASE_AUTH_DOMAIN=
VITE_FIREBASE_PROJECT_ID=
VITE_FIREBASE_DATABASE_URL=

VITE_CLOUDINARY_CLOUD_NAME=
VITE_CLOUDINARY_UPLOAD_PRESET=
```

Never commit real API keys, service credentials or secrets. Refer to `MARGRAKSHAK_BACKEND_SETUP.md` for additional setup guidance where applicable.

## 14. Prototype Staff Login Credentials

The following accounts are provided for **local prototype demonstration and testing only**.

> [!WARNING]
> **These are demo credentials, not production secrets.** This README is in a public repository, so anyone who can view the repository can see these values. Use them only if the connected prototype environment is intentionally configured for public demo access. Before any real deployment, replace these accounts and passwords, remove them from the README and source code, and configure unique credentials through a secure authentication provider. Never use these credentials for real police or administrative access.

| Portal | Service ID | Demo password | Application role |
|---|---|---|---|
| Command Centre / Control Room | `NTP-CTL-401` | `MargRakshak@Ctl401` | `control_room_operator` |
| Field Traffic Officer | `MR-104` | `MargRakshak@MR104` | `police_officer` |
| Senior Administrator | `NTP-ADMIN-01` | `MargRakshak@Admin01` | `admin` |

Authentication and role authorization must be enforced by a trusted identity provider or backend. Client-side route hiding is not sufficient protection.

## 15. Security, Privacy and Responsible Use

- **Role-based access:** protect command and officer functions with server-side authorization.
- **Least privilege:** expose only the information required for each role.
- **Data minimization:** avoid collecting unnecessary personal information.
- **Report verification:** citizen submissions remain unverified until reviewed.
- **Media caution:** automated media checks are signals, not final verdicts.
- **Audit trail:** record report status changes and accept / modify / reject decisions.
- **Model transparency:** show contributing factors, data timestamps and limitations.
- **Human oversight:** AI must not be the final authority for police deployment.
- **Secure configuration:** keep passwords, tokens and API secrets out of source control.
- **Responsible testing:** use anonymized, public or clearly labelled synthetic data.

## 16. Roadmap

| Area | Future enhancement |
|---|---|
| Data integration | Validated traffic sensors and authorized city data feeds |
| Model quality | Locally labelled data, calibration and temporal validation |
| Spatial intelligence | Road-network-aware and spatiotemporal modelling |
| Deployment planning | Constraint-aware optimization and scenario comparison |
| Incident verification | Duplicate detection and media triage with human review |
| Operational visibility | Reliable real-time updates and notification delivery |
| Evaluation | Approved pilot studies and measurable outcomes |
| Accessibility | Multilingual, mobile-first citizen reporting |

## 17. Measuring Success

Potential evaluation measures include:

- Precision and recall for identifying high-risk locations.
- Time taken to review and acknowledge an incident.
- Percentage of high-priority locations with visible coverage status.
- Number of proposals accepted, modified or rejected.
- Reasons recorded for officer overrides.
- Time between a verified update and refreshed risk assessment.
- False-alert frequency and duplicate-report rate.
- Feedback from intended operational users.

These measures should be assessed during controlled testing or an approved pilot with a documented baseline.

## 18. Demonstration Scenario

1. A citizen reports an obstruction or collision at a mapped location.
2. The report appears in the command dashboard for verification.
3. An authorized operator reviews the details and updates its status.
4. The affected location's feature set is refreshed and its risk estimate is recalculated.
5. The hotspot ranking and coverage analysis are updated.
6. MargRakshak presents a deployment proposal with reasons and constraints.
7. The authorized officer accepts, modifies or rejects the proposal.
8. The officer portal displays the approved assignment and receives status updates.

This scenario can be demonstrated with synthetic data. Simulated incidents, personnel and predictions must be labelled clearly.

## 19. Why MargRakshak?

MargRakshak is built around a practical idea: **the right information, at the right location, can help the right people make better-informed decisions.**

By bringing location intelligence, incident reporting, risk estimation, coverage analysis and human-reviewed deployment proposals into one workflow, the project explores how AI can support safer and more responsive urban traffic operations.

It does not replace on-ground expertise. It is designed to help make that expertise better informed.

---

<p align="center">
  <strong>MargRakshak</strong><br />
  Smarter traffic intelligence. Better-informed response. Safer journeys.<br />
  <em>Designed for the needs of Nagpur City.</em>
</p>
