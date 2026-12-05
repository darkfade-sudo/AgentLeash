def evaluate(agent, request, rules, spent_today):
    if agent.is_paused:
        return {"decision": "block", "reason": "Agent is paused (kill switch)", "risk": 0}

    matched_rule = None
    sorted_rules = sorted(rules, key=lambda r: r.priority)
    for r in sorted_rules:
        type_matches = (r.action_type == "*" or r.action_type == request.get("action_type"))
        if not type_matches:
            continue
        
        amt = request.get("amount")
        if r.max_amount is not None:
            if amt is None or float(amt) > float(r.max_amount):
                continue
                
        tgt = request.get("target", "") or ""
        if r.target_contains:
            if r.target_contains.lower() not in tgt.lower():
                continue
                
        matched_rule = r
        break

    if matched_rule:
        decision = matched_rule.decision
        reason = f"Matched rule #{matched_rule.priority}"
    else:
        decision = "ask"
        reason = "No rule matched"

    amt = request.get("amount")
    if decision == "allow" and amt is not None:
        if float(spent_today) + float(amt) > float(agent.daily_budget):
            decision = "ask"
            reason = "Daily budget would be exceeded"

    base_risks = {
        "email.send": 20,
        "calendar.create": 5,
        "file.delete": 45,
        "payment.spend": 25,
        "web.browse": 5,
        "code.run": 50,
        "data.export": 40
    }
    action_type = request.get("action_type", "")
    risk = base_risks.get(action_type, 10)

    if amt is not None:
        risk += min(30, int(float(amt) / 20))

    text_to_check = (request.get("summary", "") + " " + request.get("target", "")).lower()
    danger_words = ["delete all", "wire", "password", "everyone", "whole company", "internet"]
    word_count = 0
    for w in danger_words:
        if w in text_to_check:
            word_count += 1
    risk += min(30, word_count * 15)

    if risk > 100:
        risk = 100

    return {"decision": decision, "reason": reason, "risk": risk}
