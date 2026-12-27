"""
Orchestrator: Several LLMClients that work together on one objective, by a declared strategy.

See `Orchestrator <https://docs.smarter.sh/smarter-resources/smarter-orchestrator.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, Any

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class HarnessRole(Enum):
    """The part that an LLMClient plays in an Orchestrator."""

    planner = "planner"
    executor = "executor"
    critic = "critic"
    router = "router"
    summarizer = "summarizer"
    tool_caller = "tool_caller"


class OrchestrationStrategy(Enum):
    """How an Orchestrator coordinates its LLMClients."""

    sequential = "sequential"
    parallel = "parallel"
    supervisor = "supervisor"
    router = "router"
    semantic_router = "semantic_router"
    voting = "voting"
    debate = "debate"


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


class SAMOrchestratorHarnessConfig(SAMModel):
    """
    One of the LLMClients of an Orchestrator, and its role.

    ``llmClientName`` is resolved when the manifest is applied: in the account of ``accountNumber`` if it is given,
    and otherwise to the nearest LLMClient of that name in the owner's account tree (ADR-036, ADR-037).
    """

    accountNumber: str | None = Field(None, title="Accountnumber")
    """
    The account that the LLMClient belongs to, e.g. a department's, which the Orchestrator's owner must be able to read.

    Defaults to the nearest LLMClient of that name in the owner's account tree (ADR-036).
    """
    config: dict[str, Any] | None = Field(None, title="Config")
    """
    Settings that apply to the LLMClient only in this Orchestrator, e.g. its temperature.

    In the semantic_router strategy, they include the LLMClient's route: utterances, a list of example prompts that it answers; threshold, the similarity to one of them that an objective must reach, from 0 to 1, 0.3 by default; and fallback, true for the one LLMClient that answers the objectives that match no route.
    """
    executionOrder: Annotated[int, Field(ge=0)] | None = Field(0, title="Executionorder")
    """
    The position of the LLMClient in the order in which they run.

    Used by the sequential and supervisor strategies.
    """
    isActive: bool | None = Field(True, title="Isactive")
    """
    Whether the LLMClient takes part.

    An inactive one is skipped.
    """
    llmClientName: str = Field(..., title="Llmclientname")
    """The name of the LLMClient."""
    role: HarnessRole | None = HarnessRole.executor
    """
    The part this LLMClient plays in the Orchestrator: planner, executor, critic, router, summarizer or tool_caller.

    The supervisor strategy needs a planner, and the router strategy a router.
    """


class SAMOrchestratorMetadata(SAMModel):
    """The ``metadata`` of an Orchestrator: the name and description of a team of LLMClients."""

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


class SAMOrchestratorSpecConfig(SAMModel):
    """
    The LLMClients of an Orchestrator, and the strategy that coordinates them.

    Some strategies require particular roles: ``supervisor`` a planner, and ``router`` a router. ``voting`` and
    ``debate`` require at least two LLMClients.
    """

    harnesses: list[SAMOrchestratorHarnessConfig] = Field(..., min_length=1, title="Harnesses")
    """The LLMClients that work together, and the role of each."""
    isActive: bool | None = Field(True, title="Isactive")
    """Whether the Orchestrator can be run."""
    maxIterations: Annotated[int, Field(ge=1)] | None = Field(10, title="Maxiterations")
    """The largest number of iterations before the Orchestrator stops."""
    strategy: OrchestrationStrategy | None = OrchestrationStrategy.sequential
    """
    How the Orchestrator coordinates its LLMClients: sequential, parallel, supervisor, router, semantic_router, voting or debate.

    Supervisor needs a harness with role planner, router one with role router, semantic_router example prompts in each harness's config, and voting and debate at least two harnesses.
    """


class SAMOrchestratorStatus(SAMModel):
    """The owner of an Orchestrator, as ``smarter describe`` reports it."""

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Orchestrator's owner.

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
    The username of the Orchestrator's owner.

    Read only.
    """


class SAMOrchestratorSpec(SAMModel):
    """The ``spec`` of an Orchestrator manifest, whose ``config`` lists the LLMClients and their strategy."""

    config: SAMOrchestratorSpecConfig
    """The LLMClients that work together, and the strategy that coordinates them."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMOrchestrator(SAMModel):
    """The manifest of an Orchestrator: several LLMClients that work together on one objective."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Orchestrator.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-orchestrator.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMOrchestratorMetadata
    """The name, description, version, tags and annotations of the Orchestrator."""
    spec: SAMOrchestratorSpec
    """The settings of the Orchestrator."""
    status: SAMOrchestratorStatus | None = None
    """
    What Smarter reports about the Orchestrator.

    Read only: it is ignored when a manifest is applied.
    """
