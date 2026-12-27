"""
Database: A MariaDB database that the platform creates, backs up and keeps for one application.

See `Database <https://docs.smarter.sh/smarter-resources/smarter-database.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Annotated

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class SAMDatabaseMetadata(SAMModel):
    """The ``metadata`` of a Database: the name and description of an application's database."""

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


class SAMDatabaseStatusScript(SAMModel):
    """
    A numbered SQL script that defines or changes the structure of the database.

    Read only.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    error: str | None = Field(None, title="Error")
    """
    The error with which the script failed, if it did.

    Read only.
    """
    finishedAt: datetime | None = Field(None, title="Finishedat")
    """
    When the script finished.

    Read only.
    """
    name: str = Field(..., title="Name")
    """
    The name of the script, which says what it changes.

    Read only.
    """
    number: int = Field(..., title="Number")
    """
    The position of the script in the order in which the scripts run.

    Read only.
    """
    status: str = Field(..., title="Status")
    """
    The state of the script: proposed, approved, running, done or failed.

    Read only.
    """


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


class SAMStorageLifecycle(SAMModel):
    """
    The lifecycle of the stored data, which determines when Smarter deletes it.

    There is no default, so that the retention of data is always a deliberate decision by the app's author. The owner is
    notified by email 30 days and 7 days before a deletion, and a final backup is retained for 30 days after it.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    deleteAfterDaysUnused: Annotated[int, Field(ge=60)] | None = Field(None, title="Deleteafterdaysunused")
    """
    Delete the data after this many days in which nobody used it, at least 60.

    Each use starts the count again. Example: 180.
    """
    deleteOn: date | None = Field(None, title="Deleteon")
    """
    Delete the data on this date, e.g. when a course ends.

    Example: 2027-06-30.
    """
    keepForever: bool | None = Field(None, title="Keepforever")
    """Set to true to keep the data until someone deletes the resource."""


class SAMDatabaseSpecConfig(SAMModel):
    """The configuration of a Database: its size limit and its lifecycle."""

    model_config = ConfigDict(
        extra="forbid",
    )
    lifecycle: SAMStorageLifecycle
    """When Smarter deletes the data."""
    limitMb: Annotated[int, Field(ge=1)] | None = Field(None, title="Limitmb")
    """
    The largest size that the database may reach, in megabytes.

    The platform sets the default and the upper limit. Example: 500.
    """


class SAMDatabaseStatus(SAMModel):
    """
    The state, size and address of a Database.

    Read only. It includes the name of the Secret that holds the owner's password, but never a password itself.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the resource's owner.

    Read only.
    """
    connection: str | None = Field(None, title="Connection")
    """
    The name of the SqlConnection through which SqlPlugins use the database.

    Read only.
    """
    created: datetime = Field(..., title="Created")
    """
    When the resource was created.

    Read only.
    """
    databaseName: str | None = Field(None, title="Databasename")
    """
    The name of the database on its server.

    Read only.
    """
    deletesOn: date | None = Field(None, title="Deleteson")
    """
    The date on which the lifecycle deletes the data, or empty if it never does.

    Read only.
    """
    dependencies: list[SAMDependency] | None = Field(None, title="Dependencies")
    """
    The resources that refer to this one.

    It can't be deleted until each of them is deleted, or no longer refers to it. Lists only the resources that you can read. Read only.
    """
    hostname: str | None = Field(None, title="Hostname")
    """
    The hostname of the database server.

    Read only.
    """
    isFull: bool | None = Field(False, title="Isfull")
    """
    Whether the limit is reached, so that no data can be added until some is deleted.

    Read only.
    """
    lastUsedAt: datetime | None = Field(None, title="Lastusedat")
    """
    When the data was last used.

    Read only.
    """
    limitBytes: int = Field(..., title="Limitbytes")
    """
    The largest size that the data may reach, in bytes.

    Read only.
    """
    measuredAt: datetime | None = Field(None, title="Measuredat")
    """
    When the size of the data was last measured.

    Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    ownerPasswordSecret: str | None = Field(None, title="Ownerpasswordsecret")
    """
    The name of the Secret that holds the password of the owner's login.

    Read only.
    """
    ownerUsername: str | None = Field(None, title="Ownerusername")
    """
    The username of the owner's own login, which has every privilege on this database.

    Read only.
    """
    percentUsed: int | None = Field(0, title="Percentused")
    """
    SizeBytes as a percentage of limitBytes.

    Read only.
    """
    port: int | None = Field(None, title="Port")
    """
    The port of the database server.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    scripts: list[SAMDatabaseStatusScript] | None = Field(None, title="Scripts")
    """
    The SQL scripts that changed the database, in order.

    Read only.
    """
    sizeBytes: int | None = Field(0, title="Sizebytes")
    """
    The size of the data when it was last measured, in bytes.

    Read only.
    """
    state: str = Field(..., title="State")
    """
    The state of the resource: pending, ready, failed, or deleted once its lifecycle has ended.

    Read only.
    """
    stateReason: str | None = Field(None, title="Statereason")
    """
    Why the resource can't be used, or empty if it can.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the resource's owner.

    Read only.
    """


class SAMDatabaseSpec(SAMModel):
    """The ``spec`` of a Database manifest, whose ``config`` sets the size limit and the lifecycle."""

    config: SAMDatabaseSpecConfig
    """The size limit and the lifecycle of the Database."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMDatabase(SAMModel):
    """The manifest of a Database: a MariaDB database that Smarter creates and backs up for one application."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Database.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-database.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMDatabaseMetadata
    """The name, description, version, tags and annotations of the Database."""
    spec: SAMDatabaseSpec
    """The settings of the Database."""
    status: SAMDatabaseStatus | None = None
    """
    What Smarter reports about the Database.

    Read only: it is ignored when a manifest is applied.
    """
