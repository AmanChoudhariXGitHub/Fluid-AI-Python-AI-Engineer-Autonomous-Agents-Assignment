# Sample API Responses

This document shows example responses from the Autonomous AI Agent API for different request types.

## Sample Request 1: Simple Business Proposal

### Request

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Create a business proposal for a mobile app development project. Budget is $150,000, timeline is 6 months, team size is 6 developers."
  }'
```

### Response

```json
{
  "document_type": "Business Proposal",
  "assumptions": [
    "Project uses Agile development methodology with 2-week sprints",
    "Team includes 1 Project Manager, 1 Tech Lead, 3 Senior Developers, 1 Junior Developer, plus QA resource",
    "Budget allocation: 60% Development, 20% Infrastructure, 15% Testing, 5% Documentation",
    "Target platform: iOS and Android",
    "Deliverables include native mobile apps with cloud backend",
    "Requirements gathering and design phase: 4 weeks, Development: 12 weeks, Testing and deployment: 2 weeks"
  ],
  "tasks": [
    "Executive Summary and Project Overview",
    "Technical Architecture and Platform Strategy",
    "Resource Allocation and Team Composition",
    "Detailed Project Timeline and Milestones",
    "Budget Breakdown and Cost Analysis",
    "Risk Assessment and Mitigation Strategy",
    "Expected ROI and Success Metrics",
    "Terms, Conditions, and Next Steps"
  ],
  "summary": "Successfully generated a Business Proposal with 8 executed tasks. Document is complete.",
  "document": "outputs/business_proposal_20240630_143022.docx",
  "success": true
}
```

## Sample Request 2: Complex Multi-Step Project

### Request

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "I need comprehensive documentation for our Q3 platform migration project. We have an 8-person engineering team, a $250,000 budget, and 12 weeks to complete. The goal is to reduce system latency by 50% and achieve 99.9% uptime SLA. Create a project plan with milestones, technical design, and business proposal highlighting ROI."
  }'
```

### Response

```json
{
  "document_type": "Project Plan",
  "assumptions": [
    "Migration from monolithic to microservices architecture",
    "Using Kubernetes for container orchestration",
    "Team includes: 1 Tech Lead, 4 Backend Engineers, 2 DevOps Engineers, 1 QA Engineer",
    "Current system processes 100K requests/day",
    "Database migration will use zero-downtime strategy",
    "Infrastructure: AWS cloud platform",
    "Sprint duration: 1 week with daily standups",
    "Phase 1 (Weeks 1-3): Planning and setup; Phase 2 (Weeks 4-8): Core migration; Phase 3 (Weeks 9-12): Testing and optimization",
    "Budget: 50% Engineering, 30% Infrastructure, 15% Tools/Testing, 5% Documentation",
    "Success criteria: <50ms p99 latency, 99.9% uptime, zero data loss, <2 hour rollback time"
  ],
  "tasks": [
    "Project Scope Definition and Objectives",
    "Current State Analysis and Pain Points",
    "Architecture Design: Microservices and Kubernetes Strategy",
    "Phase 1: Planning, Setup, and Infrastructure Preparation",
    "Phase 2: Data Migration and Service Decomposition",
    "Phase 3: Integration Testing and Performance Optimization",
    "Deployment Strategy and Rollback Procedures",
    "Risk Management and Contingency Planning",
    "Success Metrics and Monitoring Strategy"
  ],
  "summary": "Successfully generated a Project Plan with 9 executed tasks. Document is complete.",
  "document": "outputs/project_plan_20240630_143045.docx",
  "success": true
}
```

## Sample Request 3: Meeting Minutes

### Request

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Generate meeting minutes for an executive sync discussing Q2 performance review. Attendees include CEO, CFO, CTO, and VP of Sales. Topics: revenue exceeded by 15%, product roadmap for H2, hiring plans, and APAC expansion."
  }'
```

### Response

```json
{
  "document_type": "Meeting Minutes",
  "assumptions": [
    "Meeting held on June 28, 2024",
    "Meeting duration: 90 minutes",
    "Meeting conducted virtually via Zoom",
    "This is a quarterly executive review meeting",
    "Q2 revenue target was $5M, actual achieved $5.75M",
    "H2 roadmap includes 3 major product releases",
    "Hiring plan targets 25% headcount growth",
    "APAC expansion is phased approach over 6 months"
  ],
  "tasks": [
    "Meeting Overview and Attendees",
    "Q2 Performance Review: Revenue and KPI Analysis",
    "Product Roadmap: H2 Release Strategy",
    "Talent Acquisition and Hiring Initiative",
    "Geographic Expansion: APAC Market Entry",
    "Budget Allocation for Growth Initiatives",
    "Action Items and Ownership Assignment",
    "Next Quarter Objectives and Follow-up Items"
  ],
  "summary": "Successfully generated a Meeting Minutes with 8 executed tasks. Document is complete.",
  "document": "outputs/meeting_minutes_20240630_143108.docx",
  "success": true
}
```

## Sample Request 4: Technical Design Document

### Request

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Create a technical design document for a real-time chat application. Must support 10,000 concurrent users, message encryption, file sharing, and mobile apps on iOS and Android."
  }'
```

### Response

```json
{
  "document_type": "Technical Design",
  "assumptions": [
    "Using WebSocket protocol for real-time messaging",
    "Message throughput: 50K messages/second at peak",
    "End-to-end encryption using Signal protocol",
    "Message storage: PostgreSQL with 90-day retention",
    "File storage: S3 with CloudFront CDN",
    "Architecture: Microservices on Kubernetes",
    "Load balancing: NGINX with geographically distributed servers",
    "Caching: Redis for message cache and user sessions",
    "Monitoring: Prometheus and Grafana",
    "Deployment: Multi-region active-active setup"
  ],
  "tasks": [
    "System Overview and Architecture",
    "WebSocket Communication Layer Design",
    "Message Queue and Event Streaming",
    "Encryption and Security Implementation",
    "Database Design and Scalability",
    "File Storage and CDN Strategy",
    "Deployment Architecture and DevOps",
    "Monitoring, Logging, and Observability",
    "Performance Optimization and Caching Strategy"
  ],
  "summary": "Successfully generated a Technical Design with 9 executed tasks. Document is complete.",
  "document": "outputs/technical_design_20240630_143130.docx",
  "success": true
}
```

## Response Field Explanations

### document_type
The identified type of document that should be created based on the request.

### assumptions
List of reasonable business and technical assumptions made because the request didn't provide specific details. These help the agent create realistic, contextual documents.

### tasks
The execution plan - a sequential list of tasks the agent completed to generate the document. These form the sections of the final Word document.

### summary
High-level summary of what was generated and the quality assessment.

### document
File path to the generated Word document in the outputs directory. This file contains the full professionally formatted document.

### success
Boolean indicating whether the operation completed successfully.

## Generated Documents

All responses include a `document` field pointing to a `.docx` file in the `outputs/` directory. These are professional Microsoft Word documents with:

- Professional formatting with headings and sections
- Bulleted lists and key points
- Professional fonts (Calibri)
- Page breaks between major sections
- Metadata footer with generation timestamp
- Table of contents-ready structure

## Error Responses

### Missing API Key

```bash
HTTP/1.1 500 Internal Server Error

{
  "detail": "Configuration error: GROQ_API_KEY not set in environment variables"
}
```

### Empty Request

```bash
HTTP/1.1 400 Bad Request

{
  "detail": "Request cannot be empty"
}
```

### API Error Example

```bash
HTTP/1.1 500 Internal Server Error

{
  "detail": "Agent execution failed: [error details]"
}
```
