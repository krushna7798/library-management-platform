# Enterprise Smart Library Management Platform

Full-stack Flask web application and automated DevOps delivery pipeline (Pytest, Flake8, Jenkins CI, Docker, and Kubernetes/Minikube).

## Project Architecture

```text
library-management-platform/
├── app/
│   ├── __init__.py                # Flask Application Factory
│   ├── models/
│   │   ├── book.py                # Book entity & validation
│   │   └── user.py                # User entity & role quotas
│   ├── routes/
│   │   ├── api.py                 # REST API endpoints (/api/*)
│   │   └── web.py                 # Web UI route (/)
│   ├── services/
│   │   └── library_service.py     # Business logic & circulation rules
│   ├── static/
│   │   ├── css/styles.css         # Responsive dashboard styles
│   │   └── js/app.js              # Interactive REST API frontend client
│   └── templates/
│       └── index.html             # Jinja2 dashboard UI
├── database/
│   └── db.py                      # Thread-safe in-memory data store with seeds
├── tests/
│   ├── test_user_service.py
│   ├── test_book_service.py
│   ├── test_borrow_return.py
│   └── test_api_endpoints.py
├── k8s/
│   ├── deployment.yaml            # 3 replicas, probes, RollingUpdate
│   └── service.yaml               # NodePort 30080
├── Dockerfile
├── .dockerignore
├── Jenkinsfile
├── requirements.txt
├── run.py
└── .gitignore
```

## Web Frontend Features

Open `http://localhost:5000/` after starting the server:
- **Overview Dashboard**: Live KPI metrics (titles, available copies, members, active loans), quick checkout widget, recent activity, and live `/api/health` indicator.
- **Book Catalog**: Live search by title, author, ISBN, or ID; stock meters & status badges; add new books; one-click checkout prefill.
- **Library Members**: View Student (max 3 loans) and Faculty (max 5 loans) accounts, quota progress bars, register new members, and delete members with active-loan protection.
- **Loans & Circulation**: Filter All / Active / Returned loans, checkout books, and return active loans.

## REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Web UI dashboard |
| `GET` | `/api/health` | Liveness & readiness health check |
| `GET` | `/api/stats` | Aggregated dashboard statistics |
| `GET` | `/api/books?q=<query>` | List or search books |
| `POST` | `/api/books` | Add a new book |
| `GET` | `/api/users` | List registered members |
| `POST` | `/api/users` | Register a member (`Student` or `Faculty`) |
| `GET` | `/api/users/<user_id>` | Fetch member details |
| `DELETE` | `/api/users/<user_id>` | Delete member (blocked if active loans exist) |
| `GET` | `/api/loans?status=<ACTIVE\|RETURNED>` | List circulation history |
| `POST` | `/api/borrow` | Checkout a book |
| `POST` | `/api/return` | Return an active loan |

## Quick Start (Local)

```bash
python3 -m venv venv
# Linux / macOS / WSL2
source venv/bin/activate
# Windows PowerShell
# .\venv\Scripts\Activate.ps1

pip install -r requirements.txt
python run.py
```

Visit `http://localhost:5000` in your browser.

## Testing & Linting

```bash
flake8 app/ database/ --count --select=E9,F63,F7,F82 --show-source --statistics
pytest -v --cov=app --cov-report=term-missing --junitxml=reports/test-results.xml tests/
```

## Docker

```bash
docker build -t library-management-platform:v1.0.0 .
docker run -d -p 5000:5000 --name library-container library-management-platform:v1.0.0
curl http://localhost:5000/api/health
```

## Kubernetes (Minikube)

```bash
minikube start --driver=docker
eval $(minikube docker-env)
docker build -t library-management-platform:v1.0.0 .
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
minikube service library-service --url
```
