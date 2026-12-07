# Project Risk Register

This document tracks potential risks that could impact the project timeline, quality, or scope.

| Risk ID | Description | Probability | Impact | Mitigation Strategy | Owner | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R-01 | Backend API endpoints not ready for frontend integration | Medium | High | Use mocked data (JSON fixtures) for early frontend testing. | Team | Open |
| R-02 | Private claim evidence exposed to unauthorized users | Low | Critical | Implement strict role-based access control (RBAC) on the backend. | Backend | Open |
| R-03 | Candidate matching algorithm produces too many false positives | Medium | Medium | Set a strict confidence threshold and always keep manual keyword search available. | Matching | Open |
| R-04 | Team members face overlapping course deadlines | High | Medium | Hold weekly syncs to rebalance tasks and update issue assignments. | PM | Monitoring |
