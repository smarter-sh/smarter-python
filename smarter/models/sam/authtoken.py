"""
AuthToken: A Smarter api key, with which a program calls the Smarter API, an LLMClient or a Proxy.

See `AuthToken <https://docs.smarter.sh/smarter-resources/smarter-authtoken.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class SAMAuthTokenMetadata(SAMModel):
    """
    The ``metadata`` of an API key's manifest: its name, and what the key is for.

    A good name says which program has the key, such as ``website_chat`` or ``nightly_backup``, because the token itself
    can't be shown again. Together with the owner's username, the name identifies the key: applying a manifest with a
    name that the owner already uses changes that key, and applying one with a new name creates another.

    **Fields**

    - ``name``: in snake case.
    - ``description``: what the key is for.
    - ``version``: the author's own version of the manifest, e.g. ``1.0.0``.
    - ``tags`` and ``annotations``: for organizing keys, for example by team or client.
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


class SAMAuthTokenSpecConfig(SAMModel):
    """
    The settings of an API key: who owns it, whether it works, and from which networks.

    The key acts as its owner, with the owner's permissions. Users can manage their own keys, and an account's
    administrator can also manage those of the account's other users.

    **Fields**

    - ``username``: the owner's Smarter username.
    - ``isActive``: whether requests with the key are accepted. The default is false, so a manifest that omits it
      creates a key that doesn't work yet, or turns an existing one off. In an account for students, activating a key
      deletes the student's other keys in that account.
    - ``allowedNetworks``: the networks from which the key may be used, such as ``203.0.113.0/24``. A single address is
      accepted, and becomes a network of one address. If the list is empty or omitted, the key may be used from
      anywhere.
    """

    allowedNetworks: list[str] | None = Field(
        None, examples=[["203.0.113.0/24", "2001:db8::/32"]], title="Allowednetworks"
    )
    """
    The networks, as CIDR ranges such as 203.0.113.0/24 or 2001:db8::/32, that the key may be used from.

    A request from any other address is refused with 403. Empty for anywhere.
    """
    isActive: bool | None = Field(False, title="Isactive")
    """
    Whether the API key works.

    A request with an inactive key is refused.
    """
    username: str = Field(..., title="Username")
    """
    The username of the key's owner.

    The key acts with the owner's permissions.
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


class SAMAuthTokenSpec(SAMModel):
    """
    The ``spec`` of an API key's manifest: how the author wants the key to be set up.

    It has one section, ``config``, with the key's owner, whether the key is active, and the networks from which it may
    be used. ``smarter apply`` changes the key to match it, and ``smarter describe`` returns the key's current settings
    in the same form.

    A key can't be shared, so its spec has no ``sharing`` field. Everyone who needs access to Smarter has a key of their
    own.
    """

    config: SAMAuthTokenSpecConfig
    """The owner of the API key, whether it works, and the networks from which it can be used."""


class SAMAuthTokenStatus(SAMModel):
    """
    What Smarter reports about an API key: when it was created, changed and last used.

    ``smarter describe`` returns it in the manifest of the key. It is read-only: a status in a manifest that is applied
    is ignored.

    **Fields**

    - ``lastUsedAt``: when the key last authenticated a request, to within a minute, or null if it never did. A key that
      wasn't used for months can probably be deleted.
    - ``recordLocator``: identifies the key in Smarter's reports, budgets and journal. It contains the key's public id,
      not its token.
    - ``created`` and ``modified``: when the key was created, and when it last changed.
    - ``dependencies``: the LLMClients that list the key, which must be changed or deleted before the key can be.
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
    lastUsedAt: datetime | None = Field(None, title="Lastusedat")
    """
    When the API key was last used.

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


class SAMAuthToken(SAMModel):
    """
    The manifest of an API key, with which a program calls Smarter as the user who owns the key.

    ``smarter apply`` creates or changes the key that a manifest describes, and ``smarter describe`` returns the
    manifest of an existing key. For example, the following key works only from the network of a company's web servers:

    .. code-block:: yaml

        apiVersion: smarter.sh/v1
        kind: AuthToken
        metadata:
          name: website_chat
          description: The chat window of www.example.com
          version: 1.0.0
        spec:
          config:
            username: jdoe
            isActive: true
            allowedNetworks:
              - 203.0.113.0/24

    **The token is not in the manifest**

    The token is the secret that the program sends. Neither ``smarter apply`` nor ``smarter describe`` returns it, and
    Smarter can't show it later. To get a key whose token you can use, issue it in the web console, which displays the
    token once. You can then manage the key with a manifest of the same name.

    **Fields**

    - ``metadata``: the key's name, and what it is for.
    - ``spec``: the key's owner, whether it is active, and from where it may be used.
    - ``status``: when the key was created, changed and last used. It is read-only, and absent from a manifest that is
      applied.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of AuthToken.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-authtoken.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMAuthTokenMetadata
    """The name, description, version, tags and annotations of the AuthToken."""
    spec: SAMAuthTokenSpec
    """The settings of the AuthToken."""
    status: SAMAuthTokenStatus | None = None
    """
    What Smarter reports about the AuthToken.

    Read only: it is ignored when a manifest is applied.
    """
