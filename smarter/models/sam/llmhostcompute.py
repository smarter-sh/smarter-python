"""
LLMHostCompute: A kind of node, with or without GPUs, and its node group, that LLMHosts run on.

See `LLMHostCompute <https://docs.smarter.sh/smarter-resources/smarter-llmhost.html>`__ in the Smarter documentation.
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


class SAMLLMHostComputeCost(SAMModel):
    """The price of a node, from which Smarter estimates the cost of each LLMHost."""

    model_config = ConfigDict(
        extra="forbid",
    )
    currency: str | None = Field("USD", title="Currency")
    """The ISO 4217 code of the price's currency, e.g. USD."""
    perHour: Annotated[float, Field(ge=0.0)] | str | None = Field(None, title="Perhour")
    """The price of one node per hour, e.g. its on-demand price."""


class SAMLLMHostComputeGpu(SAMModel):
    """The GPUs of a node."""

    model_config = ConfigDict(
        extra="forbid",
    )
    count: Annotated[int, Field(ge=1, le=16)] = Field(..., title="Count")
    """The number of GPUs of each node."""
    memoryGb: Annotated[int, Field(ge=1)] = Field(..., title="Memorygb")
    """The memory of one GPU, in GB."""
    resource: str | None = Field("nvidia.com/gpu", title="Resource")
    """The Kubernetes extended resource that advertises the GPUs."""
    type: str = Field(..., title="Type")
    """The GPU model, e.g. L4, A10G, H100-80GB."""


class SAMLLMHostComputeMetadata(SAMModel):
    """
    The ``metadata`` of an LLMHostCompute.

    An LLMHost names the compute in its ``spec.compute``.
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


class SAMLLMHostComputeNode(SAMModel):
    """The instance type of a node, and its CPUs, memory and GPUs."""

    model_config = ConfigDict(
        extra="forbid",
    )
    amiType: str | None = Field(None, title="Amitype")
    """
    The EKS AMI type of the node, e.g. AL2023_x86_64_NVIDIA.

    Defaults to the NVIDIA type for a node with GPUs, and otherwise to the standard one.
    """
    capacityType: Annotated[str, Field(pattern=r"^(ON_DEMAND|SPOT)$")] | None = Field("ON_DEMAND", title="Capacitytype")
    """The purchase option of the instances: ON_DEMAND or SPOT."""
    cpu: Annotated[int, Field(ge=1)] = Field(..., title="Cpu")
    """The number of vCPUs of the node."""
    diskSizeGb: Annotated[int, Field(ge=20)] | None = Field(100, title="Disksizegb")
    """
    The size of the node's root volume, in GiB, which holds the container images.

    The model weights are on the LLMHosts' own volumes.
    """
    gpu: SAMLLMHostComputeGpu | None = None
    """
    The GPUs of the node.

    Omitted for a node without GPUs.
    """
    instanceType: str = Field(..., title="Instancetype")
    """The cloud's instance type, e.g. g6.2xlarge."""
    memoryGb: Annotated[int, Field(ge=1)] = Field(..., title="Memorygb")
    """The memory of the node, in GiB."""


class SAMLLMHostComputeNodeGroup(SAMModel):
    """The node group that Smarter creates for the nodes, and its limits."""

    model_config = ConfigDict(
        extra="forbid",
    )
    maxNodes: Annotated[int, Field(ge=1, le=100)] | None = Field(4, title="Maxnodes")
    """The largest number of nodes to which Smarter scales the node group."""
    subnetIds: list[str] | None = Field(None, title="Subnetids")
    """
    The node group's subnets.

    Defaults to the platform's. One subnet keeps the nodes in one availability zone, with the LLMHosts' model volumes.
    """


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMLLMHostComputeSpec(SAMModel):
    """The ``spec`` of an LLMHostCompute manifest: the node, its node group and its price."""

    model_config = ConfigDict(
        extra="forbid",
    )
    cost: SAMLLMHostComputeCost | None = None
    node: SAMLLMHostComputeNode
    """The instance type of each node, and its CPUs, memory and GPUs."""
    nodeGroup: SAMLLMHostComputeNodeGroup | None = None
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMLLMHostComputeStatus(SAMModel):
    """
    The state of the node group of an LLMHostCompute.

    Read only. Besides ownership, it reports the node group, as of its most recent reconcile.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the LLMHostCompute's owner.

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
    desiredNodes: int | None = Field(None, title="Desirednodes")
    """
    The number of nodes that the node group should have.

    Read only.
    """
    lastReconciledAt: datetime | None = Field(None, title="Lastreconciledat")
    """
    When Smarter last updated the node group.

    Read only.
    """
    llmhosts: int | None = Field(None, title="Llmhosts")
    """
    The LLMHosts that run on this compute.

    Read only.
    """
    message: str | None = Field(None, title="Message")
    """
    The outcome of the last time that Smarter updated the node group.

    Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    nodeGroupName: str | None = Field(None, title="Nodegroupname")
    """
    The name of the node group in the cloud.

    Read only.
    """
    nodeGroupStatus: str | None = Field(None, title="Nodegroupstatus")
    """
    The state of the node group, e.g. absent, CREATING or ACTIVE.

    Read only.
    """
    readyNodes: int | None = Field(None, title="Readynodes")
    """
    The number of nodes that have joined the cluster.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the LLMHostCompute's owner.

    Read only.
    """


class SAMLLMHostCompute(SAMModel):
    """The manifest of an LLMHostCompute: a type of Kubernetes node on which LLMHosts run."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of LLMHostCompute.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-llmhost.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMLLMHostComputeMetadata
    """The name, description, version, tags and annotations of the LLMHostCompute."""
    spec: SAMLLMHostComputeSpec
    """The settings of the LLMHostCompute."""
    status: SAMLLMHostComputeStatus | None = None
    """
    What Smarter reports about the LLMHostCompute.

    Read only: it is ignored when a manifest is applied.
    """
