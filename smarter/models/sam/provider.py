"""
Provider: An LLM provider's api, e.g. OpenAI's or Anthropic's: its address, and the Secret that holds its api key.

See `Provider <https://docs.smarter.sh/smarter-resources/smarter-provider.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import ConfigDict, EmailStr, Field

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


class SAMProviderMetadata(SAMModel):
    """
    The ``metadata`` of a Provider.

    LLMClients and Proxies name the provider in their ``provider`` field.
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


class Api(Enum):
    """
    The api that the Provider speaks: 'openai-chat-completions', OpenAI's v1/chat/completions, which most providers offer, or 'anthropic-messages', Anthropic's v1/messages.

    Smarter translates its requests into it.
    """

    openai_chat_completions = "openai-chat-completions"
    anthropic_messages = "anthropic-messages"


class SAMProviderSpecProvider(SAMModel):
    """
    The fields of a Provider: the vendor, its api, its API key's Secret, its default model, and its terms.

    Each one is copied into the field of the same name, in snake case, of
    :class:`~smarter.apps.backoffice.provider.models.Provider`.
    """

    api: Api | None = Field(Api.openai_chat_completions, title="Api")
    """
    The api that the Provider speaks: 'openai-chat-completions', OpenAI's v1/chat/completions, which most providers offer, or 'anthropic-messages', Anthropic's v1/messages.

    Smarter translates its requests into it.
    """
    api_key: str | None = Field(None, title="Api Key")
    """The name of the Secret that holds the API key for the vendor's API."""
    base_url: str | None = Field(None, title="Base Url")
    """The base URL of the vendor's API, e.g. https://api.openai.com/v1/."""
    connectivity_test_path: str | None = Field("", title="Connectivity Test Path")
    """
    The path, below base_url, that Smarter requests to test the connection and the API key, e.g. /models.

    It must answer a GET request with status 200.
    """
    contact_email: EmailStr | None = Field(None, title="Contact Email")
    """The email address for general questions to the vendor."""
    description: str | None = Field(None, title="Description")
    """A short description of the vendor and its models."""
    docs_url: str | None = Field(None, title="Docs Url")
    """The URL of the vendor's API documentation."""
    logo: str | None = Field(None, title="Logo")
    """The URL of the vendor's logo."""
    name: str = Field(..., title="Name")
    """
    The name of the Provider.

    Case sensitive. Must be unique and not empty, with no leading or trailing whitespace and no special characters. examples: 'OpenAI', 'GoogleAI', 'MetaAI'.
    """
    privacy_policy_url: str | None = Field(None, title="Privacy Policy Url")
    """The URL of the vendor's privacy policy."""
    support_email: EmailStr | None = Field(None, title="Support Email")
    """The email address of the vendor's technical support."""
    terms_of_service_url: str | None = Field(None, title="Terms Of Service Url")
    """The URL of the vendor's terms of service."""
    website_url: str | None = Field(None, title="Website Url")
    """The URL of the vendor's website."""


class SAMProviderStatus(SAMModel):
    """The state of a Provider, and the results of its verifications."""

    can_activate: bool | None = Field(True, title="Can Activate")
    """
    Whether the Provider meets the conditions to be activated.

    Read only.
    """
    contact_email_verified: datetime | None = Field(None, title="Contact Email Verified")
    """
    When the contact email address was verified.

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
    is_active: bool = Field(..., title="Is Active")
    """
    Whether the Provider can be used.

    Read only.
    """
    is_deprecated: bool = Field(..., title="Is Deprecated")
    """
    Whether the Provider is deprecated.

    Read only.
    """
    is_flagged: bool = Field(..., title="Is Flagged")
    """
    Whether the Provider has been flagged for review.

    Read only.
    """
    is_suspended: bool = Field(..., title="Is Suspended")
    """
    Whether the Provider is suspended.

    Read only.
    """
    is_verified: bool = Field(..., title="Is Verified")
    """
    Whether the Provider has passed its verification tests.

    Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    ownership_requested: EmailStr | None = Field(None, title="Ownership Requested")
    """
    The email address of the user who has asked to own the Provider.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    support_email_verified: datetime | None = Field(None, title="Support Email Verified")
    """
    When the support email address was verified.

    Read only.
    """
    tos_accepted_at: datetime | None = Field(None, title="Tos Accepted At")
    """
    When the vendor's terms of service were accepted.

    Read only.
    """
    tos_accepted_by: EmailStr | None = Field(None, title="Tos Accepted By")
    """The email address of the user who accepted the vendor's terms of service. Read only."""


class SAMProviderSpec(SAMModel):
    """
    The ``spec`` of a ``Provider`` manifest.

    Its one field, ``provider``, is a :class:`SAMProviderSpecProvider`.
    """

    provider: SAMProviderSpecProvider
    """The vendor, its API, and the Secret that holds the API key for it."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMProvider(SAMModel):
    """The manifest of a Provider: the API of an LLM vendor, such as OpenAI or Anthropic, and the API key for it."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Provider.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-provider.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMProviderMetadata
    """The name, description, version, tags and annotations of the Provider."""
    spec: SAMProviderSpec
    """The settings of the Provider."""
    status: SAMProviderStatus | None = None
    """
    What Smarter reports about the Provider.

    Read only: it is ignored when a manifest is applied.
    """
