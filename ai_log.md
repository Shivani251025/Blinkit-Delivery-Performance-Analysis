# AI Usage Log – Blinkit Delivery Performance Analysis

## 1. AI Usage

**Tool used:** ChatGPT

**Purpose:** To support project planning, SQL query debugging, Excel analysis, Tableau dashboard creation and report drafting.

### Example 1: SQL Query Assistance

**Task:** Review and correct SQL queries for delivery SLA analysis.

**Context:** The project uses simulated Blinkit order data with orders, dark stores and hour bands.

**Constraints:** Use the existing SQLite tables and exclude cancelled orders from SLA calculations.

**Format:** Provide corrected SQL queries with beginner-friendly explanations.

**Manual validation:** Query outputs were checked against expected record counts and project results.

### Example 2: Dashboard Assistance

**Task:** Build Tableau worksheets and a dashboard.

**Context:** The analysis includes daily compliance, cluster-time performance, category compliance, focus cells and KPI metrics.

**Constraints:** Use the project CSV files and Excel workbook.

**Format:** Give step-by-step Tableau instructions.

**Manual validation:** Chart values and KPI figures were checked against the exported project summaries.

## 2. AI Output Problems and Improvements

| First-draft problem | Improvement / correction |
|---|---|
| An initial category query referred to a products table that was not present in the database. | The query was revised to use the category field available in the orders table. |
| An initial cluster-band export did not contain all nine required columns. | The SQL query was revised to include all required fields, including rank_overall. |

## 3. Validation and Limitations

- AI was used as an assistance tool, not as a replacement for project analysis.
- SQL results were checked against expected order and store counts.
- SLA calculations used delivered orders only and the <=10-minute rule.
- Excel and Tableau figures were compared with exported summaries.
- The dataset is simulated; findings do not establish actual operational causes.
- Final conclusions and recommendations require validation against real operational data.

## 4. Final Review

**AI contribution:** Planning, debugging support, explanations and drafting assistance.

**Human contribution:** Running queries, checking outputs, preparing analysis, reviewing dashboard values and deciding the final findings.

**Important:** AI-generated content was treated as a draft and checked against project evidence.