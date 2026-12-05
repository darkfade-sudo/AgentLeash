from django.test import TestCase, Client
from gate.models import Agent, Rule, ActionRequest
from gate.engine import evaluate

class EngineTestCase(TestCase):
    def setUp(self):
        self.agent = Agent.objects.create(name="Test Agent", api_key="testkey123", daily_budget=100.00)

    def test_priority_rule_wins(self):
        Rule.objects.create(agent=self.agent, priority=2, action_type="email.send", decision="block")
        Rule.objects.create(agent=self.agent, priority=1, action_type="email.send", decision="allow")
        res = evaluate(self.agent, {"action_type": "email.send"}, list(self.agent.rules.all()), 0)
        self.assertEqual(res["decision"], "allow")

    def test_no_rule_gives_ask(self):
        res = evaluate(self.agent, {"action_type": "email.send"}, [], 0)
        self.assertEqual(res["decision"], "ask")

    def test_max_amount_limits_rule(self):
        Rule.objects.create(agent=self.agent, priority=1, action_type="payment.spend", decision="allow", max_amount=50.00)
        res = evaluate(self.agent, {"action_type": "payment.spend", "amount": 100.00}, list(self.agent.rules.all()), 0)
        self.assertEqual(res["decision"], "ask")

    def test_daily_budget_exceeded(self):
        Rule.objects.create(agent=self.agent, priority=1, action_type="payment.spend", decision="allow")
        res = evaluate(self.agent, {"action_type": "payment.spend", "amount": 60.00}, list(self.agent.rules.all()), 50.00)
        self.assertEqual(res["decision"], "ask")

    def test_paused_agent_blocked(self):
        self.agent.is_paused = True
        Rule.objects.create(agent=self.agent, priority=1, action_type="email.send", decision="allow")
        res = evaluate(self.agent, {"action_type": "email.send"}, list(self.agent.rules.all()), 0)
        self.assertEqual(res["decision"], "block")

    def test_risk_score_capped(self):
        res = evaluate(self.agent, {"action_type": "code.run", "summary": "delete all wire password everyone whole company internet", "amount": 1000.00}, [], 0)
        self.assertEqual(res["risk"], 100)

    def test_suggestions_appear(self):
        client = Client()
        for _ in range(3):
            act = ActionRequest.objects.create(agent=self.agent, action_type="email.send", summary="test", decision="allow", status="approved")
        response = client.get(f'/api/agents/{self.agent.id}/suggestions/')
        data = response.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["action_type"], "email.send")

    def test_agent_request_auth(self):
        client = Client()
        response = client.post('/api/agent/request/', {"action_type": "email.send"}, content_type="application/json")
        self.assertEqual(response.status_code, 401)
        response2 = client.post('/api/agent/request/', {"action_type": "email.send"}, content_type="application/json", HTTP_X_AGENT_KEY="testkey123")
        self.assertEqual(response2.status_code, 201)
