"""
Vectorstore: A vector database of your documents, so that an LLM can answer from them.

See `Vectorstore <https://docs.smarter.sh/smarter-resources/smarter-vectorstore.html>`__ in the Smarter documentation.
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


class Status(Enum):
    """Whether the requirement is met: True, False, or Unknown until it is checked."""

    True_ = "True"
    False_ = "False"
    Unknown = "Unknown"


class Type(Enum):
    """The requirement that the condition describes: Credentials, Volume, Server or Index."""

    Credentials = "Credentials"
    Volume = "Volume"
    Server = "Server"
    Index = "Index"


class SAMVectorstoreCondition(SAMModel):
    """
    One of the things that a Vectorstore's database needs before it is ready, and whether it has it.

    A deploy has several independent points of failure, e.g. a refused api key, a volume that isn't
    bound, or a server whose image can't be pulled. Each is a condition, as in Kubernetes: its
    ``status`` is ``True`` when it is met, ``False`` when it isn't, and ``Unknown`` before it is
    checked. A Pinecone or Qdrant Cloud Vectorstore has the conditions ``Credentials`` and ``Index``,
    and a self-hosted one also ``Volume`` and ``Server``.

    Read only.
    """

    lastTransitionTime: datetime | None = Field(None, title="Lasttransitiontime")
    """When the status last changed."""
    message: str | None = Field("", title="Message")
    """The reason for the status, as a sentence."""
    reason: str | None = Field("", title="Reason")
    """The reason for the status, as one word, e.g. Bound or ImagePullBackOff."""
    status: Status = Field(..., title="Status")
    """Whether the requirement is met: True, False, or Unknown until it is checked."""
    type: Type = Field(..., title="Type")
    """The requirement that the condition describes: Credentials, Volume, Server or Index."""


class SAMVectorstoreEmbeddings(SAMModel):
    """How documents and queries are split into chunks and converted to vectors."""

    batchSize: Annotated[int, Field(ge=1, le=1000)] | None = Field(64, title="Batchsize")
    """The number of chunks in each request to the embeddings API, and in each write to the database."""
    chunkOverlap: Annotated[int, Field(ge=0, le=2000)] | None = Field(200, title="Chunkoverlap")
    """The number of characters that consecutive chunks have in common."""
    chunkSize: Annotated[int, Field(ge=100, le=8000)] | None = Field(1000, title="Chunksize")
    """The number of characters in each chunk of a document."""
    dimensions: Annotated[int, Field(ge=1, le=20000)] | None = Field(None, title="Dimensions")
    """
    The number of dimensions to request from a model that supports several, e.g. text-embedding-3-small.

    It must equal index.dimension.
    """
    model: Annotated[str, Field(min_length=1)] = Field(..., title="Model")
    """The embeddings model, e.g. text-embedding-3-small."""
    provider: Annotated[str, Field(min_length=1)] = Field(..., title="Provider")
    """The name of a Provider with an OpenAI-compatible embeddings API, e.g. openai."""


class Metric(Enum):
    """How the similarity of two vectors is measured: cosine, euclidean or dotproduct."""

    cosine = "cosine"
    euclidean = "euclidean"
    dotproduct = "dotproduct"


class SAMVectorstoreIndex(SAMModel):
    """The Pinecone index, or Qdrant collection, that holds the vectors."""

    deletionProtection: bool | None = Field(False, title="Deletionprotection")
    """Whether Smarter refuses to destroy the database."""
    dimension: Annotated[int, Field(ge=1, le=20000)] = Field(..., title="Dimension")
    """The number of dimensions of each vector, which the embeddings model determines."""
    metric: Metric | None = Field(Metric.cosine, title="Metric")
    """How the similarity of two vectors is measured: cosine, euclidean or dotproduct."""
    name: Annotated[str, Field(max_length=45)] | None = Field(None, title="Name")
    """
    The index or collection's name, in lowercase letters, digits and hyphens.

    Defaults to the manifest's name, with the account number for a managed service.
    """


class SAMVectorstoreMaintenance(SAMModel):
    """The snapshots that Smarter takes of a Vectorstore."""

    snapshotIntervalHours: Annotated[int, Field(ge=1, le=720)] | None = Field(24, title="Snapshotintervalhours")
    """The number of hours between snapshots."""
    snapshotRetention: Annotated[int, Field(ge=1, le=100)] | None = Field(7, title="Snapshotretention")
    """
    The number of snapshots to keep.

    Older ones are deleted.
    """
    snapshots: bool | None = Field(True, title="Snapshots")
    """Whether to take snapshots of a Qdrant database, or backups of a Pinecone one."""


class SAMVectorstoreMetadata(SAMModel):
    """
    The ``metadata`` of a Vectorstore.

    A Vectorsearch refers to the store by its ``name``.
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


class Cloud(Enum):
    """The cloud in which the index runs: aws, gcp or azure."""

    aws = "aws"
    gcp = "gcp"
    azure = "azure"


class SAMVectorstorePinecone(SAMModel):
    """The cloud and region in which Pinecone runs a serverless index."""

    cloud: Cloud | None = Field(Cloud.aws, title="Cloud")
    """The cloud in which the index runs: aws, gcp or azure."""
    region: Annotated[str, Field(min_length=1)] | None = Field("us-east-1", title="Region")
    """The cloud region in which the index runs, e.g. us-east-1."""


class SAMVectorstoreSelfHosted(SAMModel):
    """The resources of the Qdrant server that Smarter runs on Kubernetes."""

    cpu: str | None = Field("500m", title="Cpu")
    """The CPU request of the server, e.g. 500m."""
    image: str | None = Field("qdrant/qdrant:v1.19.1", title="Image")
    """The container image of the Qdrant server."""
    memory: str | None = Field("1Gi", title="Memory")
    """The memory request of the server, e.g. 1Gi."""
    storage: str | None = Field("10Gi", title="Storage")
    """The size of the volume that holds the vectors, e.g. 10Gi."""
    storageClass: str | None = Field(None, title="Storageclass")
    """
    The Kubernetes storage class of the volume.

    Defaults to the cluster's default class.
    """


class Backend(Enum):
    """The vector database: qdrant or pinecone."""

    qdrant = "qdrant"
    pinecone = "pinecone"


class Hosting(Enum):
    """Where the database runs: self_hosted, on the platform's Kubernetes cluster (qdrant only), or managed, at a cloud service that Smarter reaches through the ApiConnection in connection."""

    self_hosted = "self_hosted"
    managed = "managed"


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMVectorstoreSpec(SAMModel):
    """The ``spec`` of a Vectorstore manifest: the database, where it runs, and how text becomes vectors."""

    backend: Backend = Field(..., title="Backend")
    """The vector database: qdrant or pinecone."""
    connection: str | None = Field(None, title="Connection")
    """
    The name of the ApiConnection with the URL and API key of the cloud service, e.g. https://api.pinecone.io or the URL of a Qdrant Cloud cluster.

    Only with managed hosting.
    """
    embeddings: SAMVectorstoreEmbeddings
    hosting: Hosting | None = Field(Hosting.managed, title="Hosting")
    """Where the database runs: self_hosted, on the platform's Kubernetes cluster (qdrant only), or managed, at a cloud service that Smarter reaches through the ApiConnection in connection."""
    index: SAMVectorstoreIndex
    """The index, or collection, that holds the vectors."""
    isActive: bool | None = Field(True, title="Isactive")
    """Whether the Vectorstore can be used."""
    maintenance: SAMVectorstoreMaintenance | None = None
    """The snapshots that Smarter takes of the database."""
    pinecone: SAMVectorstorePinecone | None = None
    """
    The cloud and region of the index.

    Only with the pinecone backend.
    """
    selfHosted: SAMVectorstoreSelfHosted | None = None
    """
    The resources of the Qdrant server.

    Only with self_hosted hosting.
    """
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMVectorstoreStatus(SAMModel):
    """
    The state, address and contents of a Vectorstore.

    Read only.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Vectorstore's owner.

    Read only.
    """
    apiKeySecret: str | None = Field(None, title="Apikeysecret")
    """
    The name of the Secret that holds the API key of a self-hosted database.

    Read only.
    """
    attempt: int | None = Field(None, title="Attempt")
    """
    The number of times that the last deploy has checked the database.

    Read only.
    """
    conditions: list[SAMVectorstoreCondition] | None = Field(None, title="Conditions")
    """
    The requirements that the database must meet to be ready, as of the last deploy or check.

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
    deployedAt: datetime | None = Field(None, title="Deployedat")
    """
    When the Vectorstore was deployed.

    Read only.
    """
    documentCount: int | None = Field(0, title="Documentcount")
    """
    The number of documents that have been loaded.

    Read only.
    """
    endpoint: str | None = Field(None, title="Endpoint")
    """
    The URL of the database.

    Read only.
    """
    indexName: str | None = Field(None, title="Indexname")
    """
    The name of the Pinecone index or Qdrant collection.

    Read only.
    """
    lastCheckedAt: datetime | None = Field(None, title="Lastcheckedat")
    """
    When Smarter last checked the database.

    Read only.
    """
    lastError: str | None = Field(None, title="Lasterror")
    """
    The last error of the last deploy, even if a later attempt succeeded.

    Read only.
    """
    lastMaintenanceAt: datetime | None = Field(None, title="Lastmaintenanceat")
    """
    When maintenance last ran.

    Read only.
    """
    lastSnapshotAt: datetime | None = Field(None, title="Lastsnapshotat")
    """
    When the last snapshot was taken.

    Read only.
    """
    maxAttempts: int | None = Field(None, title="Maxattempts")
    """
    The number of checks after which a deploy fails.

    Read only.
    """
    message: str | None = Field(None, title="Message")
    """
    What a deploy in progress is waiting for, or why the last one failed.

    Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    nextRetryAt: datetime | None = Field(None, title="Nextretryat")
    """
    When a deploy in progress checks the database again.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    snapshotCount: int | None = Field(0, title="Snapshotcount")
    """
    The number of snapshots or backups that are kept.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the Vectorstore's owner.

    Read only.
    """
    vectorCount: int | None = Field(0, title="Vectorcount")
    """
    The number of vectors in the database at lastCheckedAt.

    Read only.
    """
    vectorstoreStatus: str = Field(..., title="Vectorstorestatus")
    """
    The state of the Vectorstore: pending, provisioning, ready, stopped, failed or deleting.

    Read only.
    """


class SAMVectorstore(SAMModel):
    """The manifest of a Vectorstore: a vector database of documents, which an LLM can search by meaning."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Vectorstore.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-vectorstore.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMVectorstoreMetadata
    """The name, description, version, tags and annotations of the Vectorstore."""
    spec: SAMVectorstoreSpec
    """The settings of the Vectorstore."""
    status: SAMVectorstoreStatus | None = None
    """
    What Smarter reports about the Vectorstore.

    Read only: it is ignored when a manifest is applied.
    """
