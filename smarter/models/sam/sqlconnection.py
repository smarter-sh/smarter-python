"""
SqlConnection: How to reach a SQL database that exists already: its engine, address, login and pool.

See `SqlConnection <https://docs.smarter.sh/smarter-resources/smarter-connection.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class Connection(SAMModel):
    """The address of a SQL database, and the login, TLS, proxy and pool settings with which Smarter connects to it."""

    authenticationMethod: str | None = Field("none", title="Authenticationmethod")
    """
    How to reach the server and sign in to it.

    One of: ['none', 'tcpip', 'tcpip_ssh', 'ldap_user_pwd'].
    """
    database: str = Field(..., title="Database")
    """The name of the database, e.g. sales."""
    dbEngine: str = Field(..., title="Dbengine")
    """The database engine. One of: ['django.db.backends.postgresql', 'django.db.backends.mysql', 'django.db.backends.oracle', 'django.db.backends.sqlite3', 'django.db.backends.mssql', 'django.db.backends.sybase']."""
    hostname: str = Field(..., title="Hostname")
    """The hostname of the database server, e.g. mysql.example.com."""
    maxOverflow: int | None = Field(10, title="Maxoverflow")
    """The number of connections that may be opened in addition to poolSize."""
    password: str | None = Field(None, title="Password")
    """The name of the Secret that holds the password for the database."""
    poolSize: int | None = Field(5, title="Poolsize")
    """The number of connections that are kept open for reuse."""
    port: int | None = Field(None, title="Port")
    """
    The port of the database server.

    Defaults to the usual port of the dbEngine.
    """
    proxyHost: str | None = Field(None, title="Proxyhost")
    """The hostname of the SSH server or proxy through which to reach the database."""
    proxyPassword: str | None = Field(None, title="Proxypassword")
    """The name of the Secret that holds the password for the SSH server or proxy."""
    proxyPort: int | None = Field(None, title="Proxyport")
    """The port of the SSH server or proxy."""
    proxyUsername: str | None = Field(None, title="Proxyusername")
    """The username for the SSH server or proxy."""
    sshKnownHosts: str | None = Field(None, title="Sshknownhosts")
    """The contents of a known_hosts file, with which the SSH server's identity is verified."""
    sslCa: str | None = Field(None, title="Sslca")
    """
    The Certificate Authority (CA) certificate that verifies the server: PEM content, beginning with -----BEGIN, never a file path.

    Without it, the server is verified against the system's CAs.
    """
    sslCert: str | None = Field(None, title="Sslcert")
    """The client's SSL certificate, if the server requires one: PEM content, beginning with -----BEGIN, never a file path."""
    sslKey: str | None = Field(None, title="Sslkey")
    """The client certificate's key: PEM content, beginning with -----BEGIN, never a file path."""
    timeout: int | None = Field(30, title="Timeout")
    """
    The number of seconds to wait for a connection.

    Defaults to 30.
    """
    useSsl: bool | None = Field(False, title="Usessl")
    """Whether to encrypt the connection with TLS."""
    username: str | None = Field(None, title="Username")
    """The username with which to sign in to the database."""


class SAMConnectionCommonMetadata(SAMModel):
    """
    The ``metadata`` of a connection.

    An ApiPlugin or SqlPlugin names the connection in its ``spec.connection``.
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


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMSqlConnectionSpec(SAMModel):
    """The ``spec`` of a SqlConnection manifest, which holds the ``connection`` settings."""

    connection: Connection
    """The address of the database, and the login, TLS, proxy and pool settings with which to connect to it."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMConnectionCommonStatus(SAMModel):
    """The owner of a connection, as ``smarter describe`` reports it."""

    account_number: str = Field(..., title="Account Number")
    """
    The account number of the Connection's owner.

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
    The username of the Connection's owner.

    Read only.
    """


class SAMSqlConnection(SAMModel):
    """The manifest of a SqlConnection: how to reach a SQL database that already exists."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of SqlConnection.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-connection.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMConnectionCommonMetadata
    """The name, description, version, tags and annotations of the SqlConnection."""
    spec: SAMSqlConnectionSpec
    """The settings of the SqlConnection."""
    status: SAMConnectionCommonStatus | None = None
    """
    What Smarter reports about the SqlConnection.

    Read only: it is ignored when a manifest is applied.
    """
