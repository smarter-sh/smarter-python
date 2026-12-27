"""
Vectorsearch: A tool that searches a Vectorstore's documents by meaning, and gives the LLM the passages that it finds.

See `Vectorsearch <https://docs.smarter.sh/smarter-resources/smarter-vectorsearch.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, Any

from pydantic import ConfigDict, Field, PositiveInt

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


class SAMVectorsearchMetadata(SAMModel):
    """
    The ``metadata`` of a Vectorsearch.

    An LLMClient lists the search by ``name`` in its ``spec``.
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


class SAMVectorsearchStatus(SAMModel):
    """The owner of a Vectorsearch, as ``smarter describe`` reports it."""

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Vectorsearch's owner.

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
    The username of the Vectorsearch's owner.

    Read only.
    """


class VectorsearchSearchType(Enum):
    """How a Vectorsearch chooses the passages that it returns."""

    similarity = "similarity"
    similarity_score_threshold = "similarity_score_threshold"
    mmr = "mmr"


class SAMVectorsearchSpecConfig(SAMModel):
    """The Vectorstore that is searched, and which of its passages are returned."""

    auth_secret_name: str | None = Field(None, title="Auth Secret Name")
    """The name of the Secret that holds the credential for the Vectorstore, if it requires one."""
    fetch_k: PositiveInt | None = Field(None, title="Fetch K")
    """
    The number of passages to fetch before they are re-ranked for diversity.

    Only with the search_type mmr.
    """
    is_enabled: bool | None = Field(True, title="Is Enabled")
    """Whether the Vectorsearch can be used."""
    k: PositiveInt | None = Field(4, title="K")
    """The number of passages that a search returns."""
    lambda_mult: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(None, title="Lambda Mult")
    """
    The balance between diversity and relevance, from 0, the most diverse, to 1, the most relevant.

    Only with the search_type mmr.
    """
    metadata_filter: dict[str, Any] | None = Field(None, title="Metadata Filter")
    """The metadata that a passage must have to be returned, e.g. {'source': 'faq'}."""
    score_threshold: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(None, title="Score Threshold")
    """
    The lowest relevance score at which a passage is returned.

    Only with the search_type similarity_score_threshold.
    """
    search_type: VectorsearchSearchType | None = VectorsearchSearchType.similarity
    """How passages are chosen: by similarity, by similarity above a threshold, or by maximal marginal relevance (mmr), which avoids near-duplicates."""
    vectorstore_name: str = Field(..., title="Vectorstore Name")
    """The name of the Vectorstore to search."""


class SAMVectorsearchSpec(SAMModel):
    """The ``spec`` of a Vectorsearch manifest, whose ``config`` defines the search."""

    config: SAMVectorsearchSpecConfig
    """The Vectorstore to search, and which of its passages to return."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMVectorsearch(SAMModel):
    """The manifest of a Vectorsearch: a tool that searches a Vectorstore's documents by meaning."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Vectorsearch.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-vectorsearch.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMVectorsearchMetadata
    """The name, description, version, tags and annotations of the Vectorsearch."""
    spec: SAMVectorsearchSpec
    """The settings of the Vectorsearch."""
    status: SAMVectorsearchStatus | None = None
    """
    What Smarter reports about the Vectorsearch.

    Read only: it is ignored when a manifest is applied.
    """
