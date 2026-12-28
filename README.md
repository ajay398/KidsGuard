# KidsGuard

A Parental Control and Child Safety Platform

## 1. Project Overview

KidsGuard is a parental control and child safety application designed to help parents understand and manage their children's digital activities with transparent permissions and responsible monitoring.

The platform aims to provide insights into application usage, screen time, browsing activity where technically supported, and digital safety controls.

The system is designed with privacy, security, transparency, and scalability in mind.

## 2. Problem Statement

Children spend a significant amount of time using smartphones, applications, and internet services.

Parents may find it difficult to understand their children's digital habits, manage screen time, and encourage safer internet usage.

KidsGuard aims to solve this problem by providing a centralized parental dashboard and a permission-based child device management system.

## 3. Objectives

- Help parents understand children's digital habits.
- Monitor application usage and screen time.
- Provide application-level usage reports.
- Support responsible website filtering where technically feasible.
- Allow parents to manage linked child devices.
- Protect user data using secure authentication and authorization.
- Maintain transparency regarding monitoring permissions.

## 4. Planned Features

### Parent Module

- Parent registration and authentication.
- Child profile management.
- Child device linking.
- Digital activity dashboard.
- Screen time reports.
- Most-used application reports.
- Website activity insights where supported.
- Device management.

### Child Device Module

- Device registration.
- Permission-based activity collection.
- Application usage tracking.
- Screen time tracking.
- Device synchronization.
- Transparent monitoring notifications.

### Administration Module

- User management.
- Device management.
- System monitoring.
- Security and audit logs.

## 5. Technology Stack

| Layer | Planned Technology |
|---|---|
| Backend | Python, Django |
| REST API | Django REST Framework |
| Database | PostgreSQL |
| Authentication | JWT, SimpleJWT |
| Parent Dashboard | HTML, CSS, JavaScript, Django Templates |
| Mobile Application | Flutter |
| Android Native Integration | Kotlin |
| Version Control | Git and GitHub |
| API Testing | Postman |
| Background Processing | Celery (planned) |
| Caching and Task Broker | Redis (planned) |

## 6. High-Level Architecture

The platform follows a modular monolithic architecture.

Major components:

- Parent Web Dashboard
- Child Mobile Application
- REST API
- Authentication and Authorization
- Activity Monitoring Module
- Device Management Module
- Reporting Module
- PostgreSQL Database

The architecture allows modules to evolve independently while remaining part of a unified backend application.

## 7. Planned Project Structure

```text
kidsguard/
├── backend/
├── mobile/
├── docs/
├── tests/
├── .gitignore
└── README.md
```

This structure is planned and may evolve during development.

## 8. Privacy and Security

KidsGuard follows a transparent and permission-based monitoring approach.

- Explicit device permissions.
- Secure authentication.
- Role-based authorization.
- Responsible data collection.
- Data protection.
- No hidden surveillance.
- No collection of passwords or private message contents.

Monitoring capabilities depend on operating system permissions and platform restrictions.

## 9. Development Roadmap

- [x] Software Requirement Specification (SRS)
- [x] Software Architecture Design (SAD)
- [ ] Project Initialization
- [ ] Database Design
- [ ] Django Backend Setup
- [ ] Authentication and Authorization
- [ ] Parent and Child Management
- [ ] Device Management
- [ ] Activity Monitoring
- [ ] REST API Development
- [ ] Parent Dashboard Development
- [ ] Android Integration
- [ ] Testing and Deployment

## 10. Project Status

Currently in the planning and initial development stage.

The listed features and technologies represent the planned scope and may change during implementation.