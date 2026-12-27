"""
Prompt: A chat session: one conversation with an LLMClient, and its history.

See `Prompt <https://docs.smarter.sh/smarter-resources/smarter-prompt.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime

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


class SAMPromptMetadata(SAMModel):
    """The ``metadata`` of a Prompt, which identifies one chat session."""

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


class SAMPromptSpecConfig(SAMModel):
    """
    The LLMClient of a chat session, and the client that started it.

    Every field is read-only.
    """

    ipAddress: str | None = Field(None, title="Ipaddress")
    """
    The IP address from which the chat session was started.

    Read only.
    """
    llmclient: str | None = Field(None, title="Llmclient")
    """
    The name of the LLMClient that the person chatted with.

    Read only.
    """
    sessionKey: str | None = Field(None, title="Sessionkey")
    """
    The key that identifies the chat session.

    Read only.
    """
    url: str | None = Field(None, title="Url")
    """
    The URL at which the chat session was started.

    Read only.
    """
    userAgent: str | None = Field(None, title="Useragent")
    """
    The user agent of the browser or program that started the chat session.

    Read only.
    """


class SAMPromptStatus(SAMModel):
    """When a chat session was started, and when it last changed."""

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


class SAMPrompt(SAMModel):
    """The manifest of a Prompt: one chat session with an LLMClient."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Prompt.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-prompt.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMPromptMetadata
    """The name, description, version, tags and annotations of the Prompt."""
    spec: SAMPromptSpecConfig
    """The settings of the Prompt."""
    status: SAMPromptStatus | None = None
    """
    What Smarter reports about the Prompt.

    Read only: it is ignored when a manifest is applied.
    """
