from django.core.management.base import BaseCommand
from gate.models import Agent, Rule, ActionRequest
from gate.views import SCENARIOS, create_action

class Command(BaseCommand):
    help = 'Seeds demo data for AgentLeash'

    def handle(self, *args, **options):
        if Agent.objects.exists():
            self.stdout.write(self.style.WARNING("Agents already exist. Skipping seed."))
            return

        agent1 = Agent.objects.create(name="Inbox Assistant", api_key="demo_inbox_key_12345678", daily_budget=50.00)
        agent2 = Agent.objects.create(name="Travel Booker", api_key="demo_travel_key_87654321", daily_budget=800.00)

        Rule.objects.create(agent=agent1, priority=1, action_type="calendar.create", decision="allow")
        Rule.objects.create(agent=agent1, priority=2, action_type="web.browse", decision="allow")
        Rule.objects.create(agent=agent1, priority=3, action_type="email.send", decision="ask")
        Rule.objects.create(agent=agent1, priority=4, action_type="file.delete", decision="block")
        Rule.objects.create(agent=agent1, priority=5, action_type="code.run", decision="block")

        Rule.objects.create(agent=agent2, priority=1, action_type="payment.spend", decision="allow", max_amount=200.00)
        Rule.objects.create(agent=agent2, priority=2, action_type="payment.spend", decision="ask")
        Rule.objects.create(agent=agent2, priority=3, action_type="web.browse", decision="allow")
        Rule.objects.create(agent=agent2, priority=4, action_type="email.send", decision="ask")

        for i in range(12):
            sc = SCENARIOS[i % len(SCENARIOS)]
            create_action(agent1, sc[0], sc[1], sc[2], sc[3])

        for i in range(13):
            sc = SCENARIOS[(i + 3) % len(SCENARIOS)]
            create_action(agent2, sc[0], sc[1], sc[2], sc[3])

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully!"))
        self.stdout.write(f"Agent 1: {agent1.name} | Key: {agent1.api_key}")
        self.stdout.write(f"Agent 2: {agent2.name} | Key: {agent2.api_key}")
