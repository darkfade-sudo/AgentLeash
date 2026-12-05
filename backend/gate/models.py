from django.db import models

class Agent(models.Model):
    name = models.CharField(max_length=255)
    api_key = models.CharField(max_length=64, unique=True)
    is_paused = models.BooleanField(default=False)
    daily_budget = models.DecimalField(max_digits=10, decimal_places=2, default=100.00)
    created_at = models.DateTimeField(auto_now_add=True)

class Rule(models.Model):
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='rules')
    priority = models.IntegerField(default=10)
    action_type = models.CharField(max_length=64)
    decision = models.CharField(max_length=16) # allow, ask, block
    max_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    target_contains = models.CharField(max_length=255, blank=True, default='')

class ActionRequest(models.Model):
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='actions')
    action_type = models.CharField(max_length=64)
    summary = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    target = models.CharField(max_length=255, blank=True, default='')
    decision = models.CharField(max_length=16)
    status = models.CharField(max_length=16)
    reason = models.TextField()
    risk = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)
