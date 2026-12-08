# ChangeGPT CAB Copilot

AI-powered copilot for ITIL 4 Change Enablement and IT Governance.

## Overview

ChangeGPT CAB Copilot helps Change Managers, CAB members, and IT Governance teams evaluate Change Requests (RFCs), assess risks, and generate technical recommendations using Generative AI.

The solution leverages Google Gemini to analyze RFCs and produce consistent, governance-oriented assessments aligned with ITIL 4 Change Enablement practices.

## Product Vision

ChangeGPT aims to evolve from an ITIL-focused Change Enablement copilot into a Governance Decision Intelligence platform.

The long-term objective is to provide AI-assisted assessment, governance and decision-support capabilities for organizations that rely on structured information, risk analysis, approvals, controls and operational decision-making.

While the current implementation focuses on ITIL 4 Change Enablement and RFC assessments, the underlying architecture is being designed to support multiple governance and decision-making domains across different industries.

## Current Version

### v0.1.0 - Knowledge Layer

✅ ITIL Knowledge Base
✅ Policy-Aware Assessments
✅ Standardized Assessment Framework
✅ Deterministic Assessment Methodology
✅ Structured Risk Scoring Model
✅ Assessment Benchmark Integration
✅ Unified Assessment Output Format
✅ RAG Implementation
✅ Unified Assessment Framework
✅ Model Provider Abstraction Layer
✅ Multi-Provider Assessment Validation Foundation
✅ Provider-Agnostic Prompt Framework

## Architecture

Architecture diagram available at:

`docs/architecture/architecture-v0.0.4.png`

## Technology Stack

### Backend

- Python

### User Interface

- Streamlit

### Generative AI

Current Models:

- Google Gemini 3.5 Flash Lite
- Google Gemini Embedding 1

Previously Evaluated:

- Google Gemini 3.6 Flash
- Google Gemini 3.1 Flash Lite

### Configuration

- python-dotenv

## Release History

### v0.0.1 - First MVP

- Streamlit application created
- RFC input form
- Simulated risk assessment
- Initial proof of concept

### v0.0.2 - Gemini Integration

- Google Gemini integration
- Dynamic RFC analysis
- Risk justification generation
- CAB recommendation engine

### v0.0.3 - Structured Risk Assessment

- Structured Risk Score
- Environment Classification
- Downtime Assessment
- Enhanced CAB Recommendations

### v0.0.4 - Assessment Intelligence

- RFC History
- Historical Risk Assessment Dataset
- Historical Analysis
- Assessment Benchmark Framework
- Benchmark Results Repository
- Assessment Quality Metrics
- Multi-Provider Consistency Evaluation Framework

### v0.1.0 - Knowledge Layer

- ITIL Knowledge Base
- Policy-Aware Assessments
- Standardized Assessment Framework
- Deterministic Assessment Methodology
- Structured Risk Scoring Model
- Assessment Benchmark Integration
- Unified Assessment Output Format
- RAG Implementation
- Unified Assessment Framework
- Model Provider Abstraction Layer
- Multi-Provider Assessment Validation Foundation
- Provider-Agnostic Prompt Framework

## Roadmap

### v0.1.1 - Provider Evaluation Release

- Puter.js Evaluation
- Ollama Evaluation
- Grok Evaluation
- Local LLM Benchmarking
- Multi-Provider Assessment Validation
- Benchmark Comparison Reports
- Provider Performance Analysis
- Cost Analysis
- Governance Consistency Analysis

### v0.2.0 - Assessment Engine Architecture

- CAB Copilot
- Executive Summaries
- Change Portfolio Analysis
- Multi-LLM Support (Gemini, OpenAI, Claude)
- Configurable Model Selection
- LLM Fallback Strategies
- Assessment Engine Abstraction Layer
- Provider Selection UI

### v0.3.0 - Agentic Governance

- LangGraph Integration
- Agentic Workflows
- Risk Assessment Agent
- CAB Analysis Agent
- Compliance Review Agent
- Executive Summary Agent
- Agent Orchestration Framework
- Governance Decision Service Foundation
	- API-Driven Agent Integration

### v0.4.0 - Platform Generalization

- Microservice Architecture
- UI and Assessment Engine Separation
- Service Boundaries
- Communication Contracts
- REST API Integration Layer
- Assessment Engine API
- Governance Service API
- Platform Extension Framework
- Governance Framework Configuration
- Cross-Domain Assessment Models
- Reusable Evaluation Workflows

### v0.5.0 - Cloud Foundation

- Cloud-Native Architecture
- Containerization Strategy
- Deployment Automation
- Infrastructure as Code Foundation
- Environment Management Strategy
- Observability and Monitoring
- Service Reliability Framework
- High Availability Design
- Secure Governance Workloads

### v0.6.0 - SaaS Foundation

- SaaS Readiness Foundation
- Multi-Tenant Architecture Foundation
- Authentication and Authorization Framework
- Tenant Isolation Strategy
- Customer Configuration Management
- Organization-Level Governance Policies
- Usage Metering Framework
- Audit and Compliance Framework
- Customer Administration Portal

## Technical Roadmap

This roadmap represents architectural initiatives that span multiple releases.

### Milestone T1 - Prompt Engineering and Determinism

Target Releases: v0.0.3 – v0.1.0

- Standardize assessment structure
- Reduce output variability
- Define assessment criteria and scoring methodology
- Enable provider-agnostic prompt execution
- Evaluate consistency across Gemini, OpenAI and Claude
- Establish deterministic output formats

### Milestone T2 - Provider-Agnostic Architecture

Target Releases: v0.1.0 – v0.2.0

- Decouple business logic from LLM providers
- Support Gemini, OpenAI, Claude and future providers
- Allow configurable model selection
- Implement fallback strategies
- Establish a unified assessment framework

	###Milestone T2.5 - Web Client Architecture
	Target Releases: v0.2.0 – v0.3.0
	
	- Evaluate browser-based AI execution
	- Evaluate Puter.js integration
	- Decouple AI execution from governance services
	- Establish API-driven communication patterns
	- Validate alternative frontend architectures
	- Preserve backend governance rule ownership

### Milestone T3 - Microservice Architecture and Platform Generalization

Target Releases: v0.2.0 – v0.4.0

- Separate UI and assessment engine
- Define service boundaries and communication contracts
- Evaluate REST API integration
- Define integration patterns for external systems
- Decouple governance rules from ITIL-specific implementations
- Support configurable governance frameworks
- Enable sector-specific assessment models
- Create reusable evaluation workflows
- Allow integration with enterprise platforms
- Transform the assessment engine into a reusable governance service

Potential sectors:

- Information Technology
- Healthcare
- Financial Services
- Logistics
- Manufacturing
- Energy and Utilities
- Telecommunications
- Public Sector

### Milestone T4 - Cloud Deployment Strategy

Target Releases: v0.5.0 – v0.6.0

- Evaluate Azure, AWS and GCP architectures
- Assess containerized deployment models
- Support scalable assessment processing
- Evaluate SaaS readiness
- Assess multi-tenant architecture
- Define secure processing and governance workloads strategy

## Author

Portfolio project focused on the intersection of:

- IT Governance
- ITIL 4 Change Enablement
- Risk Assessment
- Change Management
- Generative AI
- AI-Assisted Decision Support
- Governance Decision Intelligence