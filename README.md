
<!--
## Hi there 👋

**Jain-Karan/Jain-Karan** is a ✨ _special_ ✨ repository because its `README.md` (this file) appears on your GitHub profile.

Here are some ideas to get you started:

- 🔭 I’m currently working on ...
- 🌱 I’m currently learning ...
- 👯 I’m looking to collaborate on ...
- 🤔 I’m looking for help with ...
- 💬 Ask me about ...
- 📫 How to reach me: ...
- 😄 Pronouns: ...
- ⚡ Fun fact: ...
-->

# 👋 Hey there, I’m **Karan Jain**  
### AI Data Engineer • ML Practitioner • Backend Dev • Cloud & DevOps Explorer  
San Jose, CA · [Mail](mailto:karan.jain@sjsu.edu) · [LinkedIn](https://www.linkedin.com/in/Ja1nKaran) · [GitHub](https://github.com/Jain-Karan) · [Resume](https://github.com/Jain-Karan/Jain-Karan/releases/latest/download/resume.pdf)

---

##  About Me

I’m an **AI and data engineer** with six years at Ernst & Young LLP, embedded with enterprise clients in finance, insurance, telecom, oil & gas and real estate: building large‑scale data systems, automating workflows, and helping teams make better decisions with real‑time analytics. I came to San José State University for an **MS in Computer Science**, and I now build RAG, agent, evaluation and data-platform projects in the open.

I love working at the intersection of **big data, ML systems, backend engineering, and cloud infrastructure** — basically anywhere I can build something scalable, intelligent, and a little bit fun.

When I’m not coding, you’ll probably find me rock climbing, hiking or travelling.

---

##  Experience

### **Senior Technology Consultant, Ernst & Young LLP** (Hyderabad, India · Jul 2018 – Jul 2024)
- Developed **scalable ETL pipelines** with Airflow, Spark and Kafka → cut manual data processing by **80%**
- Automated data quality checks and monitoring with Airflow, Prometheus and Kibana → reduced discrepancies by **35%**
- Streamlined big‑data workflows on Hadoop and Spark → **40% faster queries**, **20% lower infra cost**, **99.9% accuracy**
- Turned raw data into clean, ML‑ready datasets with Spark and MLflow → **50% faster model training**, **15% better predictive accuracy**
- Automated processes across finance, insurance, oil & gas, telecom and real estate with C#, .NET, UiPath, ABBYY OCR and Azure DevOps → saved **4,000 hours a week** (100+ FTE)
- Built real‑time Power BI dashboards → improved decision‑making speed by **40%** across teams

### **Instructional Student Assistant, San José State University** (San Jose, CA · Feb 2025 – present)
- Support an information security course of **130+ students**: teaching help, grading and scheduling

### **Climbing Wall Assistant, Spartan Summit, SJSU** (San Jose, CA · Oct 2025 – present)
- Route-setting, belaying and daily operations for the climbing wall and bouldering area

---

##  Technical Toolkit

### **AI Engineering**
RAG · LangGraph · LangChain · MCP · Claude API · Azure AI Foundry · Langfuse · LLM evals & guardrails

### **Data Engineering**
Spark · Kafka · Airflow · Apache Iceberg · DuckDB · Hadoop · Hive · HBase · Cassandra · ScyllaDB · MongoDB · Power BI

### **Machine Learning**
PyTorch · TensorFlow · sklearn · MLflow · RL · RecSys · Fine‑tuning · LoRA‑PEFT

### **Backend & Automation**
Python · C# · .NET · Go · Rust · C++ · Node.js · Postgres · Redis · VB/VBA · UiPath · ABBYY

### **Frontend**
React · Svelte · Razor · HTML/CSS · JavaScript · TypeScript · jQuery

### **DevOps & Cloud**
Azure · AWS · Kubernetes · Docker · GitHub Actions · Azure DevOps · Prometheus

---

##  Projects

### Published

Each repo in this section has a seeded benchmark you can rerun, CI that gates on it, and a "how it got
here" log: the problems the benchmark surfaced, each fixed in its own pull request with a
regression test. The data is synthetic, and each README says what the numbers do and don't show.

####  [**EnterpriseRAGPlatform**](https://github.com/Jain-Karan/enterprise-rag-platform): multi-tenant retrieval
RAG service over **SharePoint, Confluence and S3**, with layout-aware chunking, hybrid **BM25 + vector** retrieval, reranking, per-tenant isolation, and generation through **LangChain** (Claude, Azure AI Foundry). Adding a source to a tenant is a YAML change, and `ragp onboard` benchmarks the tenant on day one.
- Layout-aware chunks kept the document's identity with **98.7%** of retrieved answers, versus **49.4%** for fixed windows
- Five ranking bugs found through benchmark misses ([issues](https://github.com/Jain-Karan/enterprise-rag-platform/issues?q=is%3Aissue)) took recall@5 from **88.4% to 98.7%** and MRR from **0.866 to 0.946**

####  [**AgenticWorkflowEngine**](https://github.com/Jain-Karan/agentic-workflow-engine): claims intake with a human in the loop
**LangGraph** agent that classifies, enriches and routes insurance claims through **MCP** tool servers for ERP and ticketing systems. It uses backoff, idempotency keys on every write, and an `interrupt()` approval gate on payouts over $1,000.
- 2,000-ticket backlog under injected API faults (429s, 503s, timeouts after commit): **0 duplicate payments**, **0 failed tickets**, **76.9%** handled with no human touch
- Found that retries were writing audit notes twice (**46 → 0**), made the fault benchmark reproducible, and calibrated classifier confidence so correct tickets stop bouncing to humans (**21.1% → 15.3%**), with confident-but-wrong held at 0

####  [**LLMEvalHarness**](https://github.com/Jain-Karan/llm-eval-harness): evals and a release gate for RAG apps
Per-tenant evaluation harness scoring **faithfulness, retrieval recall, correctness, abstention, PII leaks and cost per query**, with **LLM-as-judge**, response-boundary guardrails, **Langfuse** tracing, and a CI gate that blocks a release worse than production, overall or for any single tenant.
- Blocked an injected prompt regression affecting **21 of 117 answers (17.9%)**, with or without guardrails; a cost-optimized prompt passed at **-42.1%** cost per query with no metric moved
- Found that better guardrails were *hiding* the broken prompt from the gate (guarded output scored identically to production), and fixed it by gating on how often the guardrails fire

####  [**UnifiedIntegrationLayer**](https://github.com/Jain-Karan/unified-integration-layer): SAP, Salesforce, Kafka and vendor files onto Apache Iceberg
Declarative integration layer: each source is a YAML mapping onto one canonical customer/order model in **Apache Iceberg** (PyIceberg, DuckDB), with **source, canonical and sink contract tests** and a quarantine table for every rejected record.
- **158 of 158** injected defects quarantined with zero false rejects; **4,070 / 4,070** orders in the correct final state across late and redelivered Kafka events
- **77.2% less code per source** than equivalent hand-written pipelines (proven identical by tests); fixed a stale-write bug that left **334 of 1,447** streamed orders in an older state

####  [**ReconciliationEngine**](https://github.com/Jain-Karan/reconciliation-engine): ledger, processor and warehouse breaks by root cause
Three-way reconciliation in **PySpark** across a general ledger, a payment processor and a warehouse, with a daily **Structured Streaming** mode. Every item that doesn't tie out gets a root cause, the evidence behind it and the action that clears it.
- On **5M ledger records**, detected **37,812 of 37,813** injected breaks with **99.98%** root-cause accuracy, in under a minute on 2 vCPUs
- In a 100,000-sale replay, the daily mode surfaced breaks **15.5 days** before month-end close on average
- Found that nearest-in-time pairing was hiding real unsettled sales at volume, and fixed it by pairing only unique matches (hidden breaks **3 → 0**, false missing-settlement breaks **37 → 0**)

### Earlier work

####  [**Optimizing Recommender Systems with Reinforcement Learning**](https://github.com/Jain-Karan/recsysrl)
Recommender agents trained in **RecoGym** simulation and on Amazon Fashion reviews (**TensorFlow/Keras**), with agent and environment decoupled over a **Kafka, Airflow and Cassandra** pipeline.
- Best agent averaged a **0.186** simulated click‑through rate, versus **0.162** for a popularity baseline

####  [**Generating ML Models Using ML Models**](https://github.com/Jain-Karan/mlusingml)
**CycleGANs** trained on the convolution filters of two **PyTorch** CNNs, one for cats and one for the color black, generate the filters of a new CNN that recognizes black cats.
- **88% accuracy** without training on a single black cat image

####  [**Spatial Hashing Index using SQLite & H3**](https://github.com/Jain-Karan/spatialhashing)
Custom **SQLite extension in C** that brings Uber's **H3** hexagonal index into SQL queries, with a **Streamlit** map to explore the results.

####  **CaLLManac** (repo not public yet)
Terminal calendar and almanac in **Go** (charmbracelet), with a **LangChain** agent over **Pinecone** memory that turns goals into schedule recommendations.

### In progress and planned

Not published yet, so no results to claim. Progress is on the [project board](https://github.com/users/Jain-Karan/projects/5).

| Project | What it is | Status |
|---|---|---|
| **DeploymentObservabilityStack** | Prometheus, Grafana and OpenTelemetry template with freshness checks and alerts that separate data issues from infrastructure issues | Built, publishing next |
| **CustomerPortal** | White-label Next.js/TypeScript portal with SAML and OIDC SSO, role scoping and audit logging | Planned |
| **ConnectorFramework** | Salesforce, ServiceNow and Stripe connectors behind one interface, each exposed as an MCP server | Planned |
| **POCtoProductionAccelerator** | Service scaffold with CI, Terraform-provisioned Kubernetes deploys, secrets, health checks and rollback | Planned |
| **StreamingCDCPipeline** | Postgres and MySQL changes through Debezium and Kafka into Snowflake, with dbt models and data contracts | Planned |
| **UsageBillingService** | Usage metering and billing with idempotent Stripe webhooks and a Next.js dashboard | Planned |
| **VoiceAgentGateway** | Realtime voice agent over WebSockets with speech-to-text, turn management and text-to-speech | Planned |
| **FirmwareHILHarness** | Python/pytest hardware-in-the-loop tests for Zephyr firmware over BLE and UART | Planned |
| **EmbeddedCTestKit** | Host-side unit testing for C firmware with Unity, CMock, GoogleTest and sanitizers | Planned |

---

## Education

**San José State University** — MS Computer Science (Aug 2024 – Dec 2026)  
**Vellore Institute of Technology** — B.Tech Computer Science & Engineering (Jun 2014 – Jun 2018)

---

## What I’m Exploring Now
- Reinforcement learning for large‑scale personalization  
- Distributed ML systems  
- Rust for backend and systems programming  
- Smarter, more resilient data pipelines

---

## Let’s Connect

If you’re into data engineering, ML systems, distributed computing - feel free to reach out. Always happy to collaborate, learn, and build cool things.

