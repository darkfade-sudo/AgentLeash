import json
import secrets
from decimal import Decimal
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Sum
from .models import Agent, Rule, ActionRequest
from .engine import evaluate

SCENARIOS = [
    ("email.send", "Reply to a landlord about the lease", None, "landlord@example.com"),
    ("payment.spend", "Book a flight for travel", 480.00, "airline.example.com"),
    ("payment.spend", "Renew app subscription", 12.00, "saas.example.com"),
    ("file.delete", "Delete old downloads folder files", None, "Downloads"),
    ("data.export", "Export contacts to mailing tool", None, "export.example.com"),
    ("code.run", "Run a shell script from the internet", None, "script.sh"),
    ("web.browse", "Read a restaurant menu online", None, "menu.example.com"),
    ("calendar.create", "Add a dentist appointment", None, "Dentist"),
    ("payment.spend", "Buy a new laptop", 1299.00, "store.example.com"),
    ("email.send", "Send quarterly report", None, "all@example.com"),
]

def agent_to_dict(agent):
    pending_count = agent.actions.filter(status='pending').count()
    return {
        "id": agent.id,
        "name": agent.name,
        "api_key": agent.api_key,
        "is_paused": agent.is_paused,
        "daily_budget": float(agent.daily_budget),
        "spent_today": float(get_spent_today(agent)),
        "pending_count": pending_count,
        "created_at": agent.created_at.isoformat()
    }

def rule_to_dict(rule):
    return {
        "id": rule.id,
        "agent": rule.agent_id,
        "priority": rule.priority,
        "action_type": rule.action_type,
        "decision": rule.decision,
        "max_amount": float(rule.max_amount) if rule.max_amount is not None else None,
        "target_contains": rule.target_contains
    }

def action_to_dict(action):
    return {
        "id": action.id,
        "agent": action.agent_id,
        "agent_name": action.agent.name,
        "action_type": action.action_type,
        "summary": action.summary,
        "amount": float(action.amount) if action.amount is not None else None,
        "target": action.target,
        "decision": action.decision,
        "status": action.status,
        "reason": action.reason,
        "risk": action.risk,
        "created_at": action.created_at.isoformat() if action.created_at else None,
        "decided_at": action.decided_at.isoformat() if action.decided_at else None
    }

def get_spent_today(agent):
    today = timezone.now().date()
    qs = agent.actions.filter(
        created_at__date=today,
        status__in=['allowed', 'approved']
    ).aggregate(total=Sum('amount'))
    return qs['total'] or Decimal('0.00')

def create_action(agent, action_type, summary, amount, target):
    rules = list(agent.rules.all())
    spent = get_spent_today(agent)
    req_data = {
        "action_type": action_type,
        "summary": summary,
        "amount": amount,
        "target": target
    }
    res = evaluate(agent, req_data, rules, spent)
    
    status_map = {
        "allow": "allowed",
        "block": "blocked",
        "ask": "pending"
    }
    st = status_map.get(res["decision"], "pending")
    
    action = ActionRequest.objects.create(
        agent=agent,
        action_type=action_type,
        summary=summary,
        amount=Decimal(str(amount)) if amount is not None else None,
        target=target or "",
        decision=res["decision"],
        status=st,
        reason=res["reason"],
        risk=res["risk"]
    )
    return action

@csrf_exempt
@require_http_methods(["GET", "POST"])
def agents_list_create(request):
    if request.method == "GET":
        agents = Agent.objects.all()
        return JsonResponse([agent_to_dict(a) for a in agents], safe=False)
    else:
        data = json.loads(request.body or "{}")
        name = data.get("name", "Unnamed Agent")
        daily_budget = data.get("daily_budget", 100.00)
        api_key = secrets.token_hex(12)
        agent = Agent.objects.create(name=name, daily_budget=daily_budget, api_key=api_key)
        return JsonResponse(agent_to_dict(agent), status=201)

@csrf_exempt
@require_http_methods(["PATCH", "DELETE"])
def agent_detail(request, pk):
    try:
        agent = Agent.objects.get(pk=pk)
    except Agent.DoesNotExist:
        return JsonResponse({"error": "Agent not found"}, status=404)

    if request.method == "DELETE":
        agent.delete()
        return JsonResponse({}, status=204)
    else:
        data = json.loads(request.body or "{}")
        if "name" in data:
            agent.name = data["name"]
        if "is_paused" in data:
            agent.is_paused = bool(data["is_paused"])
        if "daily_budget" in data:
            agent.daily_budget = data["daily_budget"]
        agent.save()
        return JsonResponse(agent_to_dict(agent))

@csrf_exempt
@require_http_methods(["GET", "POST"])
def agent_rules(request, pk):
    try:
        agent = Agent.objects.get(pk=pk)
    except Agent.DoesNotExist:
        return JsonResponse({"error": "Agent not found"}, status=404)

    if request.method == "GET":
        rules = agent.rules.order_by('priority')
        return JsonResponse([rule_to_dict(r) for r in rules], safe=False)
    else:
        data = json.loads(request.body or "{}")
        rule = Rule.objects.create(
            agent=agent,
            priority=data.get("priority", 10),
            action_type=data.get("action_type", "*"),
            decision=data.get("decision", "ask"),
            max_amount=data.get("max_amount"),
            target_contains=data.get("target_contains", "")
        )
        return JsonResponse(rule_to_dict(rule), status=201)

@csrf_exempt
@require_http_methods(["PATCH", "DELETE"])
def rule_detail(request, pk):
    try:
        rule = Rule.objects.get(pk=pk)
    except Rule.DoesNotExist:
        return JsonResponse({"error": "Rule not found"}, status=404)

    if request.method == "DELETE":
        rule.delete()
        return JsonResponse({}, status=204)
    else:
        data = json.loads(request.body or "{}")
        if "priority" in data:
            rule.priority = data["priority"]
        if "action_type" in data:
            rule.action_type = data["action_type"]
        if "decision" in data:
            rule.decision = data["decision"]
        if "max_amount" in data:
            rule.max_amount = data["max_amount"]
        if "target_contains" in data:
            rule.target_contains = data["target_contains"]
        rule.save()
        return JsonResponse(rule_to_dict(rule))

@csrf_exempt
@require_http_methods(["GET"])
def actions_list(request):
    agent_id = request.GET.get("agent")
    status_filter = request.GET.get("status")
    qs = ActionRequest.objects.all().order_by('-created_at')
    if agent_id:
        qs = qs.filter(agent_id=agent_id)
    if status_filter:
        qs = qs.filter(status=status_filter)
    actions = qs[:100]
    return JsonResponse([action_to_dict(a) for a in actions], safe=False)

@csrf_exempt
@require_http_methods(["POST"])
def action_decide(request, pk):
    try:
        action = ActionRequest.objects.get(pk=pk)
    except ActionRequest.DoesNotExist:
        return JsonResponse({"error": "Action not found"}, status=404)

    if action.status != "pending":
        return JsonResponse({"error": "Action is not pending"}, status=400)

    data = json.loads(request.body or "{}")
    decision = data.get("decision")
    if decision not in ["approved", "denied"]:
        return JsonResponse({"error": "Invalid decision"}, status=400)

    action.status = decision
    action.decided_at = timezone.now()
    action.save()
    return JsonResponse(action_to_dict(action))

@csrf_exempt
@require_http_methods(["GET"])
def agent_suggestions(request, pk):
    try:
        agent = Agent.objects.get(pk=pk)
    except Agent.DoesNotExist:
        return JsonResponse({"error": "Agent not found"}, status=404)

    approved_actions = agent.actions.filter(status='approved')
    type_counts = {}
    for act in approved_actions:
        type_counts[act.action_type] = type_counts.get(act.action_type, 0) + 1

    denied_types = set(agent.actions.filter(status='denied').values_list('action_type', flat=True))
    existing_rule_types = set(agent.rules.filter(decision='allow').values_list('action_type', flat=True))

    suggestions = []
    for atype, count in type_counts.items():
        if count >= 3 and atype not in denied_types and atype not in existing_rule_types:
            msg = f"You approved {atype} 3 times. Make it an always-allow rule?"
            suggestions.append({
                "action_type": atype,
                "approved_count": count,
                "message": msg
            })

    return JsonResponse(suggestions, safe=False)

@csrf_exempt
@require_http_methods(["POST"])
def simulate_action(request):
    data = json.loads(request.body or "{}")
    agent_id = data.get("agent_id")
    if not agent_id:
        agents = Agent.objects.all()
        if not agents.exists():
            return JsonResponse({"error": "No agents available"}, status=400)
        agent = agents.first()
    else:
        try:
            agent = Agent.objects.get(pk=agent_id)
        except Agent.DoesNotExist:
            return JsonResponse({"error": "Agent not found"}, status=404)

    import random
    scenario = random.choice(SCENARIOS)
    action = create_action(agent, scenario[0], scenario[1], scenario[2], scenario[3])
    return JsonResponse(action_to_dict(action), status=201)

@csrf_exempt
@require_http_methods(["GET"])
def stats_view(request):
    agents_count = Agent.objects.count()
    pending_count = ActionRequest.objects.filter(status='pending').count()
    today = timezone.now().date()
    allowed_today = ActionRequest.objects.filter(created_at__date=today, status__in=['allowed', 'approved']).count()
    blocked_today = ActionRequest.objects.filter(created_at__date=today, status='blocked').count()
    
    spent_agg = ActionRequest.objects.filter(
        created_at__date=today,
        status__in=['allowed', 'approved']
    ).aggregate(total=Sum('amount'))
    spent_today = float(spent_agg['total'] or 0.0)

    return JsonResponse({
        "agents": agents_count,
        "pending": pending_count,
        "allowed_today": allowed_today,
        "blocked_today": blocked_today,
        "spent_today": spent_today
    })

@csrf_exempt
@require_http_methods(["POST"])
def agent_request(request):
    api_key = request.headers.get("X-Agent-Key")
    if not api_key:
        return JsonResponse({"error": "Missing API key"}, status=401)
    try:
        agent = Agent.objects.get(api_key=api_key)
    except Agent.DoesNotExist:
        return JsonResponse({"error": "Invalid API key"}, status=401)

    data = json.loads(request.body or "{}")
    action_type = data.get("action_type")
    summary = data.get("summary", "")
    amount = data.get("amount")
    target = data.get("target", "")

    if not action_type:
        return JsonResponse({"error": "Missing action_type"}, status=400)

    action = create_action(agent, action_type, summary, amount, target)
    return JsonResponse(action_to_dict(action), status=201)

@csrf_exempt
@require_http_methods(["GET"])
def agent_request_detail(request, pk):
    api_key = request.headers.get("X-Agent-Key")
    if not api_key:
        return JsonResponse({"error": "Missing API key"}, status=401)
    try:
        agent = Agent.objects.get(api_key=api_key)
    except Agent.DoesNotExist:
        return JsonResponse({"error": "Invalid API key"}, status=401)

    try:
        action = ActionRequest.objects.get(pk=pk, agent=agent)
    except ActionRequest.DoesNotExist:
        return JsonResponse({"error": "Action not found"}, status=404)

    return JsonResponse(action_to_dict(action))
