from django.contrib import admin
from .models import (
    FraudDetectionRule,
    Transaction,
    MonitoringSession,
    RuleExecution,
    Alert,
)


@admin.register(FraudDetectionRule)
class FraudDetectionRuleAdmin(admin.ModelAdmin):
    list_display = ('rule_name', 'status', 'created_date', 'rule_id')
    list_filter = ('status', 'created_date')
    search_fields = ('rule_name', 'rule_id')
    readonly_fields = ('created_date', 'updated_date')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'amount', 'customer_id', 'is_fraud', 'timestamp')
    list_filter = ('is_fraud', 'timestamp', 'detected_by_rule')
    search_fields = ('transaction_id', 'customer_id')
    readonly_fields = ('created_at',)


@admin.register(MonitoringSession)
class MonitoringSessionAdmin(admin.ModelAdmin):
    list_display = ('started_at', 'stopped_at', 'is_running', 'poll_interval')
    list_filter = ('is_running', 'started_at')
    readonly_fields = ('started_at',)


@admin.register(RuleExecution)
class RuleExecutionAdmin(admin.ModelAdmin):
    list_display = ('rule', 'executed_at', 'status', 'suspicious_transactions_count')
    list_filter = ('status', 'executed_at', 'rule')
    search_fields = ('rule__rule_name',)
    readonly_fields = ('executed_at',)


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('transaction', 'severity', 'acknowledged', 'created_at')
    list_filter = ('severity', 'acknowledged', 'created_at', 'rule')
    search_fields = ('transaction__transaction_id',)
    readonly_fields = ('created_at',)
