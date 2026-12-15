# MADA – MuleSoft AI Developer Assistant

## Overview

MADA (MuleSoft AI Developer Assistant) is an AI-powered development assistant designed to help MuleSoft developers understand, analyze, debug, design and develop MuleSoft applications.

MADA combines AI-powered reasoning with static code analysis, Mule project context understanding, runtime log analysis, requirement engineering and controlled implementation planning.

The project consists of an Eclipse-based plugin intended for Anypoint Studio integration and a Python-based AI backend.

The long-term goal is to provide an intelligent, developer-controlled MuleSoft development environment that supports the complete application development lifecycle.

## Vision

MADA aims to help MuleSoft developers:

- Read and understand existing MuleSoft projects.
- Identify potential errors, configuration issues and code-quality problems.
- Analyze Mule runtime logs and investigate possible root causes.
- Explain Mule flows, connectors, DataWeave and error handling.
- Understand application requirements written in natural language.
- Identify missing requirements and ask clarification questions.
- Propose API-led architecture and implementation plans.
- Generate Mule XML, RAML, DataWeave and configuration files after approval.
- Validate generated applications through Maven and MUnit.
- Maintain developer control over project modifications and deployment.

## Architecture

MADA is designed around specialized agents and a modular backend.

1. **Eclipse Plugin:** Developer-facing interface built using the Eclipse plugin development framework, with Anypoint Studio integration as the target environment.
2. **Python Backend:** Handles HTTP requests, provider configuration, application services and agent execution.
3. **AI Provider Layer:** Supports multiple AI providers, including local and cloud-based models.
4. **AI Orchestration:** Coordinates specialized agents to process developer requests.
5. **Static Analysis Agents:** Analyze Mule XML, flows, connectors, DataWeave and error handling.
6. **Runtime Debugging Agents:** Parse Mule runtime logs, identify findings and provide debugging recommendations.
7. **Requirement Analysis Agent:** Converts natural-language requirements into a structured, evidence-based requirement specification.
8. **Architecture Planning Agent:** Converts a structured requirement specification into a traceable MuleSoft architecture proposal. It is read-only and does not approve its own plan.
9. **Controlled Tool Layer:** Planned capability for approval-based project changes, validation and testing.

### High-Level Architecture

```text
             MuleSoft Developer
                     |
                     v
          Eclipse / Anypoint Studio
                     |
                     v
              MADA Interface
                     |
                     v
             Python AI Backend
                     |
          AI Provider Integration
                     |
          +----------+-----------+
          |          |           |
          v          v           v
       Project    Runtime    Requirement
       Analysis   Debugging   Analysis
          |          |           |
          v          v           v
       Findings  Root Cause   Structured
       & Reports Recommendations Requirements
                                  |
                                  v
                         Architecture Planning
                             (Implemented)
                                  |
                                  v
                         Approval-Based Generation
                              (Planned)
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Java | Eclipse plugin development |
| Eclipse PDE | Plugin development framework |
| SWT / JFace | Desktop user interface |
| Python 3.13 | AI backend |
| Python Standard Library | HTTP server and backend services |
| XML / ElementTree + defusedxml | Mule XML parsing with protection against unsafe XML |
| DataWeave | MuleSoft data transformation |
| Ollama | Local AI model integration |
| Groq | Cloud AI provider |
| Gemini | Cloud AI provider |
| Hugging Face | AI provider integration |
| Maven | Mule project build and validation |
| MUnit | Mule application testing |
| Git / GitHub | Version control |

## Current Features

### 1. AI Provider Integration

- Multiple AI provider support.
- Provider and model configuration.
- API-key-based cloud provider configuration.
- Local Ollama integration.
- Provider-specific output token limits.
- Provider response validation and error handling.

### 2. MuleSoft AI Chat

- Chat-based MuleSoft assistance.
- MuleSoft-specific system prompt.
- Beginner-friendly MuleSoft explanations.
- Conversation history management.
- Configurable AI provider and model.
- Sensitive-data redaction of project context before it is sent to an AI provider.

### 3. Mule Project and XML Analysis

- Mule project scanning.
- Mule XML parsing.
- Flow and subflow analysis.
- Connector configuration analysis.
- DataWeave analysis.
- Error handling analysis.
- Cross-file reference analysis.
- Unified Mule project analysis.
- Markdown analysis report generation.
- AI-powered analysis explanations.
- Rejection of XML files that contain DOCTYPE or ENTITY declarations.

### 4. Evidence-Based Issue Detection

MADA identifies potential issues using project evidence and deterministic checks.

Current detection capabilities include:

- Mule XML parsing failures.
- Missing connector configuration references.
- Unknown flow-reference targets.
- Flows without execution steps.

Findings are reported as potential issues rather than automatically treating every warning as a confirmed runtime failure.

### 5. Mule Runtime Log Analysis

- Mule runtime log parsing.
- Support for multiple log formats.
- BOM handling.
- Stack trace grouping.
- Mule error-code identification.
- Exception identification.
- Sensitive-data redaction.
- AI-powered runtime log explanations.
- Intelligent debugging recommendations.

### 6. Requirement Analysis Agent

The Requirement Analysis Agent converts natural-language application requests into structured requirement specifications.

It identifies:

- Business objectives.
- Functional requirements.
- Non-functional requirements.
- Technical requirements.
- Integration requirements.
- Security requirements.
- Error-handling requirements.
- Source and target systems.
- Data formats.
- MuleSoft connector requirements.
- Processing requirements.
- Assumptions and constraints.
- Acceptance criteria.
- Missing information.
- Clarification questions.
- Evidence and confidence information.

The agent also performs deterministic completeness checks and identifies when requirements are not sufficiently clear for architecture planning.

**Important:** Requirement analysis is read-only. It does not create or modify MuleSoft project files.

### 7. Architecture Planning Agent

The Architecture Planning Agent converts a structured requirement specification into a MuleSoft architecture proposal.

The architecture plan covers:

- API-led architecture.
- Mule applications.
- Flows and subflows.
- Connectors.
- DataWeave transformations.
- Error handling.
- Security design.
- Architecture decisions.

Each architecture item is marked as requirement-driven, a recommendation, an assumption or unresolved, and carries evidence type (explicit, inferred or unknown) and confidence information.

The agent also provides:

- Requirement-to-architecture traceability.
- Preservation of missing information and clarification questions from the requirement specification.
- A readiness status: `completed`, `needs_clarification`, `provisional` or `blocked`.
- Validation of the AI response, including rejection of malformed sections, invalid enum values and references to unknown requirements.

**Important:** Architecture planning is read-only. It does not create or modify MuleSoft project files, does not deploy applications and does not approve its own architecture.

## Backend API Endpoints

The Python backend currently provides the following HTTP endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Backend health check |
| `GET /providers` | List supported AI providers |
| `GET /models` | Retrieve available models |
| `POST /config/provider` | Configure the active provider and model |
| `POST /chat` | Chat-based MuleSoft assistance |
| `GET /chat/history` | Retrieve conversation history |
| `POST /chat/clear` | Clear conversation history |
| `POST /analyze/xml` | Analyze Mule XML |
| `POST /analyze/ai` | Generate AI-powered analysis explanations |
| `POST /analyze/log` | Analyze Mule runtime logs |
| `POST /analyze/requirements` | Generate a structured requirement specification |
| `POST /analyze/architecture` | Generate an architecture plan from a requirement specification |

The backend runs locally on:

`http://127.0.0.1:8000`

### Request requirements

To protect the local backend from web pages and other untrusted callers:

- Every request must use the host `127.0.0.1` or `localhost`. Other `Host` headers are rejected with `403`.
- Every `POST` request must send `Content-Type: application/json`, including `POST /chat/clear`. Other content types are rejected with `415`.

Clients such as the Eclipse plugin must follow these rules.

## Installing Dependencies

The backend uses the Python standard library plus `defusedxml`.

```powershell
python -m pip install -r requirements.txt
```

If `pip.exe` is blocked on your machine by an application control policy, running pip through Python as shown above avoids the problem.

## Running the Python Backend

Open PowerShell and navigate to the backend directory:

```powershell
cd C:\MADA\mada-mulesoft-ai-developer-assistant\ai-backend
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the backend:

```powershell
python -m app.stdlib_server
```

The server starts at:

`http://127.0.0.1:8000`

Check backend health:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```

Configure an AI provider through the provider configuration endpoint before using AI-powered functionality.

## Development Progress

| Phase | Feature | Status |
|---|---|---|
| 1 | Python backend and AI provider integration | Completed |
| 2 | Initial Eclipse plugin and chat interface | Implemented |
| 3 | Project scanning and project-aware analysis | Implemented |
| 4 | Mule XML and project static analysis | Completed |
| 5 | AI-powered project analysis explanations | Completed |
| 6 | Evidence-based issue detection | Completed |
| 7 | Mule runtime log analysis and debugging | Completed |
| 8 | Requirement Analysis Agent and clarification handling | Completed |
| 9 | Architecture Planning Agent | Implemented |
| 10 | Approval-based Mule project generation | Planned |
| 11 | Maven and MUnit validation | Planned |
| 12 | Anypoint Platform integration | Planned |
| 13 | Final Eclipse plugin enhancements and integration | Planned |
| 14 | Full end-to-end validation | Planned |

Phase 9 is marked Implemented rather than Completed because its automated tests use a mocked AI provider and it has not yet been validated against live models.

## Testing

The Python backend includes unit tests, quality tests, provider integration tests, API-level validation and security regression tests.

Run the full suite from the `ai-backend` directory:

```powershell
python -m unittest discover -p "test_*.py"
```

Latest recorded backend test result:

**175/175 tests passed**

The automated tests use mocked AI providers and do not call any external AI service.

Testing covers:

- Requirement specification validation, clarification detection and quality checks.
- JSON response parsing and provider integration.
- Architecture plan schema, validation and API behavior.
- Mule log analysis, debugging recommendations and sensitive-data redaction.
- Mule flow analysis.
- Security regression tests for the request guard, redaction of chat project context and rejection of unsafe XML.

Scripts that need a running backend, a real API key or machine-specific paths are kept in `manual_tests/` and are not run by the automated suite.

## Security

- The backend binds to `127.0.0.1` only.
- Requests are checked for a local `Host` header, and POST requests must be JSON.
- API keys are held in memory only and are not written to disk.
- Sensitive data is redacted from runtime logs and from project context sent to AI providers.
- Mule XML is parsed with `defusedxml`, and DOCTYPE or ENTITY declarations are rejected.

## Development Principles

MADA follows these principles:

- Follow Mule 4 and MuleSoft development standards.
- Prefer official MuleSoft documentation for technical guidance.
- Clearly distinguish static warnings from confirmed runtime failures.
- Never fabricate project evidence or requirement details.
- Identify missing information instead of silently making assumptions.
- Protect credentials and sensitive project information.
- Keep AI provider integrations modular.
- Require developer approval before modifying project files.
- Maintain reviewable changes and appropriate backups.
- Require separate approval for deployment.
- Keep the architecture extensible for future agents and tools.

## Current Project Status

**Development stage:** Active backend development

**Latest completed milestone:** Architecture Planning Agent

The Architecture Planning Agent has been implemented, integrated into the Python backend through `POST /analyze/architecture`, and validated with the backend test suite.

The next development milestone is approval-based Mule project generation.

The development workflow prioritizes completing the Python backend before finalizing the Eclipse plugin and conducting full end-to-end integration testing.

## Roadmap

### Next: Approval-Based Mule Project Generation

- Generate Mule XML and project structure.
- Generate RAML and API specifications.
- Generate DataWeave transformations.
- Generate connector configurations.
- Review proposed changes with the developer.
- Modify project files only after explicit approval.

### Future: Validation and Deployment

- Maven build validation.
- MUnit test generation and execution.
- Application validation.
- Anypoint Platform integration.
- Deployment only after explicit developer approval.

### Future: Quality and Integration

- Validate the Architecture Planning Agent against live AI models.
- Complete and test the Eclipse plugin against the hardened backend.
- Full end-to-end validation.

## Long-Term Goal

Build an intelligent MuleSoft development environment where developers can describe requirements in natural language, understand existing applications, troubleshoot runtime issues, plan API-led architectures and generate MuleSoft implementations through a transparent, evidence-based and developer-controlled workflow.