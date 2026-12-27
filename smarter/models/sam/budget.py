"""
Budget: Spending limits, in US dollars or tokens, that the platform enforces on the resources that it lists.

See `Budget <https://docs.smarter.sh/smarter-resources/smarter-budget.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class SAMBudgetMetadata(SAMModel):
    """
    The ``metadata`` of a Budget manifest: the budget's name, description, version, tags and annotations.

    A budget has no owner, so its ``name`` is unique on the whole platform, not only within an account. Applying a
    manifest with the name of an existing budget changes that budget. Annotations appear in ``get`` and ``describe``,
    and ``get`` can filter by them.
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


class Action(Enum):
    """What happens when a limit is reached: block refuses further charges, and warn only sends a warning."""

    block = "block"
    warn = "warn"


class Period(Enum):
    """The length of a billing period, in which periodicLimit applies and duration is counted."""

    hour = "hour"
    day = "day"
    week = "week"
    month = "month"


class Unit(Enum):
    """The unit of the limits: US dollars, or tokens."""

    cost = "cost"
    tokens = "tokens"


class SAMBudgetSpecConfig(SAMModel):
    """
    The terms of a budget: how much may be spent, in what time, and what happens when a limit is reached.

    An allowance of $10 a month has a limit per billing period (``periodicLimit``). A project with a fixed price has a
    limit in total (``absoluteLimit``). A budget can have both, for example $10 a month and no more than $100
    altogether. The limits apply separately to each resource in ``spec.resources``, and a limit of 0 means that there is
    none.

    **Fields**

    - ``unit``: ``cost`` for limits in USD, or ``tokens`` for limits in LLM tokens.
    - ``period``: the billing period, ``hour``, ``day``, ``week`` or ``month``. Weeks begin on Monday.
    - ``duration``: the number of billing periods, counted from when the budget is attached, after which it no longer
      applies.
    - ``action``: ``block`` refuses further charges to the resource at a limit, and ``warn`` only reports it.
    - ``warningThreshold``: the percentage of a limit at which Smarter sends a warning, once per billing period.
    - ``message``: the text that a person reads when the budget blocks their request. Without one, they read a
      description of the limit that was reached.
    """

    absoluteLimit: Annotated[float, Field(ge=0.0)] | str | None = Field("0", title="Absolutelimit")
    """
    The most that may be spent in total, from when the budget is attached, in USD to the cent, or in tokens.

    0 means no limit.
    """
    action: Action | None = Field(Action.block, title="Action")
    """What happens when a limit is reached: block refuses further charges, and warn only sends a warning."""
    duration: Annotated[int, Field(ge=0)] | None = Field(0, title="Duration")
    """
    The billing periods, from when the budget is attached, after which it no longer applies.

    0 means never.
    """
    message: Annotated[str, Field(max_length=1000)] | None = Field(None, title="Message")
    """
    What people are told when the budget blocks their request.

    Defaults to a description of the limit that was reached.
    """
    period: Period | None = Field(Period.month, title="Period")
    """The length of a billing period, in which periodicLimit applies and duration is counted."""
    periodicLimit: Annotated[float, Field(ge=0.0)] | str | None = Field("0", title="Periodiclimit")
    """
    The most that may be spent in a billing period, in USD to the cent, or in tokens.

    0 means no limit.
    """
    unit: Unit | None = Field(Unit.cost, title="Unit")
    """The unit of the limits: US dollars, or tokens."""
    warningThreshold: Annotated[int, Field(ge=0, le=100)] | None = Field(80, title="Warningthreshold")
    """
    The percentage of a limit at which a warning is sent.

    0 means never.
    """


class Kind(Enum):
    """The kind of the resource, e.g. LLMClient."""

    Account = "Account"
    User = "User"
    AuthToken = "AuthToken"
    SmarterAuthToken = "SmarterAuthToken"
    ApiConnection = "ApiConnection"
    SqlConnection = "SqlConnection"
    StaticPlugin = "StaticPlugin"
    ApiPlugin = "ApiPlugin"
    SkillPlugin = "SkillPlugin"
    SqlPlugin = "SqlPlugin"
    WebsearchPlugin = "WebsearchPlugin"
    ImageSearchPlugin = "ImageSearchPlugin"
    FileLibraryPlugin = "FileLibraryPlugin"
    Plugin = "Plugin"
    LLMClient = "LLMClient"
    LLMHost = "LLMHost"
    LLMHostCompute = "LLMHostCompute"
    MCPClient = "MCPClient"
    Orchestrator = "Orchestrator"
    Provider = "Provider"
    Proxy = "Proxy"
    Vectorsearch = "Vectorsearch"


class SAMBudgetSpecResource(SAMModel):
    """
    One entry of a Budget manifest's ``spec.resources``: a resource on which the budget is enforced.

    An entry identifies the resource in one of two ways, never both:

    - **By kind and name**, with an optional ``accountNumber``, which defaults to the account of whoever applies the
      manifest. The ``name`` of an Account is its account number, and that of a User is the username.
    - **By** ``recordLocator``, such as ``llmclient-rc2x``, which identifies any resource.

    A User entry limits what the person spends in that one account. ``apply`` fails if the resource does not exist.
    """

    accountNumber: str | None = Field(None, title="Accountnumber")
    """
    The account that the resource belongs to.

    Defaults to your own.
    """
    kind: Kind | None = Field(None, title="Kind")
    """The kind of the resource, e.g. LLMClient."""
    name: str | None = Field(None, title="Name")
    """
    The resource's name.

    For an Account, its account number; for a User, the username.
    """
    recordLocator: str | None = Field(None, title="Recordlocator")
    """Any resource's record locator, e.g. llmclient-rc2x, in place of kind and name."""


class SAMBudgetStatusResource(SAMModel):
    """
    What one resource has spent against a budget, and whether the budget blocks it now.

    ``describe`` returns one for each resource to which the budget is attached and that the user may see. The amounts
    are in the budget's ``unit``, USD or tokens, and are measured when the command runs.

    **Fields**

    - ``startDate``: when the budget was attached. Earlier spending does not count.
    - ``periodicActual`` and ``periodicPercent``: the spending in the current billing period, and its percentage of
      ``periodicLimit``. The percentage is null if there is no such limit.
    - ``absoluteActual`` and ``absolutePercent``: the same for all spending since ``startDate``, against
      ``absoluteLimit``.
    - ``expiresAt``: when the budget ceases to apply, or null if it has no ``duration``.
    - ``isLocked`` and ``lockReason``: whether the budget refuses further charges to the resource, and which limit was
      reached.
    """

    absoluteActual: float | str = Field(..., title="Absoluteactual")
    """What the resource has spent since startDate."""
    absolutePercent: float | None = Field(None, title="Absolutepercent")
    """AbsoluteActual as a percentage of absoluteLimit."""
    expiresAt: datetime | None = Field(None, title="Expiresat")
    """When the budget stops applying to the resource."""
    isActive: bool = Field(..., title="Isactive")
    """Whether the budget is enforced on the resource."""
    isLocked: bool = Field(..., title="Islocked")
    """Whether the budget blocks further charges by the resource."""
    lockReason: str | None = Field(None, title="Lockreason")
    """The limit that was reached, if the resource is blocked."""
    periodicActual: float | str = Field(..., title="Periodicactual")
    """What the resource has spent in the current billing period."""
    periodicPercent: float | None = Field(None, title="Periodicpercent")
    """PeriodicActual as a percentage of periodicLimit."""
    recordLocator: str = Field(..., title="Recordlocator")
    """The record locator of the resource, e.g. llmclient-rc2x."""
    startDate: datetime = Field(..., title="Startdate")
    """When the budget was attached to the resource."""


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


class SAMBudgetSpec(SAMModel):
    """
    The ``spec`` of a Budget manifest: the limits in ``config``, and the resources to which they apply.

    ``resources`` is the complete list. ``apply`` attaches the budget to each resource in it, and detaches the budget
    from every other, which also unblocks those resources. A budget without resources is valid, and limits nothing until
    some are added.
    """

    config: SAMBudgetSpecConfig
    """How much may be spent, in what time, and what happens when a limit is reached."""
    resources: list[SAMBudgetSpecResource] | None = Field(None, max_length=1000, title="Resources")
    """
    The resources that the Budget is enforced on.

    Resources that are removed from the list are detached.
    """


class SAMBudgetStatus(SAMModel):
    """
    The ``status`` of a Budget manifest: the budget compared with the actual spending of each of its resources.

    ``describe`` returns it for an existing budget, and ``apply`` ignores it. ``resources`` contains only the resources
    whose budgets the user may see, so two users can receive different lists for the same budget. A superuser receives
    all of them.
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
    resources: list[SAMBudgetStatusResource] | None = Field(None, title="Resources")
    """
    The budget versus the actual spending of each resource.

    Read only.
    """


class SAMBudget(SAMModel):
    """
    The manifest of a budget: how much may be spent, over what time, and by whom.

    A budget might be an allowance of $10 a month for each student of a course, a limit of $10,000 for a client's
    project, or a rate limit of 50,000 tokens an hour for an application. It is a policy, not a pot of money: each
    person or resource to which it applies has the whole limit to itself.

    ``smarter apply`` creates or changes the budget that a manifest describes, which only a superuser may do. ``smarter
    describe`` returns its manifest, with what has been spent so far. For example:

    .. code-block:: yaml

        apiVersion: smarter.sh/v1
        kind: Budget
        metadata:
          name: biology_101_allowance
          description: Each student may spend $10 a month.
          version: 1.0.0
        spec:
          config:
            unit: cost
            period: month
            periodicLimit: 10.00
            action: block
          resources:
            - kind: User
              name: student1

    **Fields**

    - ``metadata``: the budget's name, which is unique on the platform, and what the budget is for.
    - ``spec``: the limits, in ``config``, and the people and resources to which they apply, in ``resources``.
    - ``status``: what each of the resources has spent, and whether the budget blocks it now. It is read-only, and
      ignored in a manifest that is applied.

    A user who isn't a superuser can describe only a budget that applies to them, or to something whose budgets they may
    see.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Budget.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-budget.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMBudgetMetadata
    """The name, description, version, tags and annotations of the Budget."""
    spec: SAMBudgetSpec
    """The settings of the Budget."""
    status: SAMBudgetStatus | None = None
    """
    What Smarter reports about the Budget.

    Read only: it is ignored when a manifest is applied.
    """
