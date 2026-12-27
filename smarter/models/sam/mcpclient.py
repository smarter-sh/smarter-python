"""
MCPClient: A connection to one remote MCP server, whose tools an LLMClient offers to its LLM.

See `MCPClient <https://docs.smarter.sh/smarter-resources/smarter-mcpclient.html>`__ in the Smarter documentation.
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


class SAMMCPClientMetadata(SAMModel):
    """
    The ``metadata`` of an MCPClient.

    An LLMClient lists the MCPClient by ``name`` in its ``spec.mcpClients``.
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


class SAMMCPClientOAuthConfig(SAMModel):
    """
    The OAuth settings with which Smarter obtains access to an MCP server.

    The console's Authorize action runs the MCP authorization specification's flow: OAuth 2.1 with PKCE, the
    server's protected resource metadata (RFC 9728) and its authorization server's metadata (RFC 8414), and tokens
    bound to the server (RFC 8707). Smarter registers itself as a client (RFC 7591) unless ``clientId`` is set. See
    :mod:`smarter.apps.backoffice.mcpclient.oauth`.
    """

    clientId: str | None = Field(None, title="Clientid")
    """
    The client id that the authorization server issued to Smarter, for a server without Dynamic Client Registration.

    By default, Smarter registers itself.
    """
    clientSecret: str | None = Field(None, title="Clientsecret")
    """The name of the Smarter Secret that holds clientId's client secret, if it has one."""
    scope: str | None = Field(None, title="Scope")
    """
    The scopes to request, separated by spaces.

    By default, those that the MCP server asks for.
    """


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class AuthType(Enum):
    """
    How to authenticate with the MCP server.

    One of: ['none', 'api_key', 'bearer_token', 'oauth2']. oauth2 sends an OAuth access token as a bearer token: one that Smarter obtains and refreshes when the owner authorizes the MCPClient in the console, or one that the credentials Secret holds.
    """

    none = "none"
    api_key = "api_key"
    bearer_token = "bearer_token"
    oauth2 = "oauth2"


class Transport(Enum):
    """
    The MCP transport.

    One of: ['http', 'sse']. http is Streamable HTTP, and sse is the legacy HTTP+SSE transport.
    """

    http = "http"
    sse = "sse"


class SAMMCPClientSpecConfig(SAMModel):
    """The address of an MCP server, the credential for it, and which of its tools are offered to the LLM."""

    allowedResources: list[str] | None = Field(None, title="Allowedresources")
    """
    Glob patterns of the resource URIs that the LLM may read, e.g. docs://example.com/* .

    Empty means none.
    """
    allowedTools: list[str] | None = Field(None, title="Allowedtools")
    """
    Glob patterns of the tool names to offer the LLM, e.g. search_* .

    Empty means all of the tools that the server advertises.
    """
    apiKeyHeader: str | None = Field("X-API-Key", title="Apikeyheader")
    """
    The HTTP header that carries the API key.

    Only with an api_key credential.
    """
    authType: AuthType | None = Field(AuthType.none, title="Authtype")
    """
    How to authenticate with the MCP server.

    One of: ['none', 'api_key', 'bearer_token', 'oauth2']. oauth2 sends an OAuth access token as a bearer token: one that Smarter obtains and refreshes when the owner authorizes the MCPClient in the console, or one that the credentials Secret holds.
    """
    cacheTtl: Annotated[int, Field(ge=0, le=86400)] | None = Field(3600, title="Cachettl")
    """
    Seconds to cache the MCP server's tools, instructions and capabilities, and the results of its read-only tools and resource reads.

    0 disables caching.
    """
    confirmDestructive: bool | None = Field(True, title="Confirmdestructive")
    """
    Also ask the user before each call of a tool that the server doesn't mark read-only (readOnlyHint), or marks destructive (destructiveHint).

    The hints come from the server, so they can only add tools to requireConfirmation, never remove one.
    """
    credentials: str | None = Field(None, title="Credentials")
    """
    The name of the Smarter Secret containing the credential.

    Required unless authType is none.
    """
    endpointUrl: str = Field(..., title="Endpointurl")
    """The https URL of the MCP server's endpoint."""
    headers: dict[str, str] | None = Field(None, title="Headers")
    """
    Additional HTTP headers to send to the MCP server.

    They are not encrypted, so a credential belongs in a Secret, which credentials names.
    """
    includeInstructions: bool | None = Field(True, title="Includeinstructions")
    """Whether to add the MCP server's own instructions to the system prompt."""
    isActive: bool | None = Field(True, title="Isactive")
    """Whether the tools of the MCP server are offered to LLMClients."""
    oauth: SAMMCPClientOAuthConfig | None = None
    """
    For authType oauth2, how Smarter authorizes the MCPClient when its owner chooses Authorize in the console.

    Optional: without it, Smarter registers itself and requests the scopes that the server asks for.
    """
    pinTools: bool | None = Field(True, title="Pintools")
    """
    Offer the LLM a tool, and the server's instructions, only in a definition that was approved.

    The first definitions that Smarter reads are approved on sight; a tool whose description, schema or hints change later, or a new tool, waits for the owner's approval.
    """
    priority: Annotated[int, Field(ge=0)] | None = Field(100, title="Priority")
    """
    The position of the MCPClient in the order in which an LLMClient's MCPClients are offered to the LLM.

    Lower numbers come first.
    """
    requireApproval: list[str] | None = Field(None, title="Requireapproval")
    """
    Glob patterns of the tool names whose every call waits for an approver of the LLMClient's account, e.g. delete_* .

    The prompt waits until an approver allows or denies the call in the web console, or the request expires; a denied call never runs. The LLMClient's spec.config.approval says who the approvers are.
    """
    requireConfirmation: list[str] | None = Field(None, title="Requireconfirmation")
    """
    Glob patterns of the tool names that run only after the user allows each call, e.g. create_* .

    Smarter pauses the prompt and asks; a denied call never runs.
    """
    sendUserId: bool | None = Field(False, title="Senduserid")
    """
    Tell the MCP server who the chat's signed-in user is, with the X-Smarter-User-ID header of each tool call and resource read.

    The server's tools are then offered to the LLM only in authenticated sessions. Turn it on only for a server that you trust with your users' ids.
    """
    timeout: Annotated[int, Field(ge=1, le=120)] | None = Field(30, title="Timeout")
    """The number of seconds to wait for the MCP server to connect and respond."""
    transport: Transport | None = Field(Transport.http, title="Transport")
    """
    The MCP transport.

    One of: ['http', 'sse']. http is Streamable HTTP, and sse is the legacy HTTP+SSE transport.
    """


class SAMMCPClientStatus(SAMModel):
    """
    The owner of an MCPClient, and the result of its last connection to the MCP server.

    Read only. Besides ownership, it reports the result of the last connection to the MCP server.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the MCPClient's owner.

    Read only.
    """
    connectionStatus: str | None = Field(None, title="Connectionstatus")
    """
    The result of the last connection to the MCP server: unconfigured, connected, disconnected or error.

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
    lastConnected: datetime | None = Field(None, title="Lastconnected")
    """
    When Smarter last connected to the MCP server.

    Read only.
    """
    lastError: str | None = Field(None, title="Lasterror")
    """
    The error of the last failed connection, if any.

    Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    protocolVersion: str | None = Field(None, title="Protocolversion")
    """
    The MCP protocol version negotiated with the server.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    serverName: str | None = Field(None, title="Servername")
    """
    The name that the MCP server gave for itself.

    Read only.
    """
    serverVersion: str | None = Field(None, title="Serverversion")
    """
    The version that the MCP server gave for itself.

    Read only.
    """
    tools: list[str] | None = Field(None, title="Tools")
    """
    The names of the MCP server's tools that this MCPClient offers the LLM, as of the last connection.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the MCPClient's owner.

    Read only.
    """


class SAMMCPClientSpec(SAMModel):
    """The ``spec`` of an MCPClient manifest, whose ``config`` defines the connection."""

    config: SAMMCPClientSpecConfig
    """The address of the MCP server, the credential for it, and which of its tools are offered to the LLM."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMMCPClient(SAMModel):
    """The manifest of an MCPClient: a connection to a remote MCP server, whose tools an LLM can call."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of MCPClient.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-mcpclient.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMMCPClientMetadata
    """The name, description, version, tags and annotations of the MCPClient."""
    spec: SAMMCPClientSpec
    """The settings of the MCPClient."""
    status: SAMMCPClientStatus | None = None
    """
    What Smarter reports about the MCPClient.

    Read only: it is ignored when a manifest is applied.
    """
