# Mini-UPI 💸

An AI-powered instant payments platform: microservices for a payment switch
and simulated banks, with an LLM payment assistant and a RAG help centre.

> 🚧 Work in progress, built in public.

## Tech stack
Python · FastAPI · PostgreSQL · pgvector · LLMs · RAG · Docker · Kubernetes · Terraform · GitHub Actions · AWS · Linux · React

## Run locally
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r services/bank/requirements.txt
cd services/bank
uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs

## Roadmap
- [x] Project setup + first API endpoint
- [ ] Accounts, balances & ledger (PostgreSQL)
- [ ] Payment switch + two bank services
- [ ] Idempotency & automatic reversals
- [ ] Web app (React)
- [ ] RAG help centre
- [ ] AI payment assistant
- [ ] Kubernetes + monitoring
- [ ] Terraform + CI/CD to AWS