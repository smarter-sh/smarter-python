"""
Proxy: A governed route to an LLM provider's own api, for applications that Smarter doesn't run.

See `Proxy <https://docs.smarter.sh/smarter-resources/smarter-proxy.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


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


class SAMProxyMetadata(SAMModel):
    """
    The ``metadata`` of a Proxy.

    The proxy's URL contains its ``name``.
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
    tags: list[str] | None = Field(None, title="Tags")
    """
    Labels for categorizing and finding resources.

    Example: ['support', 'english'].
    """
    version: str | None = Field(..., title="Version")
    """The author's own version of the manifest, as a semantic version, e.g. 0.1.0."""


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMProxySpecAuth(SAMModel):
    """The HTTP header in which the provider expects its API key."""

    model_config = ConfigDict(
        extra="forbid",
    )
    header: str | None = Field("Authorization", title="Header")
    """The HTTP header in which the provider expects its API key, e.g. Authorization (OpenAI), x-api-key (Anthropic) or x-goog-api-key (Google Gemini)."""
    scheme: str | None = Field("Bearer", title="Scheme")
    """
    The prefix of the API key in the header, e.g. Bearer.

    Empty or null for none, e.g. for x-api-key.
    """


class SAMProxyStatus(SAMModel):
    """
    The owner and URL of a Proxy, and the address to which it forwards requests.

    Read only. Besides ownership, it reports where the Proxy is, and where it forwards to.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Proxy's owner.

    Read only.
    """
    apiKeySecret: str | None = Field(None, title="Apikeysecret")
    """
    The name of the Secret whose API key is added to requests: spec.apiKey, else the Provider's.

    None if there is none. Read only.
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
    upstreamUrl: str | None = Field(None, title="Upstreamurl")
    """
    The base URL of the provider's API, to which requests are forwarded: spec.baseUrl, else the Provider's.

    Read only.
    """
    url: str | None = Field(None, title="Url")
    """The URL of the Proxy's passthrough endpoint, to use as the base URL of the provider's SDK: https://<name>.<domain>/ once spec.customDomain is verified, else /api/v1/proxy/<name>/ on the platform. Read only."""
    username: str = Field(..., title="Username")
    """
    The username of the Proxy's owner.

    Read only.
    """


class SAMProxySpec(SAMModel):
    """The ``spec`` of a Proxy manifest: the provider, and the rules that apply to every request."""

    model_config = ConfigDict(
        extra="forbid",
    )
    allowedPaths: list[str] | None = Field(None, title="Allowedpaths")
    """
    Glob patterns of the paths, relative to baseUrl, that callers may use, e.g. chat/completions or models/*.

    Empty allows every path.
    """
    apiKey: str | None = Field(None, title="Apikey")
    """
    The name of the Secret that contains the provider's API key.

    It must belong to, or be shared with, the manifest's owner. Defaults to the Provider's API key.
    """
    auth: SAMProxySpecAuth | None = None
    """
    How the provider expects its API key.

    Defaults to Authorization: Bearer.
    """
    baseUrl: str | None = Field(None, title="Baseurl")
    """
    The base URL of the provider's API, e.g. https://api.openai.com/v1/.

    Defaults to the Provider's base URL.
    """
    customDomain: str | None = Field(None, title="Customdomain")
    """The name of a CustomDomain of the owner's account, e.g. llm_example_com, on which the Proxy is also served once the domain is verified, at https://<name>.<domain>/, e.g. https://openai.llm.example.com/, whose root is the provider's base URL. Several Proxies may share a domain. Leave it out to serve the Proxy only at /api/v1/proxy/<name>/."""
    guardrails: list[str] | None = Field(None, title="Guardrails")
    """
    The names of the Guardrails that screen the requests that the Proxy relays, and the provider's answers.

    Example: ['pii_redaction_input']. Each must be a Guardrail that you own, or that is shared with you, such as Smarter's built-in guardrails. Input guardrails run on the caller's latest message before it is sent to the provider: a block is refused, in the provider API's own error format, and never reaches the provider. Output guardrails run on the answer before it is returned, streamed or not: a streamed answer is then read whole before any of it is returned. Only the conversation APIs are screened: chat/completions, completions, responses, messages and Gemini's generateContent.
    """
    headers: dict[str, str] | None = Field(None, title="Headers")
    """
    Other HTTP headers that are added to every request, e.g. anthropic-version.

    They replace the caller's headers of the same name.
    """
    isActive: bool | None = Field(True, title="Isactive")
    """
    Whether the Proxy forwards requests.

    An inactive Proxy refuses every request.
    """
    journalBodies: bool | None = Field(True, title="Journalbodies")
    """
    Whether the journal entry of each forwarded request keeps the request's and the response's bodies, i.e. the prompts and the completions, with their credentials redacted.

    Set it to false to keep only the method, path, status and token usage.
    """
    provider: str = Field(..., title="Provider")
    """
    The name of the Provider whose API the Proxy forwards to, e.g. openai.

    It must belong to, or be shared with, the manifest's owner.
    """
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """
    timeout: Annotated[int, Field(ge=1, le=600)] | None = Field(120, title="Timeout")
    """The largest number of seconds to wait for the provider's response."""


class SAMProxy(SAMModel):
    """The manifest of a Proxy: a governed route from an application to an LLM provider's API."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Proxy.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-proxy.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMProxyMetadata
    """The name, description, version, tags and annotations of the Proxy."""
    spec: SAMProxySpec
    """The settings of the Proxy."""
    status: SAMProxyStatus | None = None
    """
    What Smarter reports about the Proxy.

    Read only: it is ignored when a manifest is applied.
    """
