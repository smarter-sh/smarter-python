"""
User: A person who signs in to the platform, a member of one or more accounts.

See `User <https://docs.smarter.sh/smarter-resources/smarter-account.html>`__ in the Smarter documentation.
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


class SAMUserAccountMembership(SAMModel):
    """
    One entry of a User manifest's ``spec.accounts``: the person's membership of one account.

    A person can belong to several accounts, and have a different role in each. For example, an instructor administers
    the accounts of the two class sections that she teaches, and is an ordinary member of the evening course in which
    she is a student. Her manifest then has three entries.

    ``apply`` creates each membership that is missing, and updates the others. Removing an entry from the manifest does
    not end the membership, because that would delete every resource that the person owns in the account. An account may
    be listed only once.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """The number of an account that the User belongs to."""
    isAccountAdmin: bool | None = Field(False, title="Isaccountadmin")
    """
    Whether the User administers this account, and only this one: manages every resource in it.

    Default: false.
    """


class SAMUserMetadata(SAMModel):
    """
    The ``metadata`` of a User manifest: the identity of the user that the manifest describes.

    ``username`` is the name with which the person signs in. ``apply`` updates the user who has it, or creates them, and
    never changes a username. The other commands receive only a name, which they compare with the username, so give
    ``name`` and ``username`` the same value.

    A user has no description, version, tags or annotations of their own. Smarter stores these with each of the user's
    memberships of an account.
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
    username: str = Field(..., title="Username")
    """The username with which the person signs in."""
    version: str | None = Field(..., title="Version")
    """The author's own version of the manifest, as a semantic version, e.g. 0.1.0."""


class SAMUserSpecConfig(SAMModel):
    """
    The ``spec.config`` of a User manifest: the person's name, email address, status and password.

    ``apply`` copies these values onto the user, so a value that the manifest omits is replaced by its default.

    - ``isActive``: whether the user may sign in. The ``deploy`` and ``undeploy`` commands set the same value.
    - ``isStaff``: whether the user has access to the Django admin site, and administers every account to which they
      belong. To give someone authority over one account only, use ``isAccountAdmin`` in ``spec.accounts``.
    - ``passwordSecret``: the name of a Secret whose value becomes the user's password each time the manifest is
      applied. Omit it to leave the password unchanged. ``describe`` always returns null, and never shows which Secret
      was used.
    """

    email: str = Field(..., title="Email")
    """The person's email address."""
    firstName: str | None = Field(None, title="Firstname")
    """The person's first name."""
    isActive: bool = Field(..., title="Isactive")
    """Whether the person can sign in."""
    isStaff: bool | None = Field(False, title="Isstaff")
    """Whether the person can use the Django admin site, and administers every account to which they belong."""
    lastName: str | None = Field(None, title="Lastname")
    """The person's last name."""
    passwordSecret: str | None = Field(None, title="Passwordsecret")
    """
    The name of a Secret whose value becomes the User's password, each time the manifest is applied, e.g. the published password of a demonstration user.

    A manifest never holds a password itself. Only a superuser may set it.
    """


class SAMUserStatus(SAMModel):
    """
    The ``status`` of a User manifest: facts about the user that a manifest cannot set.

    ``describe`` returns it for an existing user, and ``apply`` ignores it.

    **Fields**

    - ``account_number``: the number of an account to which the user belongs. A user may belong to several, all of which
      a superuser sees in ``spec.accounts``.
    - ``username``: the username of the user that the manifest describes.
    - ``created``: the date and time at which the user joined the platform.
    - ``modified``: the user's last sign-in, or the same as ``created`` if they have never signed in.
    """

    account_number: str = Field(..., title="Account Number")
    """
    The number of an account to which the user belongs.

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
    The username with which the user signs in.

    Read only.
    """


class SAMUserSpec(SAMModel):
    """
    The ``spec`` of a User manifest: who the person is, and to which accounts they belong.

    ``config`` is required, and describes the person. ``accounts`` is optional: without it, the user becomes a member of
    the account of whoever applies the manifest.

    ``describe`` includes ``accounts`` only for a superuser, so that the administrators of one account cannot see to
    which others a user belongs.
    """

    accounts: list[SAMUserAccountMembership] | None = Field(None, title="Accounts")
    """
    The accounts that the User belongs to, e.g. the departments of an organization, each with whether the user administers it.

    Omitted, the user belongs to the account of whoever applies the manifest. Apply adds each membership that is missing and updates the others, but never removes one, which would delete every resource that the user owns in that account. A superuser may list any account; anyone else only accounts that they administer.
    """
    config: SAMUserSpecConfig
    """The person's name, email address, status and password."""


class SAMUser(SAMModel):
    """
    The manifest of a user: a person who can sign in to Smarter, and the accounts to which they belong.

    A person has one user on a platform, however many groups they belong to. An instructor who teaches two class
    sections has one User manifest, which lists the accounts of both sections.

    ``smarter apply`` creates or changes the user that a manifest describes, which only a superuser may do, and
    ``smarter describe`` returns the manifest of an existing user. For example:

    .. code-block:: yaml

        apiVersion: smarter.sh/v1
        kind: User
        metadata:
          name: maria
          username: maria
          description: Teaches Biology 101
          version: 1.0.0
        spec:
          config:
            firstName: Maria
            lastName: Example
            email: maria@example.com
            isActive: true
          accounts:
            - accountNumber: "1234-5678-9012"
              isAccountAdmin: true

    **Fields**

    - ``metadata``: the username, and a description of the person's role.
    - ``spec``: the person's name, email address and permissions, in ``config``, and the accounts to which they belong,
      in ``accounts``.
    - ``status``: what Smarter reports about the user, such as when they joined. It is read-only, and ignored in a
      manifest that is applied.

    A manifest never contains a password. ``spec.config.passwordSecret`` can name a Secret that contains one.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of User.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-account.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMUserMetadata
    """The name, description, version, tags and annotations of the User."""
    spec: SAMUserSpec
    """The settings of the User."""
    status: SAMUserStatus | None = None
    """
    What Smarter reports about the User.

    Read only: it is ignored when a manifest is applied.
    """
