# SuperPath – Digital Superannuation Member Platform

**SuperPath** is a full-stack portfolio project that demonstrates how modern web technologies can improve the way members manage and understand their superannuation information.

The platform allows members to view their superannuation account information, track contributions and fees, estimate their retirement savings, and import information from superannuation statements in PDF format.

A key feature is **Superannuation Statement Intelligence**: members can upload a PDF statement, automatically extract relevant financial information, review and correct the extracted data, and confirm it before saving it to the database.

The project focuses on combining a user-friendly interface with reliable backend services, data validation, and secure document processing.

![The account page](super-path-fe/docs/screenshots/dashboard.png)

## Quick Start

With Docker running:

```bash
docker compose up --build --wait
```

Open `http://localhost:3000` in Chrome or Firefox (Safari does not keep secure cookies over plain HTTP) and choose **Create an account**. It is free and needs only a username and a password. Do not use real personal details.

A new account is empty. To fill it, open **Statements** and upload `super-path-be/samples/synthetic-statement-2025-h2.pdf`.

To see the administration pages, create the demo administrators with a password of your choice, then sign in as `admin-synthetic`:

```bash
docker compose exec -e DEMO_PASSWORD='<your password>' api python src/manage.py seed_admins
```

`docker compose down --volumes` removes everything. Set `WEB_PORT` if port 3000 is taken.

To put it on a public server, follow the [deployment guide](docs/deployment.md).

To work on the code, follow the README of [the back end](super-path-be/README.md) and [the front end](super-path-fe/README.md).

## Key Features

### 1. Member Dashboard
- Create a free account with a username and password.
- View current superannuation account balance.
- Track employer contributions and investment earnings.
- Review fees and insurance premiums.
- See a summary of account activity.

### 2. Superannuation Statement Import
- Upload superannuation statements in PDF format.
- Extract relevant information, such as fund name, statement period, opening balance, closing balance, contributions, fees, and transactions.
- Validate extracted information and identify potential errors.
- Review and edit extracted data before confirmation.
- Save confirmed information to the database.

### 3. Retirement Savings Calculator
- Estimate future superannuation savings.
- Adjust assumptions such as salary, contributions, investment returns, and retirement age.
- Compare different retirement scenarios.

### 4. Account and Transaction Management
- View account information and transaction history.
- Filter transactions by date and category.
- Track changes to imported statement information.

### 5. Administrative Dashboard
- Review uploaded documents and import statuses.
- Monitor failed or incomplete imports.
- View processing history and audit records.

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Backend | Python, Django REST Framework |
| Database | PostgreSQL |
| PDF Processing | pdfplumber |
| API | RESTful APIs |
| Testing | Django test runner, Vitest, Testing Library |
| Development | Docker, Git, GitHub Actions |

## System Architecture

The application follows a frontend–backend architecture:

1. **React frontend:** Provides the member interface for managing accounts and uploading statements.
2. **Django REST Framework:** Handles authentication, business logic, API requests, and data management.
3. **PDF processing service:** Extracts text and financial information from uploaded statements.
4. **Validation layer:** Normalises and validates extracted information before it can be saved.
5. **PostgreSQL:** Stores member accounts, statements, transactions, and import history.

## Engineering Focus

This project demonstrates practical software engineering skills in:

- Full-stack application development.
- Python backend development and REST API design.
- React and TypeScript frontend development.
- PDF document processing and data extraction.
- Data validation and error handling.
- Database design and data integrity.
- Automated testing and maintainable code architecture.
- Container images for the web app, the API and the import worker.

## Repository Structure

The front end and back end live in this repository as separate projects, each with its own dependencies, tests and CI workflow:

- [`super-path-fe/`](super-path-fe/README.md): Next.js, React, TypeScript, Tailwind CSS, and Shadcn UI. The Next.js server handles sign-in.
- [`super-path-be/`](super-path-be/README.md): Django REST Framework and PostgreSQL.
- [Architecture](docs/architecture.md): project boundaries, API contracts, JWT, UUIDs, and ACL rules.
- [Data flow](super-path-be/docs/architecture.md) and [API examples](super-path-be/docs/api-examples.md)
- [Demo script](super-path-fe/docs/demo.md) and [known limitations](super-path-fe/docs/known-limitations.md)

## Planning and Agent Workflows

- [Implementation plan](docs/plans/implementation-plan.md)
- [MVP acceptance criteria](docs/plans/mvp-acceptance.md)
- [Statement import workflow](.claude/skills/statement-import/SKILL.md)
- [Full-stack feature workflow](.claude/skills/full-stack-feature/SKILL.md)
- [Portfolio verification workflow](.claude/skills/portfolio-verification/SKILL.md)

Repository-wide coding and delivery guidance is maintained in [.claude/AGENTS.md](.claude/AGENTS.md).

## Important Note

SuperPath is an independent portfolio project built for demonstration and learning purposes. It uses synthetic member information and sample superannuation statements. It is not affiliated with any superannuation fund or financial services provider and does not provide financial advice.

---

**Project Goal:** Demonstrate how software engineering skills can be applied to real-world financial services problems, with an emphasis on reliable backend development, practical frontend experiences, and accurate data processing.
