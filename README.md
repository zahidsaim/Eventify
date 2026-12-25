# Eventify
# Eventify – Everything Related to Events in One Place

## Project Overview

**Eventify** is a centralized event management platform where organizers, participants, and sponsors can interact.

The platform allows organizers to create and manage events, participants to discover and register for events, and sponsors to find events and apply for sponsorship opportunities.

## Technologies Used

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS |
| Backend | Python, Flask |
| Database | SQL |
| Version Control | Git and GitHub |

## User Roles

1. **Organizer:** Creates, updates, publishes, and manages events. Organizers can also manage sponsorship packages and monitor event analytics.
2. **Participant:** Browses events, searches using filters, registers for events, and tracks booking status.
3. **Sponsor:** Browses published events, views sponsorship packages, and applies for sponsorship.

## Core Features

### 1. Event Creation and Management
- Create new events.
- Update event information.
- Publish and cancel events.
- Manage event status: Draft, Published, Cancelled, and Completed.

### 2. Event Browsing and Search
- Browse published events.
- Search by event name.
- Filter by category, date, and location.
- View event details, registration fees, and available seats.

### 3. Online Event Registration
- Register for events.
- Select the number of seats.
- Check seat availability.
- Track registration status.

### 4. Sponsor Management
- Browse published events.
- View available sponsorship packages.
- Apply for sponsorship.
- Track application approval or rejection.

### 5. Sponsorship Packages
- Create Bronze, Silver, and Gold packages.
- Set package prices and benefits.
- Define available sponsorship slots.
- Automatically prevent applications when packages are sold out.

### 6. Participant Booking Status
- View personal bookings.
- Check booking ID and booking date.
- Track registration status.

### 7. Organizer Dashboard and Analytics
- View total created events.
- Monitor event registrations.
- Track revenue from paid registrations.
- View registration statistics and graphical reports.

### 8. Notification System
- Notify users about event updates and cancellations.
- Notify participants about registration confirmations.
- Notify sponsors about application decisions.
- Track read and unread notifications.

### 9. Feedback and Rating
- Submit feedback after completed events.
- Rate events from 1 to 5.
- Write optional comments.
- View event feedback and average ratings.

## Team Members

| Name | Student ID |
|---|---|
| Shafiul Zahid Saim | 22201082 |
| Md. Galib Hasan | 23301123 |
| Tahmid Al Towhid | 23301343 |

## Project Structure

```text
Eventify/
│
├── app.py
├── config.py
├── requirements.txt
│
├── database/
│   └── schema.sql
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── organizer/
│   ├── participant/
│   └── sponsor/
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── routes/
│   ├── auth.py
│   ├── events.py
│   ├── registrations.py
│   ├── sponsors.py
│   └── notifications.py
│
└── README.md
```

*Note: This is the proposed project structure. It can be adjusted during development.*

## Getting Started

### 1. Clone the Repository

```bash
git clone <repository-url>
```

### 2. Navigate to the Project Directory

```bash
cd Eventify
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Database

- Create the required SQL database.
- Import the database schema.
- Configure database connection settings.

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser at:

```text
http://127.0.0.1:5000/
```

## GitHub Collaboration Workflow

We use Git and GitHub to manage team development.

### Branch Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable and integrated project |
| `auth` | User authentication |
| `events` | Event creation and management |
| `registration` | Online event registration |
| `sponsors` | Sponsor management |
| `packages` | Sponsorship packages |
| `dashboard` | Organizer dashboard and analytics |
| `notifications` | Notification system |
| `feedback` | Feedback and rating |

### Development Process

1. Clone the GitHub repository.
2. Switch to your assigned feature branch.
3. Develop your assigned feature.
4. Test your code.
5. Commit your changes.
6. Push your branch to GitHub.
7. Create a Pull Request.
8. Review and merge completed features into `main`.

### Important Git Commands

```bash
# Clone repository
git clone <repository-url>

# Check current branch
git branch

# Create a new feature branch
git checkout -b feature-name

# Check modified files
git status

# Stage changes
git add .

# Commit changes
git commit -m "Describe your changes"

# Push branch
git push origin feature-name

# Update main branch
git checkout main
git pull origin main

# Merge main into your feature branch
git checkout feature-name
git merge main
```

## Collaboration Rules

- Do not directly push unfinished code to `main`.
- Every developer should work on their assigned feature.
- Pull the latest changes before starting new development.
- Use meaningful commit messages.
- Test features before creating Pull Requests.
- Discuss changes to shared files with teammates.
- Review code before merging into `main`.

## Project Goal

The goal of Eventify is to provide a centralized platform that simplifies event discovery, registration, event management, and sponsorship management through a database-driven web application.

---

**Eventify – Everything Related to Events in One Place.**
