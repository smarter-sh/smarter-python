"""
Catalog: What a business sells: its items, the choices that each offers, and their exact prices.

See `Catalog <https://docs.smarter.sh/smarter-resources/smarter-catalog.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, Any

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class SAMCatalogMetadata(SAMModel):
    """
    The ``metadata`` of a Catalog.

    An Interview names the catalog in its ``spec.order.catalog``.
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


class SAMCatalogSpecCategory(SAMModel):
    """A section of the menu, such as Pizzas."""

    model_config = ConfigDict(
        extra="forbid",
    )
    description: Annotated[str, Field(max_length=1000)] | None = Field(None, title="Description")
    """A short description of the category."""
    id: Annotated[str, Field(pattern=r"^[a-z0-9][-_a-z0-9]{0,49}$")] = Field(..., title="Id")
    """The id of the category, to which items refer."""
    name: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Name")
    """The name of the category, e.g. Pizzas."""


class SAMCatalogSpecItem(SAMModel):
    """An item that a customer can order, such as a Margherita."""

    model_config = ConfigDict(
        extra="forbid",
    )
    available: bool | None = Field(True, title="Available")
    """
    Whether a customer can order the item today.

    Defaults to true.
    """
    category: Annotated[str, Field(pattern=r"^[a-z0-9][-_a-z0-9]{0,49}$")] | None = Field(None, title="Category")
    """The id of the category that contains the item."""
    description: Annotated[str, Field(max_length=1000)] | None = Field(None, title="Description")
    """A description of the item, which the LLM can read to the customer."""
    id: Annotated[str, Field(pattern=r"^[a-z0-9][-_a-z0-9]{0,49}$")] = Field(..., title="Id")
    """The id of the item, to which the lines of an order refer."""
    maxQuantity: Annotated[int, Field(ge=1, le=99)] | None = Field(20, title="Maxquantity")
    """
    The largest quantity of the item, with the same choices, in one line of an order.

    Defaults to 20.
    """
    modifierGroups: list[Annotated[str, Field(pattern=r"^[a-z0-9][-_a-z0-9]{0,49}$")]] | None = Field(
        None, max_length=200, title="Modifiergroups"
    )
    """The ids of the modifier groups that apply to the item."""
    name: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Name")
    """The name of the item, e.g. Margherita."""
    price: Annotated[float, Field(ge=0.0)] | str = Field(..., title="Price")
    """
    The price of one item, before its modifiers.

    A modifier group whose pricing is replace sets the price instead.
    """
    removable: list[Annotated[str, Field(min_length=1, max_length=100)]] | None = Field(
        None, max_length=30, title="Removable"
    )
    """The ingredients that a customer can have left out."""
    tags: list[Annotated[str, Field(min_length=1, max_length=100)]] | None = Field(None, max_length=20, title="Tags")
    """Words that describe the item, e.g. vegetarian or spicy."""


class Pricing(Enum):
    """
    How an option's price changes the item's: add adds it, and replace makes it the item's price, e.g. a size. One of: ['add', 'replace'].

    Defaults to add.
    """

    add = "add"
    replace = "replace"


class SAMCatalogSpecModifierOption(SAMModel):
    """One option of a modifier group, such as Large or Mushrooms."""

    model_config = ConfigDict(
        extra="forbid",
    )
    available: bool | None = Field(True, title="Available")
    """
    Whether a customer can choose the option today.

    Defaults to true.
    """
    id: Annotated[str, Field(pattern=r"^[a-z0-9][-_a-z0-9]{0,49}$")] = Field(..., title="Id")
    """The id of the option, unique in its group."""
    name: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Name")
    """The name of the option, e.g. Large."""
    price: Annotated[float, Field(ge=0.0)] | str | None = Field("0", title="Price")
    """What it adds to the item's price, or, in a group whose pricing is replace, the item's price. Defaults to 0."""


class SAMCatalogSpecSource(SAMModel):
    """
    Where Smarter loads a Catalog's contents from, and how often: a url, a Plugin, or a tool of an MCPClient.

    Exactly one of ``url``, ``plugin`` and ``mcpClient`` is set. A Plugin and an MCPClient are found by name, as an
    LLMClient finds them (`ADR-043 <https://docs.smarter.sh/adr/043-name-resolution.html>`__), in the scopes of the Catalog's owner.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    arguments: dict[str, Any] | None = Field(None, title="Arguments")
    """
    The arguments of the Plugin's or the tool's call.

    Not with url. Optional.
    """
    mcpClient: Annotated[str, Field(min_length=1, max_length=100)] | None = Field(None, title="Mcpclient")
    """
    The name of an MCPClient, one of whose tools returns the Catalog's contents.

    Requires tool. Optional.
    """
    plugin: Annotated[str, Field(min_length=1, max_length=100)] | None = Field(None, title="Plugin")
    """
    The name of a Plugin, e.g. a SqlPlugin or an ApiPlugin, whose result is the Catalog's contents.

    Optional.
    """
    refreshMinutes: Annotated[int, Field(ge=5, le=10080)] | None = Field(60, title="Refreshminutes")
    """
    How often the Catalog is loaded again, 5 to 10080 minutes.

    Defaults to 60.
    """
    tool: Annotated[str, Field(min_length=1, max_length=100)] | None = Field(None, title="Tool")
    """
    The name of the MCPClient's tool.

    Only with mcpClient.
    """
    url: Annotated[str, Field(pattern=r"^https://", max_length=2000)] | None = Field(None, title="Url")
    """
    An https url that returns the Catalog's contents, as JSON or YAML, in the manifest's own schema.

    Optional.
    """


class SAMCatalogStatusLoad(SAMModel):
    """
    What the loads of a Catalog's contents from its source did.

    Read only.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    error: str | None = Field(None, title="Error")
    """
    Why the last load failed, or empty if it succeeded.

    The Catalog keeps its last good contents. Read only.
    """
    items: int | None = Field(0, title="Items")
    """
    The number of items in the last successful load.

    Read only.
    """
    loadedAt: datetime | None = Field(None, title="Loadedat")
    """
    When the contents were last loaded, or empty if never.

    Read only.
    """
    nextLoadAt: datetime | None = Field(None, title="Nextloadat")
    """
    When Smarter next loads the contents.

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


class SAMCatalogSpecModifierGroup(SAMModel):
    """
    A choice that changes an item, such as Size or Toppings.

    Items name the groups that apply to them, so that one group serves many items.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    description: Annotated[str, Field(max_length=1000)] | None = Field(None, title="Description")
    """The question that the group asks the customer."""
    id: Annotated[str, Field(pattern=r"^[a-z0-9][-_a-z0-9]{0,49}$")] = Field(..., title="Id")
    """The id of the group, to which items refer."""
    max: Annotated[int, Field(ge=1, le=50)] | None = Field(1, title="Max")
    """
    The largest number of options that a customer can choose.

    Defaults to 1.
    """
    min: Annotated[int, Field(ge=0, le=50)] | None = Field(0, title="Min")
    """
    The smallest number of options that a customer must choose.

    Defaults to 0.
    """
    name: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Name")
    """The name of the group, e.g. Size."""
    options: list[SAMCatalogSpecModifierOption] = Field(..., max_length=50, min_length=1, title="Options")
    """The options of the group, from 1 to 50."""
    pricing: Pricing | None = Field(Pricing.add, title="Pricing")
    """
    How an option's price changes the item's: add adds it, and replace makes it the item's price, e.g. a size. One of: ['add', 'replace'].

    Defaults to add.
    """


class SAMCatalogStatus(SAMModel):
    """
    The owner of a Catalog, and the result of the last load of its contents.

    Read only. The Interviews that take their orders from the Catalog are reported in ``dependencies``.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Catalog's owner.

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
    load: SAMCatalogStatusLoad | None = None
    """
    What the loads of the contents from the Catalog's source did, or empty for a Catalog without a source.

    Read only.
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
    The username of the Catalog's owner.

    Read only.
    """


class SAMCatalogSpec(SAMModel):
    """The ``spec`` of a Catalog manifest: the currency, and the menu, or the source from which it is loaded."""

    model_config = ConfigDict(
        extra="forbid",
    )
    categories: list[SAMCatalogSpecCategory] | None = Field(None, max_length=100, title="Categories")
    """The sections of the menu, in the order in which they are shown."""
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")] | None = Field("USD", title="Currency")
    """
    The ISO 4217 code of the prices' currency, e.g. EUR.

    Defaults to USD.
    """
    items: list[SAMCatalogSpecItem] | None = Field(None, max_length=1000, title="Items")
    """
    What can be ordered, 1 to 1000 items.

    Required, unless the Catalog has a source.
    """
    modifierGroups: list[SAMCatalogSpecModifierGroup] | None = Field(None, max_length=200, title="Modifiergroups")
    """The choices that change an item, such as Size or Toppings."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """
    source: SAMCatalogSpecSource | None = None
    """
    Where Smarter loads the categories, modifier groups and items from, instead of the manifest.

    Optional.
    """


class SAMCatalog(SAMModel):
    """The manifest of a Catalog: the items that a business sells, with their options and exact prices."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Catalog.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-catalog.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMCatalogMetadata
    """The name, description, version, tags and annotations of the Catalog."""
    spec: SAMCatalogSpec
    """The settings of the Catalog."""
    status: SAMCatalogStatus | None = None
    """
    What Smarter reports about the Catalog.

    Read only: it is ignored when a manifest is applied.
    """
