"""Smoke tests for registered Django ModelAdmin pages."""

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
import pytest

from .factories import (
    CallGraphFactory,
    ContractABIFactory,
    ContractDependencyFactory,
    ContractEventFactory,
    ContractMetadataFactory,
    EventAggregationFactory,
    RemediationIncidentFactory,
    RemediationRuleFactory,
    TrackedContractFactory,
    WebhookDeadLetterFactory,
    WebhookDeliveryLogFactory,
    WebhookSubscriptionFactory,
)


REGISTERED_MODELS = tuple(admin.site._registry)

# These admin classes intentionally disable creation; ordinary GET requests
# return 403 because they are immutable/log-only or internal telemetry models.
READ_ONLY_ADMIN_LABELS = {
    "ingest.contractevent",
    "ingest.webhookdeliverylog",
    "ingest.alertexecution",
    "ingest.remediationincident",
    "ingest.archivedeventbatch",
    "ingest.archivalauditlog",
    "ingest.adminaction",
    "ingest.ingesterror",
    "ingest.auditlog",
    "ingest.contracthealthcheck",
    "ingest.eventaggregation",
}

REGISTERED_ADD_MODELS = tuple(
    pytest.param(
        model,
        marks=pytest.mark.skip(
            reason=f"{model._meta.label_lower} is a read-only/log-only admin"
        ),
    )
    if model._meta.label_lower in READ_ONLY_ADMIN_LABELS
    else model
    for model in REGISTERED_MODELS
)

CHANGE_FACTORIES = {
    "TrackedContract": TrackedContractFactory,
    "ContractABI": ContractABIFactory,
    "ContractEvent": ContractEventFactory,
    "WebhookSubscription": WebhookSubscriptionFactory,
    "WebhookDeliveryLog": WebhookDeliveryLogFactory,
    "WebhookDeadLetter": WebhookDeadLetterFactory,
    "RemediationRule": RemediationRuleFactory,
    "RemediationIncident": RemediationIncidentFactory,
    "ContractMetadata": ContractMetadataFactory,
    "ContractDependency": ContractDependencyFactory,
    "CallGraph": CallGraphFactory,
    "EventAggregation": EventAggregationFactory,
}


@pytest.fixture
def admin_client(db):
    user_model = get_user_model()
    superuser = user_model.objects.create_superuser(
        username="admin-smoke",
        email="admin-smoke@example.com",
        password="testpass123",
    )
    client = Client()
    client.force_login(superuser)
    return client


@pytest.mark.django_db
@pytest.mark.parametrize("model", REGISTERED_MODELS, ids=lambda model: model._meta.label_lower)
def test_registered_admin_changelists_load(admin_client, model):
    url = reverse(
        f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist"
    )
    response = admin_client.get(url)
    assert response.status_code == 200, (
        f"Changelist failed for {model._meta.label_lower}: "
        f"HTTP {response.status_code}"
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "model",
    REGISTERED_ADD_MODELS,
    ids=lambda model: model._meta.label_lower if hasattr(model, "_meta") else str(model),
)
def test_registered_admin_add_pages_load(admin_client, model):
    url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_add")
    response = admin_client.get(url)
    assert response.status_code == 200, (
        f"Add page failed for {model._meta.label_lower}: "
        f"HTTP {response.status_code}"
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "model_name,factory",
    tuple(CHANGE_FACTORIES.items()),
)
def test_registered_admin_change_pages_load_for_factory_models(
    admin_client,
    model_name,
    factory,
):
    model = factory._meta.model
    obj = factory()
    url = reverse(
        f"admin:{model._meta.app_label}_{model._meta.model_name}_change",
        args=[obj.pk],
    )
    response = admin_client.get(url)
    assert response.status_code == 200, (
        f"Change page failed for {model._meta.label_lower}: "
        f"HTTP {response.status_code}"
    )


@pytest.mark.django_db
def test_broken_list_display_is_caught_by_changelist_smoke(admin_client):
    model = next(model for model in REGISTERED_MODELS if model.__name__ == "Team")
    model_admin = admin.site._registry[model]
    original = model_admin.list_display

    try:
        model_admin.list_display = ("definitely_missing_admin_field",)
        with pytest.raises(Exception, match="definitely_missing_admin_field"):
            admin_client.get(
                reverse(
                    f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist"
                )
            )
    finally:
        model_admin.list_display = original
