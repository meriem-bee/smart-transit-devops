# smart-transit-devops

## Project Overview

Smart Transit is a microservices-based application for managing public transport bookings and ticket validation.

The project uses Docker, Docker Compose and PostgreSQL to run the application services in containers.

## Technologies

- Python
- FastAPI
- PostgreSQL 16
- Docker
- Docker Compose
- Kubernetes
- Jenkins

## Project Structure

smart-transit-devops/
├── booking-service/
├── validation-service/
├── db/
├── docker-compose.yml
├── .env.example
└── README.md

## Deployment with Docker Compose

### Prerequisites

- Docker Desktop
- Docker Compose V2

### 1. Configure environment variables

Create your local environment file:

```cmd
copy .env.example .env
```

Update the values in `.env` according to your local configuration.

Do not commit the `.env` file or expose passwords and secrets.

### 2. Build and start the application

```bash
docker compose up -d --build
```

### 3. Check container status

```bash
docker compose ps
```

The application runs three main containers:

- PostgreSQL
- Booking Service
- Validation Service

All containers should report a healthy status.

### 4. Access the services

- Booking Service: http://localhost:8001
- Booking API documentation: http://localhost:8001/docs
- Validation Service: http://localhost:8002
- Validation API documentation: http://localhost:8002/docs

### 5. Test the services

Check the health endpoints:

```bash
curl http://localhost:8001/health
curl http://localhost:8002/health
```

Check communication between the services:

```bash
docker compose exec validation-service python -c "import urllib.request; print(urllib.request.urlopen('http://booking-service:8000/health').read().decode())"
```

### 6. Stop the application

```bash
docker compose down
```

This stops and removes the containers and networks while preserving the PostgreSQL named volume.

To remove the database volume and its data as well:

```bash
docker compose down -v
```

**Warning:** This command permanently deletes the persisted database data.

## Student 3 — Docker and Containerization

My main responsibility was the containerization and Docker Compose configuration.

### Tasks completed

- Created and configured Dockerfiles for the Booking and Validation services.
- Used multi-stage Docker builds with Python slim images.
- Configured non-root users to improve container security.
- Added healthchecks and application version build arguments.
- Configured `.dockerignore` to exclude unnecessary files.
- Created `docker-compose.yml` to orchestrate the application services and PostgreSQL.
- Configured frontend and backend networks, including an internal backend network.
- Configured PostgreSQL persistent storage using a named volume.
- Added container healthchecks, service dependencies and resource limits.
- Built and published Docker images to Docker Hub.

### Docker Hub Images

- `smarttransitteam/booking-service:2-8d76754`
- `smarttransitteam/validation-service:2-8d76754`

### Validation and Security Tests

The following checks were performed:

- All three containers started successfully.
- All three containers reached a healthy status.
- Communication between Booking Service and Validation Service was verified.
- PostgreSQL data persisted after stopping and restarting the containers.
- Container execution as a non-root user was verified.
- Docker Scout was used to analyze image vulnerabilities.

Docker Scout reported no critical vulnerabilities and identified high-severity vulnerabilities that require future remediation.

## Team Collaboration

The Docker images and deployment configuration were shared with the team to support the Kubernetes deployment and CI/CD integration.