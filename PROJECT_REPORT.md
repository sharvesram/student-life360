# PROJECT REPORT
## STUDENT LIFE360 – YOUR PERSONAL STUDENT LIFE MANAGER

### Abstract
Student Life360 is a responsive web application designed to help college students organize academic and personal responsibilities in one place. The application combines study planning, task management, calendar events, habit tracking, wellness records, expense tracking and progress analytics. It uses Python Flask for server-side routing, SQLite for persistent storage, HTML/CSS/JavaScript for the user interface and Chart.js/FullCalendar for visual analytics and scheduling.

### 1. Introduction
College students often manage classes, assignments, exams, health routines and personal expenses using separate tools. This can make it difficult to understand daily priorities and maintain consistent habits. Student Life360 provides a single dashboard to record and review these activities.

### 2. Problem statement
Students may forget deadlines, study inconsistently, overlook wellness routines and lose track of small daily expenses because information is scattered across notebooks and applications.

### 3. Objectives
- Provide one dashboard for academic and personal planning.
- Store tasks, subjects, habits, events, expenses and wellness readings.
- Help students monitor completion and progress.
- Provide calendar and chart-based visual summaries.
- Protect each user's records with account-based access and password hashing.

### 4. Proposed system
The user creates an account and signs in. Flask handles requests and validates submitted data. SQLAlchemy maps Python model classes to SQLite tables. The browser renders responsive pages and uses JavaScript to communicate with JSON endpoints. Chart.js displays study and wellness summaries, while FullCalendar displays user events.

### 5. Technologies
| Technology | Purpose |
|---|---|
| Python 3 | Main programming language |
| Flask | Web framework and routing |
| SQLite | Local persistent database |
| Flask-SQLAlchemy | Database ORM |
| HTML5 | Page structure |
| CSS3 | Responsive visual design |
| JavaScript | Interactive browser behavior |
| Chart.js | Analytics charts |
| FullCalendar | Calendar interface |
| Werkzeug | Secure password hashing |

### 6. Main modules
1. Authentication: registration, login and logout.
2. Dashboard: welcome message, task overview and daily completion.
3. Study planner: subjects and target/completed hours.
4. Tasks: add, edit, complete and delete tasks.
5. Health: daily water, sleep and exercise records.
6. Daily routine/habits: create habits and mark daily completion.
7. Calendar: add and remove scheduled events.
8. Finance: record expenses and review monthly totals.
9. Analytics: visualize subject and wellness records.
10. Profile: update the display name.

### 7. System design
**Browser → Flask routes/API → SQLAlchemy ORM → SQLite database**

The browser sends form or JSON data to Flask. The backend validates the input, checks the authenticated user, and persists the data. The page then refreshes or updates its interface.

### 8. Database design
- User: identity, email and password hash.
- Task: title, category, priority, due date and completion state.
- Subject: subject name, target hours and completed hours.
- Habit: habit name and creation date.
- HabitLog: habit, date and completion state.
- Expense: description, category, amount and date.
- Event: title, start/end date-time and category.
- HealthLog: date, water glasses, sleep hours and exercise minutes.

### 9. Security and validation
Passwords are hashed using Werkzeug. User-owned records are queried using the current session's user ID. Server-side checks reject missing titles, invalid dates and non-positive expense amounts. A production deployment should add CSRF protection, secure cookie settings, HTTPS, login rate limiting and a production WSGI server.

### 10. Testing
Functional tests should cover account creation, login/logout, CRUD operations, persistence after refresh, account data separation, date validation, habit toggling, calendar rendering and analytics loading. The included README contains a manual test checklist.

### 11. Limitations and future enhancements
Current version is a local educational project. Future work can include email/push reminders, recurring schedules, assignment file uploads, password reset, export to CSV/PDF, richer weekly reports, cloud hosting, mobile app support and automated unit/integration tests.

### 12. Conclusion
Student Life360 demonstrates how a Python web framework and relational database can be combined to create a practical student productivity tool. It brings multiple student-life activities into one interface and provides a foundation for future improvements.
