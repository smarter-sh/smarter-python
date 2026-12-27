"""
Test that the SDK's mirrors of the platform's api contracts are current.

``tests/data/contracts/`` holds the platform's published JSON Schemas and examples, and the cli
api's OpenAPI document (see ``scripts/sync-contracts.sh``). A field that the platform adds to a
contract, and that the SDK's model doesn't declare yet, fails
:meth:`TestContracts.test_models_declare_every_field`. A cli request of the SDK that the platform
doesn't publish, or a cli operation that the platform adds and the SDK doesn't call yet, fails
:class:`TestOpenApiContract`.
"""

import json
import re
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from pydantic import BaseModel
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

from smarter.core.exceptions import SmarterError
from smarter.models import chat, journal

from .base import SmarterTestBase

CONTRACTS = Path(__file__).resolve().parent / "data" / "contracts"


def load(name: str) -> dict:
    """A contract file."""
    return json.loads((CONTRACTS / name).read_text(encoding="utf-8"))


def is_model(value: object) -> bool:
    """
    True for a Pydantic model class.

    On Python 3.10, a generic alias such as ``list[int]`` is an instance of ``type``, but not a
    valid argument of ``issubclass()``.
    """
    try:
        return isinstance(value, type) and issubclass(value, BaseModel)
    except TypeError:
        return False


def mirrored(module) -> dict[str, type[BaseModel]]:
    """The models of a module that mirror a platform contract model of the same name."""
    return {
        name: value
        for name, value in vars(module).items()
        if is_model(value) and name.startswith(("PromptChatApi", "SAMJournalApi"))
    }


class TestContracts(unittest.TestCase):
    """Test the chat and journal contract mirrors against the platform's schemas and examples."""

    def assert_declares_schema_fields(self, schema: dict, models: dict[str, type[BaseModel]]) -> int:
        """Assert that each mirrored model declares every property of its platform definition."""
        checked = 0
        for name, definition in schema["$defs"].items():
            model = models.get(name)
            if model is None:
                continue
            fields = {field.alias or key for key, field in model.model_fields.items()} | set(model.model_fields)
            with self.subTest(model=name):
                missing = set(definition.get("properties", {})) - fields
                self.assertFalse(missing, f"{name} does not declare the platform's fields {sorted(missing)}")
            checked += 1
        return checked

    def test_models_declare_every_field(self):
        """Every mirrored model declares every field of the platform's schema."""
        self.assertGreater(self.assert_declares_schema_fields(load("chat-contract.schema.json"), mirrored(chat)), 30)
        self.assertGreaterEqual(
            self.assert_declares_schema_fields(load("journal-contract.schema.json"), mirrored(journal)), 4
        )

    def test_examples_parse(self):
        """The platform's example of every version 2 contract model parses as the SDK's model."""
        examples = load("chat-contract.example.json")
        models = mirrored(chat)
        parsed = 0
        for name, example in examples.items():
            if name.endswith("V1"):
                continue
            with self.subTest(model=name):
                self.assertIn(name, models)
                models[name].model_validate(example)
                parsed += 1
        self.assertGreaterEqual(parsed, 8)


class TestOpenApiContract(SmarterTestBase):
    """Test the SDK's requests against the platform's OpenAPI document, for the api families that it covers."""

    NOT_CALLED = {
        "documents",
        "prompt",
        "prompt_config",
        "llmclient_plugin_retrieve",
        "llmclient_apikey_retrieve",
        "llmclient_customdomain_retrieve",
        "llmclient_extension_retrieve",
        "provider_model",
        "llmclient_attachments",
        "llmclient_feedback",
        "llmclient_transcription",
        "mcpclient_pins",
        "mcpclient_pin_decision",
        "appbuilder_connect",
        "appbuilder_disconnect",
        "appbuilder_next",
        "appbuilder_result",
        "appbuilder_sync",
        "appbuilder_project_apply",
        "appbuilder_project_cancel_team",
        "appbuilder_project_create",
        "appbuilder_project_events",
        "appbuilder_project_file",
        "appbuilder_project_list",
        "appbuilder_project_rename",
        "appbuilder_project_retrieve",
        "appbuilder_project_save_secret",
    }
    """
    The operations that the SDK doesn't call.

    The cli's prompt commands, which it replaces with the chat api, and the reads of one related row of
    an LLMClient, or of one model of a Provider, whose lists it reads instead. And the cli's documents
    command, which lists, adds or removes the documents of a Vectorstore: the SDK doesn't cover it yet.

    Nor does it cover App Builder's api and the cli's app commands, a chat's attachments, feedback and
    transcription, and an MCPClient's pinned definitions yet. :mod:`smarter.models.chat` has the models of the
    chat's three.
    """

    def setUp(self):
        super().setUp()
        self.document = load("openapi.json")

    def operation(self, method: str, path: str) -> str:
        """The operationId of a request, from the document's path templates, or fail."""
        for template, item in self.document["paths"].items():
            pattern = "^/api/v1" + re.sub(r"\\{[^/]+\\}", "[^/]+", re.escape(template)) + "$"
            if re.match(pattern, path) and method.lower() in item:
                return item[method.lower()]["operationId"]
        raise self.failureException(f"{method} {path} is not in the platform's OpenAPI document.")

    def test_requests_are_published(self):
        """Every request of the SDK to a documented family is an operation, and the SDK calls every operation."""
        manifest = json.loads((CONTRACTS.parent / "sam" / "Guardrail.example.json").read_text(encoding="utf-8"))
        directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(directory.cleanup)
        upload = Path(directory.name) / "notes.txt"
        upload.write_text("Some notes.", encoding="utf-8")
        archive = Path(directory.name) / "weather-0.2.1.zip"
        archive.write_bytes(b"PK")

        def stream() -> None:
            with self.client.llm_clients.stream(12, "Hello") as events:
                list(events)

        calls = [
            lambda: self.client.manifests.apply(manifest),
            lambda: self.client.manifests.validate(manifest),
            lambda: self.client.manifests.get("Guardrail"),
            lambda: self.client.manifests.describe("Guardrail", "example"),
            lambda: self.client.manifests.delete("Guardrail", "example"),
            lambda: self.client.manifests.deploy("LLMClient", "example"),
            lambda: self.client.manifests.undeploy("LLMClient", "example"),
            lambda: self.client.manifests.logs("LLMClient", "example"),
            lambda: self.client.manifests.example_manifest("Guardrail"),
            lambda: self.client.manifests.json_schema("Guardrail"),
            self.client.whoami,
            self.client.version,
            self.client.status,
            self.client.kinds,
            self.client.llm_clients.list,
            lambda: self.client.llm_clients.retrieve("rMTAwMDAxMgx"),
            lambda: self.client.llm_clients.plugins(12),
            lambda: self.client.llm_clients.extensions(12),
            lambda: self.client.llm_clients.api_keys(12),
            lambda: self.client.llm_clients.custom_domains(12),
            self.client.guardrails.list,
            lambda: self.client.guardrails.retrieve("rMTAwMDAwMQx"),
            lambda: self.client.guardrails.evaluate(1, "hello"),
            lambda: self.client.guardrails.events(1, reviewed=False),
            self.client.secrets.list,
            lambda: self.client.secrets.retrieve(1),
            self.client.mcp_clients.list,
            lambda: self.client.mcp_clients.retrieve("rMTAwMDAwMQx"),
            lambda: self.client.mcp_clients.tools(1, refresh=True),
            lambda: self.client.mcp_clients.refresh(1),
            lambda: self.client.mcp_clients.call_tool(1, "add_numbers", {"a": 1, "b": 2}),
            self.client.vectorstores.list,
            lambda: self.client.vectorstores.retrieve("rMTAwMDAwMQx"),
            lambda: self.client.vectorstores.status(1),
            lambda: self.client.vectorstores.deploy(1),
            lambda: self.client.vectorstores.undeploy(1),
            lambda: self.client.vectorstores.documents(1),
            lambda: self.client.vectorstores.add_text(1, "Some text.", name="faq"),
            lambda: self.client.vectorstores.add_url(1, "https://example.com/page.html"),
            lambda: self.client.vectorstores.add_files(1, [upload]),
            lambda: self.client.vectorstores.delete_document(1, 2),
            lambda: self.client.vectorstores.search(1, "query"),
            lambda: self.client.vectorstores.snapshots(1),
            lambda: self.client.vectorstores.create_snapshot(1),
            lambda: self.client.vectorstores.restore(1, 3),
            self.client.llm_hosts.list,
            lambda: self.client.llm_hosts.retrieve("rMTAwMDAwMQx"),
            lambda: self.client.llm_hosts.status(1),
            lambda: self.client.llm_hosts.logs(1, tail=20),
            lambda: self.client.llm_hosts.plan(1),
            lambda: self.client.llm_hosts.deploy(1),
            lambda: self.client.llm_hosts.undeploy(1, purge=True),
            self.client.llm_hosts.report,
            lambda: self.client.llm_hosts.discover(query="llama"),
            lambda: self.client.llm_hosts.discover_manifest("BAAI/bge-m3"),
            self.client.plugins.list,
            lambda: self.client.plugins.retrieve(355),
            self.client.providers.list,
            lambda: self.client.providers.retrieve("openai"),
            lambda: self.client.providers.models("openai"),
            self.client.proxies.list,
            self.client.orchestrators.list,
            lambda: self.client.orchestrators.retrieve("rMTAwMDAwMQx"),
            lambda: self.client.orchestrators.run("rMTAwMDAwMQx", "Summarize the refund policy."),
            lambda: self.client.orchestrators.runs(1),
            lambda: self.client.orchestrators.run_status(1, 3),
            self.client.vectorsearches.list,
            lambda: self.client.vectorsearches.retrieve(1),
            lambda: self.client.vectorsearches.run("rMTAwMDAxMgx", "refunds", filter={"lang": "en"}),
            self.client.extensions.list,
            lambda: self.client.extensions.registry(refresh=True),
            lambda: self.client.extensions.retrieve("weather"),
            self.client.extensions.check_updates,
            lambda: self.client.extensions.install("weather", version="0.2.1"),
            lambda: self.client.extensions.upload(archive),
            lambda: self.client.extensions.enable("weather"),
            lambda: self.client.extensions.disable("weather"),
            lambda: self.client.extensions.update("weather"),
            lambda: self.client.extensions.rollback("weather", 3),
            lambda: self.client.extensions.configure("weather", values={"weather_api_url": None}),
            lambda: self.client.extensions.set_availability("weather", False, account_ids=[1]),
            lambda: self.client.extensions.uninstall("weather"),
            self.client.accounts.list,
            lambda: self.client.accounts.retrieve(1),
            self.client.accounts.users.list,
            lambda: self.client.accounts.users.retrieve(1),
            self.client.accounts.user_profiles.list,
            lambda: self.client.accounts.user_profiles.retrieve(1),
            self.client.accounts.contacts.list,
            lambda: self.client.accounts.contacts.retrieve(1),
            lambda: self.client.accounts.usage("7_days"),
            self.client.accounts.data_exports.overview,
            self.client.accounts.data_exports.start,
            lambda: self.client.accounts.data_exports.retrieve(7),
            self.client.history.sessions,
            lambda: self.client.history.session(1),
            self.client.history.tool_calls,
            lambda: self.client.history.tool_call(1),
            self.client.history.plugin_usage,
            lambda: self.client.history.plugin_use(1),
            lambda: self.client.journal.list(page=2, search="apply"),
            lambda: self.client.journal.retrieve("0" * 64),
            lambda: self.client.llm_clients.config(12),
            lambda: self.client.llm_clients.prompt("rMTAwMDAxMgx", "Hello"),
            stream,
        ]
        for call in calls:
            try:
                call()
            except SmarterError:
                pass  # the requests are answered with 404s: only their paths matter.
        self.assertEqual(len(self.requests), len(calls))
        called = {self.operation(request.method, request.url.path) for request in self.requests}
        published = {
            item[method]["operationId"]
            for item in self.document["paths"].values()
            for method in ("get", "post", "delete")
            if method in item
        }
        self.assertEqual(
            published - called, self.NOT_CALLED, "The platform publishes cli operations that the SDK doesn't call."
        )


class TestRecordedResponses(unittest.TestCase):
    """
    Test that the responses that the SDK's tests replay are valid under the platform's OpenAPI document.

    The responses were recorded from a real platform.

    A fixture that drifts from what the platform publishes would let the SDK's tests pass against a
    response that the platform never sends.
    """

    URI = "urn:smarter:openapi"

    FIXTURES = {
        "llmclients": ("/llm-clients/", "get"),
        "llmclient": ("/llm-clients/{id}/", "get"),
        "llmclient_plugins": ("/llm-clients/{id}/plugins/", "get"),
        "llmclient_extensions": ("/llm-clients/{id}/extensions", "get"),
        "config": ("/llm-clients/{id}/config/", "post"),
        "prompt": ("/llm-clients/{id}/prompt/", "post"),
        "prompt_workbench": ("/llm-clients/{id}/prompt/", "post"),
        "guardrails": ("/guardrails/", "get"),
        "guardrail_eval": ("/guardrails/{id}/evaluate/", "post"),
        "guardrail_events": ("/guardrails/{id}/events/", "get"),
        "secrets": ("/secrets/", "get"),
        "mcpclients": ("/mcpclients/", "get"),
        "mcp_tools": ("/mcpclients/{id}/tools/", "get"),
        "vectorstores": ("/vectorstores/", "get"),
        "llmhosts": ("/llmhosts/", "get"),
        "llmhost_status": ("/llmhosts/{id}/status/", "get"),
        "llmhost_plan": ("/llmhosts/{id}/plan/", "get"),
        "llmhost_report": ("/llmhosts/report/", "get"),
        "llmhost_discover": ("/llmhosts/discover/", "get"),
        "plugins": ("/plugins/", "get"),
        "proxy": ("/proxy/", "get"),
        "accounts": ("/accounts/", "get"),
        "users": ("/accounts/users/", "get"),
        "contacts": ("/accounts/contacts/", "get"),
        "history": ("/prompts/history/prompt/", "get"),
        "toolcalls": ("/prompts/history/tool-calls/", "get"),
        "journal": ("/journal/", "get"),
        "plugin_usage": ("/prompts/history/plugin-usage/", "get"),
        "user_profiles": ("/accounts/user-profiles/", "get"),
        "extensions": ("/extensions/", "get"),
        "extension_registry": ("/extensions/registry/", "get"),
        "extension": ("/extensions/{slug}/", "get"),
        "extension_action": ("/extensions/{slug}/availability/", "post"),
        "token_usage": ("/accounts/usage/", "get"),
        "data_export_overview": ("/accounts/data-exports/", "get"),
        "data_export": ("/accounts/data-exports/", "post", "202"),
        "data_export_refused": ("/accounts/data-exports/", "post", "429"),
        "vectorsearch_budget": ("/vectorsearches/{id}/vectorsearch/", "post", "402"),
        "orchestration_run": ("/orchestrators/{id}/runs/{run_id}/", "get"),
    }
    """Each fixture of tests/data/, by name, and the operation whose response it is: its 200, or the status named."""

    def test_fixtures_are_valid(self):
        """Each recorded response is valid under its operation's response schema for its status."""
        document = load("openapi.json")
        registry = Registry().with_resource(
            self.URI, Resource.from_contents(document, default_specification=DRAFT202012)
        )
        for name, (path, method, *status) in self.FIXTURES.items():
            with self.subTest(fixture=name):
                response = document["paths"][path][method]["responses"][status[0] if status else "200"]
                schema = response["content"]["application/json"]["schema"]
                schema = json.loads(json.dumps(schema).replace('"#/components/', f'"{self.URI}#/components/'))
                body = json.loads((CONTRACTS.parent / f"{name}.json").read_text(encoding="utf-8"))
                errors = [
                    f"{list(error.absolute_path)}: {error.message[:200]}"
                    for error in Draft202012Validator(schema, registry=registry).iter_errors(body)
                ]
                self.assertEqual(errors, [])
