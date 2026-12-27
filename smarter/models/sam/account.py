"""
Account: An organization, or a part of one, such as a company, a department or a course: the owner of its resources.

See `Account <https://docs.smarter.sh/smarter-resources/smarter-account.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class SAMAccountMetadata(SAMModel):
    """
    The ``metadata`` of an Account manifest: the account's name and, optionally, its number.

    ``name`` identifies the account to every command, such as ``smarter describe account acme``. Other manifests refer
    to the account by its number instead, for example in a User's ``spec.accounts``.

    Set ``accountNumber`` when an organization applies the same manifests to several platforms, so that its accounts
    have the same numbers on each of them. The number takes effect only when the manifest creates the account. If it
    differs from the number of the existing account, or belongs to another account, the manifest is refused.
    """

    accountNumber: str | None = Field(None, title="Accountnumber")
    """
    The 12-digit number of the Smarter Account, in the format '####-####-####'.

    Applying a manifest that creates the account gives it this number, so that an organization's accounts have the same numbers on every platform; omitted, a new account gets a random one. It never changes: a manifest whose number differs from its existing account's is refused.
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


class SAMAccountSpecConfig(SAMModel):
    """
    The settings of an account: its contact details, its place in the tree of accounts, and what it shares.

    Only ``companyName`` is required, which is the name of whatever the account stands for, such as ``Acme Corp`` or
    ``Biology 101, Section 2``. ``apply`` copies every setting onto the account, so a value that the manifest omits is
    replaced by its default.

    **Contact details**: the name, address and telephone number, and the ``country``, ``language``, ``timezone`` and
    ``currency`` that the account uses. The last four must be valid ISO 3166, BCP 47, IANA and ISO 4217 values.

    **The tree of accounts**

    - ``parent``: the number of the account above this one, such as a department's company. Without it, the account is
      directly under the Smarter account, which is the root of the tree.
    - ``shareScope``: the number of this account, or of one above it. Every account from there down may read this
      account's resources. Without it, the account shares nothing.
    - ``useSharedResources``: whether this account, and every account under it, may use what accounts elsewhere in the
      tree share. The Smarter account's resources are always available.

    **Courses**: ``hasStudents`` marks the account of a course, whose users are students. A student has at most one
    active API key in the account, and receives it by email when an administrator adds them with ``manage.py
    create_user``.
    """

    address1: str | None = Field(None, title="Address1")
    """The street address of the organization."""
    address2: str | None = Field(None, title="Address2")
    """The second line of the street address, e.g. a suite or floor."""
    city: str | None = Field(None, title="City")
    """The city of the organization's address."""
    companyName: str = Field(..., title="Companyname")
    """The legal name of the organization, for invoices and correspondence."""
    country: str | None = Field("US", title="Country")
    """
    The two-letter ISO 3166 code of the organization's country.

    Defaults to US.
    """
    currency: str | None = Field("USD", title="Currency")
    """
    The ISO 4217 code of the organization's currency.

    Defaults to USD.
    """
    hasStudents: bool | None = Field(False, title="Hasstudents")
    """
    Whether this Account is a course's, whose users are students.

    Each of them is emailed an API key when they are added, and has at most one active key. Omitted means no.
    """
    language: str | None = Field("en-US", title="Language")
    """
    The BCP 47 tag of the organization's language.

    Defaults to en-US.
    """
    parent: str | None = Field(None, title="Parent")
    """
    The account number of the Account above this one in its organization, e.g. a department's company.

    Omitted means directly under the Smarter account, the root of the account tree.
    """
    phoneNumber: str | None = Field(None, title="Phonenumber")
    """The organization's main telephone number."""
    postalCode: str | None = Field(None, title="Postalcode")
    """The postal code of the organization's address."""
    shareScope: str | None = Field(None, title="Sharescope")
    """
    The account number of this Account or one of its ancestors, whose whole subtree may read this account's resources, e.g. an IT department that shares its Secrets and Connections with its company.

    Omitted means that the account shares nothing.
    """
    state: str | None = Field(None, title="State")
    """The state or province of the organization's address."""
    timezone: str | None = Field("America/New_York", title="Timezone")
    """
    The IANA name of the organization's time zone.

    Defaults to America/New_York.
    """
    useSharedResources: bool | None = Field(True, title="Usesharedresources")
    """
    Whether this Account, and every one under it, may use what accounts outside its own subtree share.

    The Smarter account's resources, e.g. its Providers, are always shared. Omitted means yes.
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


class SAMAccountSpec(SAMModel):
    """
    The ``spec`` of an Account manifest, which contains only ``config``, the account's settings.

    An account's users are not part of its manifest. Each user has a User manifest, whose ``spec.accounts`` lists the
    accounts to which the user belongs.
    """

    config: SAMAccountSpecConfig
    """The account's contact details, its place in the tree of accounts, and what it shares."""


class SAMAccountStatus(SAMModel):
    """
    What Smarter reports about an account: when it was created and changed, and who belongs to it.

    ``smarter describe`` returns it in the manifest of the account. It is read-only: a status in a manifest that is
    applied is ignored.

    **Fields**

    - ``adminAccount``: the username of the account's administrator, the one with the lowest id if it has several. It is
      null if the account has no administrator.
    - ``recordLocator``: identifies the account in Smarter's reports and budgets.
    - ``created`` and ``modified``: when the account was created, and when it last changed.
    - ``dependencies``: the users who belong to the account.
    """

    adminAccount: str | None = Field(None, title="Adminaccount")
    """
    The username of the account's administrator.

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


class SAMAccount(SAMModel):
    """
    The manifest of an account: a group of users who belong together, whatever the group is in the real world.

    An account can stand for a company, a department, a class section, a research lab, or a client of a consultancy.
    Users belong to it, own resources in it, and share budgets and reports within it. Accounts form a tree, for example
    with a university above its departments, so a manifest for each of them describes the whole organization.

    ``smarter apply`` creates or changes the account that a manifest describes, and ``smarter describe`` returns the
    manifest of an existing one. Only a superuser may do either. For example:

    .. code-block:: yaml

        apiVersion: smarter.sh/v1
        kind: Account
        metadata:
          name: biology_101
          description: Biology 101, Section 2
          version: 1.0.0
        spec:
          config:
            companyName: Biology 101, Section 2
            parent: "1234-5678-9012"
            hasStudents: true

    **Fields**

    - ``metadata``: the account's name and, optionally, its number.
    - ``spec``: its contact details, its place in the tree, and what it shares.
    - ``status``: what Smarter reports about it, such as when it was created. It is read-only, and ignored in a manifest
      that is applied.

    The users of the account are not in its manifest: each has a User manifest, which lists the accounts to which the
    person belongs. A manifest can't delete an account, because the kind has no ``delete`` command.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Account.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-account.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMAccountMetadata
    """The name, description, version, tags and annotations of the Account."""
    spec: SAMAccountSpec
    """The settings of the Account."""
    status: SAMAccountStatus | None = None
    """
    What Smarter reports about the Account.

    Read only: it is ignored when a manifest is applied.
    """
