# Mini-UPI 💸

![CI](https://github.com/Mohithanumula/mini-upi/actions/workflows/ci.yml/badge.svg)
An AI-powered instant payments platform: microservices for a payment switch
and simulated banks, with an LLM payment assistant and a RAG help centre.

> 🚧 Work in progress, built in public.

## Tech stack
Python · FastAPI · PostgreSQL · pgvector · LLMs · RAG · Docker · Kubernetes · Terraform · GitHub Actions · AWS · Linux · React

## Run locally

Requires Docker Desktop.

cp .env.example .env
docker compose up --build

Then open http://127.0.0.1:8000/docs

## Roadmap
- [x] Project setup + first API endpoint
- [x] Accounts, balances & ledger (PostgreSQL)
- [ ] Payment switch + two bank services
- [ ] Idempotency & automatic reversals
- [ ] Web app (React)
- [ ] RAG help centre
- [ ] AI payment assistant
- [ ] Kubernetes + monitoring
- [ ] Terraform + CI/CD to AWS