"""
ApiPlugin: A tool that calls a web api, through an ApiConnection, and gives the LLM its response.

See `ApiPlugin <https://docs.smarter.sh/smarter-resources/llmtool/plugin/api.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, Any

from pydantic import ConfigDict, Field, PositiveInt

from smarter.models.sam.base import SAMModel


class ParameterType(Enum):
    """The JSON Schema data types that a parameter can have."""

    string = "string"
    number = "number"
    integer = "integer"
    boolean = "boolean"
    object = "object"
    array = "array"
    null = "null"


class RequestHeader(SAMModel):
    """One HTTP header of a request, such as ``Accept: application/json``."""

    name: str = Field(..., title="Name")
    """The name of the header, e.g. Accept."""
    value: str | int | float | bool = Field(..., title="Value")
    """The value of the header, e.g. application/json."""


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMDependency(SAMModel):
    """
    A reference to a dependent resource, in the ``status.dependencies`` of a manifest.

    A resource can't be deleted while other resources refer to it. ``status.dependencies`` lists them. For example, if
    the LLMClient ``support_bot`` lists the Guardrail ``pii_redactor`` in its ``spec.guardrails``, then ``describe``
    returns the Guardrail with the dependency ``{"kind": "LLMClient", "name": "support_bot"}``. To delete the Guardrail,
    first remove it from the LLMClient's manifest, or delete the LLMClient.

    The list contains only the resources that the caller may read. A deletion can therefore fail although the list is
    empty, because a resource in another account refers to this one.

    **Fields**

    - ``kind``: the dependent resource's SAM kind.
    - ``name``: the dependent resource's name.
    """

    kind: str = Field(..., title="Kind")
    """
    The dependent resource's SAM kind, e.g. LLMClient.

    Read only.
    """
    name: str = Field(..., title="Name")
    """
    The dependent resource's name, e.g. support_bot.

    Read only.
    """


class SAMPluginCommonMetadata(SAMModel):
    """
    The ``metadata`` of a plugin.

    An LLMClient lists the plugin by ``name`` in its ``spec.plugins``.
    """

    annotations: dict[str, str] | None = Field(
        None,
        examples=[{"acme.com/crm-account-id": "A-10042", "smarter.sh/llmclient/use-case": "customer support"}],
        title="Annotations",
    )
    """
    Annotations, as in Kubernetes: a map of keys to string values that clients and integrations attach to a resource for their own purposes, e.g. to associate it with a resource in another system.

    A key is an optional DNS-subdomain prefix that names its owner, then a slash and a name of one or more slash-separated segments, e.g. 'acme.com/crm-account-id'. The prefix 'smarter.sh' and its subdomains are reserved for the Smarter Project. Values are strings: unquoted YAML scalars such as true, 42 or dates are converted to strings, and structured data belongs in a JSON string. All annotations together are limited to 256 KiB. The list of one-key maps of older manifests, e.g. [{'acme.com/crm-account-id': 'A-10042'}], is also accepted.
    """
    description: str | None = Field(..., title="Description")
    """The purpose of the resource, in fewer than 255 characters."""
    name: str = Field(..., title="Name")
    """
    The name of the resource, in snake case, e.g. support_bot.

    At most 50 characters.
    """
    pluginClass: str = Field(..., title="Pluginclass")
    """
    The class of the plugin.

    One of: ['static', 'api', 'skill', 'sql', 'websearch', 'imagesearch', 'filelibrary'].
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    Labels for categorizing and finding resources.

    Example: ['support', 'english'].
    """
    version: str | None = Field(..., title="Version")
    """The author's own version of the manifest, as a semantic version, e.g. 0.1.0."""


class SAMPluginCommonSpecPrompt(SAMModel):
    """The LLM, and the settings, with which a prompt that uses the plugin is answered."""

    maxTokens: PositiveInt | None = Field(2048, title="Maxtokens")
    """
    The largest number of tokens in the LLM's answer.

    Defaults to 2048.
    """
    model: str | None = Field("gpt-6-luna", title="Model")
    """
    The model that answers the prompt.

    Defaults to gpt-6-luna. One of: ['chat-latest', 'gpt-4.1', 'gpt-4.1-2025-04-14', 'gpt-4.1-mini', 'gpt-4.1-mini-2025-04-14', 'gpt-4o', 'gpt-4o-2024-08-06', 'gpt-4o-2024-11-20', 'gpt-4o-mini', 'gpt-4o-mini-2024-07-18', 'gpt-5-search-api', 'gpt-5-search-api-2025-10-14', 'gpt-5.2', 'gpt-5.2-2025-12-11', 'gpt-5.4', 'gpt-5.4-2026-03-05', 'gpt-5.4-mini', 'gpt-5.4-mini-2026-03-17', 'gpt-5.5', 'gpt-5.5-2026-04-23', 'gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra', 'gpt-6-luna', 'gpt-6-sol', 'gpt-6.1-sol'].
    """
    provider: str | None = Field("openai", title="Provider")
    """
    The name of the Provider whose LLM answers the prompt, e.g. openai.

    Defaults to openai.
    """
    systemRole: Annotated[str, Field(max_length=32768)] = Field(..., title="Systemrole")
    """
    The instructions that tell the LLM how to use the data that the plugin returns.

    Specific instructions give better answers. At most 32768 characters.
    """
    temperature: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(1.0, title="Temperature")
    """How much the LLM's answers vary, from 0, the most predictable, to 1, the most creative. Defaults to 1.0."""


class SAMPluginCommonSpecSelector(SAMModel):
    """When a plugin's tool is offered to the LLM: always, or only for prompts that contain a search term."""

    directive: str = Field(..., title="Directive")
    """
    When the plugin's tool is offered to the LLM.

    One of: ['search_terms', 'always'].
    """
    searchTerms: list[str] | None = Field(None, title="Searchterms")
    """
    The words that offer the tool to the LLM when one of them is in the prompt.

    Only with the directive search_terms. Terms of one or two words work best, in a list of a few dozen at most.
    """


class SAMPluginCommonStatus(SAMModel):
    """The owner of a plugin, as ``smarter describe`` reports it."""

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Plugin's owner.

    Read only.
    """
    created: datetime = Field(..., title="Created")
    """
    When the resource was created.

    Read only.
    """
    dependencies: list[SAMDependency] | None = Field(None, title="Dependencies")
    """
    The resources that refer to this one.

    It can't be deleted until each of them is deleted, or no longer refers to it. Lists only the resources that you can read. Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the Plugin's owner.

    Read only.
    """


class TestValue(SAMModel):
    """The value that a parameter takes when the query or request is tested."""

    name: str = Field(..., title="Name")
    """The name of the parameter."""
    value: Any = Field(..., title="Value")
    """The value that the parameter takes in a test."""


class UrlParam(SAMModel):
    """One parameter of a request's query string, such as ``units=metric``."""

    key: str = Field(..., title="Key")
    """The name of the parameter, e.g. units."""
    value: str | int | float | bool = Field(..., title="Value")
    """The value of the parameter, e.g. metric."""


class Parameter(SAMModel):
    """
    A parameter of a tool, which the LLM supplies when it calls the tool.

    This structure is
    intended to match that which is used in the OpenAPI
    function calling specification.
    It is used to define the parameters that a plugin can accept,
    and also for creating the function calling prompt api.
    """

    default: Any | None = Field(None, title="Default")
    """The value that is used when the LLM supplies none."""
    description: str | None = Field(None, title="Description")
    """
    What the parameter means.

    The LLM reads it to decide which value to pass.
    """
    enum: list[str] | None = Field(None, title="Enum")
    """
    The only values that the parameter accepts.

    Example: ['Celsius', 'Fahrenheit'].
    """
    name: str = Field(..., title="Name")
    """The name of the parameter, e.g. city."""
    required: bool | None = Field(False, title="Required")
    """
    Whether the LLM must supply a value.

    Defaults to false.
    """
    type: ParameterType
    """The JSON Schema data type of the parameter: string, number, integer, boolean, object, array or null."""


class ApiData(SAMModel):
    """The HTTP request that an ApiPlugin sends, and the parameters that the LLM supplies for it."""

    body: dict[str, Any] | list[Any] | None = Field(None, title="Body")
    """The JSON body of the request, if it has one."""
    endpoint: Annotated[str, Field(max_length=255)] = Field(..., title="Endpoint")
    """
    The endpoint path for the API.

    Example: '/v1/weather'. {name} stands for the value of a parameter. Here, and in the values of urlParams, headers and body, {smarter_user_id} stands for the id of the chat's signed-in user, which Smarter supplies. A plugin that uses it is offered to the LLM only in authenticated sessions.
    """
    headers: list[RequestHeader] | None = Field(None, title="Headers")
    """
    The HTTP headers of the request.

    Example: [{'name': 'Accept', 'value': 'application/json'}].
    """
    limit: Annotated[int, Field(gt=1)] | None = Field(100, title="Limit")
    """
    The largest number of records to return to the LLM.

    Defaults to 100.
    """
    method: Annotated[str, Field(max_length=10)] | None = Field("GET", title="Method")
    """
    The HTTP method of the request.

    Defaults to GET.
    """
    parameters: list[Parameter] = Field(..., min_length=1, title="Parameters")
    """
    The values that the LLM passes to the API, at least one: each one's name, data type and description.

    Example: [{'name': 'city', 'type': 'string', 'description': 'City name', 'required': true}]
    """
    testValues: list[TestValue] | None = Field(None, title="Testvalues")
    """
    The value that each parameter takes in a test.

    Example: [{'name': 'city', 'value': 'San Francisco'}].
    """
    urlParams: list[UrlParam] | None = Field(None, title="Urlparams")
    """
    The parameters of the request's query string.

    Example: [{'key': 'units', 'value': 'metric'}].
    """


class SAMApiPluginSpec(SAMModel):
    """The ``spec`` of an ApiPlugin manifest: the ApiConnection to use, and the request to send."""

    apiData: ApiData
    """The request to send, and the parameters that the LLM supplies for it."""
    connection: str = Field(..., title="Connection")
    """The name of the ApiConnection through which the request is sent."""
    prompt: SAMPluginCommonSpecPrompt
    selector: SAMPluginCommonSpecSelector
    """When the plugin's tool is offered to the LLM."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMApiPlugin(SAMModel):
    """The manifest of an ApiPlugin: a tool with which an LLM calls a web API."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of ApiPlugin.",
                "url": "https://docs.smarter.sh/smarter-resources/llmtool/plugin/api.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMPluginCommonMetadata
    """The name, description, version, tags and annotations of the Plugin."""
    spec: SAMApiPluginSpec
    """The settings of the ApiPlugin."""
    status: SAMPluginCommonStatus | None = None
    """
    What Smarter reports about the Plugin.

    Read only: it is ignored when a manifest is applied.
    """
