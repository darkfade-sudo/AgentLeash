# AgentLeash

AgentLeash is a local permission gateway for AI agents. It intercepts agent actions, evaluates rules, enforces daily spending budgets, calculates risk scores, and routes unknown or high-risk actions into an approval inbox.

## Setup

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations gate
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## How an Agent Calls It
Agents authenticate using the `X-Agent-Key` header when calling `POST /api/agent/request/`.

Example using `python agent_demo.py`:
```bash
python backend/agent_demo.py <API_KEY>
```

Or using curl:
```bash
curl -X POST http://localhost:8000/api/agent/request/ \
  -H "Content-Type: application/json" \
  -H "X-Agent-Key: YOUR_AGENT_API_KEY" \
  -d '{"action_type": "payment.spend", "summary": "Buy a server", "amount": 50.00, "target": "aws.example.com"}'
```

## Note
This is a single-user local development tool with no dashboard login.
