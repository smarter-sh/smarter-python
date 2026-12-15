"""
SAM model of the ``SqlConnection`` kind, generated from the Smarter Project's JSON Schema.

Do not edit: run ``scripts/generate_sam_models.py``. See :mod:`smarter.models.sam`.
"""

# The docstrings are the schema's descriptions, and the enum members are its values, as is.
# pylint: disable=line-too-long,invalid-name

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from smarter.models.sam.base import SAMModel


class Connection(SAMModel):
    """Smarter API - generic SQL Connection class."""

    authenticationMethod: str | None = Field("none", title="Authenticationmethod")
    """
    The authentication method to use for the connection.

    Example: 'Standard TCP/IP', 'Standard TCP/IP over SSH', 'LDAP User/Password'.
    """
    database: str = Field(..., title="Database")
    """
    The name of the database to connect to.

    Examples: 'sales' or 'mydb'.
    """
    dbEngine: str = Field(..., title="Dbengine")
    """A valid SQL database engine. Common db_engines: ['django.db.backends.postgresql', 'django.db.backends.mysql', 'django.db.backends.oracle', 'django.db.backends.sqlite3', 'django.db.backends.mssql', 'django.db.backends.sybase']."""
    hostname: str = Field(..., title="Hostname")
    """
    The remote host of the SQL connection.

    Should be a valid internet domain name. Example: 'localhost' or 'mysql.mycompany.com'.
    """
    maxOverflow: int | None = Field(10, title="Maxoverflow")
    """The maximum number of connections to allow beyond the pool size."""
    password: str | None = Field(None, title="Password")
    """The password."""
    poolSize: int | None = Field(5, title="Poolsize")
    """The size of the connection pool."""
    port: int | None = Field(None, title="Port")
    """
    The port of the SQL connection.

    Default values are assigned based on the dbEngine.
    """
    proxyHost: str | None = Field(None, title="Proxyhost")
    """
    The remote host of the SQL proxy connection.

    Should be a valid internet domain name.
    """
    proxyPassword: str | None = Field(None, title="Proxypassword")
    """The password for the proxy connection."""
    proxyPort: int | None = Field(None, title="Proxyport")
    """The port of the SQL proxy connection."""
    proxyUsername: str | None = Field(None, title="Proxyusername")
    """The username for the proxy connection."""
    sshKnownHosts: str | None = Field(None, title="Sshknownhosts")
    """The known_hosts file content for verifying SSH connections."""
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
    The timeout for the database connection in seconds.

    Default is 30 seconds.
    """
    useSsl: bool | None = Field(False, title="Usessl")
    """Whether to use SSL/TLS for the connection."""
    username: str | None = Field(None, title="Username")
    """The database username."""


class SAMConnectionCommonMetadata(SAMModel):
    """Smarter API Connection Manifest - common Metadata class."""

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
    """
    The description for this resource.

    Be brief. Keep it under 255 characters.
    """
    name: str = Field(..., title="Name")
    """The camelCase name of the manifest resource."""
    tags: list[str] | None = Field(None, title="Tags")
    """
    The tags of the manifest.

    Used for generic resource categorization and search. Example: ['tag1', 'tag2']
    """
    version: str | None = Field(..., title="Version")
    """
    The semantic version of the manifest.

    Example: 0.1.0
    """


class SAMDependency(SAMModel):
    """A resource that depends on the resource that a manifest describes."""

    kind: str = Field(..., title="Kind")
    """
    Kind[String]: The SAM kind of the resource that depends on this resource, e.g. LLMClient.

    Read only.
    """
    name: str = Field(..., title="Name")
    """
    Name[String]: The name of the resource that depends on this resource.

    Read only.
    """


class SAMSqlConnectionSpec(SAMModel):
    """Smarter API Sql Connection Manifest Connection.spec."""

    connection: Connection
    """SqlConnection.spec.connection[obj]: the connection settings of the SqlConnection."""


class SAMConnectionCommonStatus(SAMModel):
    """Smarter API Connection Manifest - Status class."""

    account_number: str = Field(..., title="Account Number")
    """
    Connection.status.account_number: The account owner of this Connection.

    Read only.
    """
    created: datetime = Field(..., title="Created")
    """
    The date in which this resource was created.

    Read only.
    """
    dependencies: list[SAMDependency] | None = Field(None, title="Dependencies")
    """
    Dependencies[List]: The resources that depend on this resource, and that must be deleted, or stop referring to it, before it can be deleted.

    Lists only the resources that you can read. Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    The date in which this resource was most recently changed.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    RecordLocator[String]: An optional identifier used to locate the resource record associated with this manifest.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    Connection.status.username: The Smarter user who created this Connection.

    Read only.
    """


class SAMSqlConnection(SAMModel):
    """Smarter API Manifest - SqlConnection Model."""

    apiVersion: str = Field(..., title="Apiversion")
    """
    ApiVersion[String]: Required.

    The API version of the AbstractSAMBase.
    """
    kind: str = Field(..., title="Kind")
    """
    Kind[String]: Required.

    The kind of resource described by the manifest.
    """
    metadata: SAMConnectionCommonMetadata
    """SqlConnection.metadata[obj]: Required, the SqlConnection metadata."""
    spec: SAMSqlConnectionSpec
    """SqlConnection.spec[obj]: Required, the SqlConnection specification."""
    status: SAMConnectionCommonStatus | None = None
    """
    SqlConnection.status[obj]: Optional, Read-only.

    Stateful status information about the SqlConnection.
    """
