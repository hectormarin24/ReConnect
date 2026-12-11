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

![Login screen](images/Login_page.png)
![Dashboard](images/user_dashboard.png)
![Contact management](images/contacts_page.png)
![Case management](images/cases_dashboard.png)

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

## CSC 191 Development Timeline

The following development roadmap is based on our Jira backlog, existing sprint assignments, and story point estimates. Remaining work from CSC 190 will carry over into CSC 191 as necessary.

| Sprint | Key Milestones | Remaining Estimated Story Points |
|---|---|---:|
| Sprint 4 | Complete global sidebar, page navigation, calendar interface, and to-do list interface | 9 |
| Sprint 5 | Complete account approval, administration, moderation logs, dashboard backend, and contact importing | 16 |
| Sprint 6 | Implement contact search, filtering, contact card functionality, manual and automatic case creation, email and WhatsApp integration, and incoming message dashboard | 42.5 |
| Sprint 7 | Implement calendar navigation, scheduled events, event details, and functionality testing | 10.5 |
| Sprint 8 | Complete to-do list dashboard and task creation functionality | 2.5 |
| Final Milestone (Proposed) | System integration testing, bug fixes, deployment, documentation, and client handoff | May 14th, 2027 |
| **Total Estimated Remaining Work** | | **80.5** |

### Timeline Notes

- Completed work items are excluded from the remaining story point totals.
- Work items without estimates are not included in the totals.
- Sprint assignments and estimates are sourced from the team's Jira backlog.
- The roadmap will be refined throughout CSC 191 based on development progress, team capacity, and client feedback.
- Final testing, deployment, and client handoff will be scheduled during CSC 191.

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
