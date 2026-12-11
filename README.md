# ReConnect

**Relationship management built for nonprofit communities.**

CSC 190 / CSC 191 Senior Project · Tarbiya Institute

<!-- Replace with the team's actual logo before submission. -->
![ReConnect logo](images/ReConnect_Logo.png)


## Project synopsis

ReConnect is a nonprofit relationship management (PRM) desktop application designed for Tarbiya Institute. It aims to centralize contact information, communication, case management and follow-up activities so staff can maintain meaningful relationships with the communities they serve. Rather than relying on disconnected records and communication tools, ReConnect provides a shared workspace for organizing contacts and coordinating support. ReConnect centralizes communication through SMS and planned email integration, allowing staff to maintain relationships with community members without relying on separate communication platforms.

## Key features

The project scope includes the following features, with implementation and integration continuing in CSC 191:

| Feature | Purpose |
| --- | --- |
| Authentication and administration | Manage staff access and account approvals. |
| Dashboard | Provide an overview of important activities and records. |
| Contact management | Create, search, organize and update contact profiles. |
| Case management | Track cases, interactions and follow-ups. |
| Calendar and tasks | Coordinate upcoming activities and responsibilities. |
| SMS communication | Allow staff to communicate directly with contacts through Twilio SMS messaging and support SMS-based contact registration. |
| Email communication | Allow staff to send emails to contacts directly through ReConnect. Planned for CSC 191. |


## Technology stack

| Layer | Technology |
| --- | --- |
| Desktop interface | Python, PySide6, QSS |
| Backend API | FastAPI, Uvicorn |
| Database | MySQL |
| SMS integration | Twilio |
| Version control | Git, GitHub |
| Project management | Jira |

## Application preview

<!-- Add actual screenshots or approved prototypes to docs/images/ and uncomment the corresponding links. -->
![Login screen](images/Login_page.png)
![Dashboard](images/user_dashboard.png)
![Contact management](images/contacts_page.png)
![Case management](images/cases_dashboard.png)

*CSC 190 application screenshots and team logo to be inserted before submission.*

## System architecture

```mermaid
flowchart LR
    A[Staff desktop application] --> B[FastAPI backend]
    B --> C[(MySQL database)]
    B --> D[Twilio]
    D --> E[Community contacts]
    D -->|Incoming webhook| B
```

The diagram illustrates the intended high-level architecture.

### Entity relationship diagram

<!-- ![ReConnect ERD](docs/images/erd.png) -->

*Insert the team's actual ERD, verified against the SQL schema in `database/`, before submission.*

## CSC 191 development timeline

The following is a proposed Spring 2027 roadmap based on the known project scope. Sprint estimates and Jira issue references must be reconciled with the team's actual backlog before submission. These are planning estimates, not confirmed Jira commitments.

| Milestone | Target | Estimated duration | Expected deliverable |
| --- | --- | --- | --- |
| Authentication and administration | Weeks 1–2 | 2 weeks | Integrated login, account approval and access controls |
| Dashboard and contacts | Weeks 3–5 | 3 weeks | Connected dashboard, contact profiles, search and management (dashboard: DT-7) |
| Case management and follow-ups | Weeks 6–8 | 3 weeks | Persistent cases, interaction history and follow-up workflows |
| Calendar and tasks | Weeks 9–10 | 2 weeks | Integrated scheduling and task management |
| SMS integration | Weeks 11–12 | 2 weeks | Validated registration and messaging workflows |
| System testing and refinement | Weeks 13–14 | 2 weeks | Integration testing, bug fixes and stakeholder feedback |
| Deployment and handoff | Weeks 15–16 | 2 weeks | Release candidate, documentation and final demonstration |

## Developer instructions

> CSC 191 placeholder: expand onboarding, contribution guidelines, coding standards and branching conventions. Existing local development instructions are retained below.

### Local setup

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

For a new local database, run these SQL files in order:

1. `database/database.sql`
2. `database/registration_sessions.sql`
3. `database/registration_runtime.sql`

Run the desktop application:

```bash
python main.py
```

Run the backend:

```bash
python -m uvicorn backend.main:app --reload
```

Frontend styles are kept as QSS files in `frontend/resources/styles`. Load them with `frontend.style_loader.load_stylesheet`.

### SMS contact registration

Registration is enabled for one designated Twilio account and number.

Required environment settings:

```dotenv
DB_HOST=
DB_PORT=
DB_NAME=
DB_USER=
DB_PASSWORD=
TWILIO_ENCRYPTION_KEY=
TWILIO_WEBHOOK_BASE_URL=
REGISTRATION_TWILIO_ACCOUNT_ID=
REGISTRATION_PHONE_NUMBER=
```

`REGISTRATION_TWILIO_ACCOUNT_ID` is the numeric local `twilio_accounts.id`, not the Twilio Account SID.

Preserve `TWILIO_ENCRYPTION_KEY` after storing Twilio credentials.

Incoming webhook:

```http
POST /webhooks/twilio/incoming
```

Registration changes and the saved reply are committed together. Repeated processing of a message SID reuses the stored reply. Messages from one sender are processed one at a time; carrier delivery order is not guaranteed.

Twilio manages SMS opt-in/out/help responses. Application control-word handling must match the sender's Twilio configuration.

## Testing

> CSC 191 placeholder: document the complete test plan, unit tests, integration tests, acceptance criteria and test results.

Existing MySQL integration tests can be run with:

```bash
RUN_MYSQL_TESTS=1 python -m unittest discover -s tests -v
```

For PowerShell:

```powershell
$env:RUN_MYSQL_TESTS = "1"
python -m unittest discover -s tests -v
```

The tests create and delete a temporary database. The configured MySQL user needs permission to create and drop databases.

## Deployment

> CSC 191 placeholder: document production hosting, desktop application packaging, database provisioning, environment configuration, release procedures and maintenance.

## Security and privacy

ReConnect handles community contact information. Protect database credentials, restrict access to authorized users and avoid exposing personal information in screenshots or test data.

**Never commit `.env` or real credentials to the repository.**

## Acknowledgments

Developed as part of the CSC 190 / CSC 191 senior project sequence at California State University, Sacramento, for Tarbiya Institute.
