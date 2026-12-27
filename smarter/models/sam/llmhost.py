"""
LLMHost: A model that you run yourself, on the platform's Kubernetes cluster, rather than at an LLM provider.

See `LLMHost <https://docs.smarter.sh/smarter-resources/smarter-llmhost.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, Any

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


class ApiFormat(Enum):
    """
    The format of the API that the server offers.

    One of: ['openai_compatible', 'huggingface', 'ollama_native', 'custom'].
    """

    openai_compatible = "openai_compatible"
    huggingface = "huggingface"
    ollama_native = "ollama_native"
    custom = "custom"


class Name(Enum):
    """
    The inference server that runs the model.

    One of: ['vllm', 'tgi', 'sglang', 'llama_cpp', 'ollama', 'tei', 'custom'].
    """

    vllm = "vllm"
    tgi = "tgi"
    sglang = "sglang"
    llama_cpp = "llama_cpp"
    ollama = "ollama"
    tei = "tei"
    custom = "custom"


class SAMLLMHostEngineConfig(SAMModel):
    """
    The inference server that runs the model.

    The common settings, e.g. ``contextLength``, are translated into each engine's own
    arguments, e.g. vLLM's ``--max-model-len`` and llama.cpp's ``--ctx-size``. ``args`` and
    ``env`` are passed to the engine as they are, for everything else.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    apiFormat: ApiFormat | None = Field(ApiFormat.openai_compatible, title="Apiformat")
    """
    The format of the API that the server offers.

    One of: ['openai_compatible', 'huggingface', 'ollama_native', 'custom'].
    """
    args: list[str] | None = Field(None, title="Args")
    """Additional command-line arguments for the server, passed to it unchanged."""
    command: list[str] | None = Field(None, title="Command")
    """
    The command that replaces the image's entrypoint.

    Used with custom engines.
    """
    contextLength: Annotated[int, Field(ge=1)] | None = Field(None, title="Contextlength")
    """The largest context for which the server allocates memory, in tokens."""
    dtype: str | None = Field(None, title="Dtype")
    """The number format in which the weights are loaded, e.g. auto, bfloat16 or float16."""
    env: dict[str, str] | None = Field(None, title="Env")
    """Additional environment variables for the server."""
    gpuMemoryUtilization: Annotated[float, Field(le=1.0, gt=0.0)] | None = Field(None, title="Gpumemoryutilization")
    """The fraction of the GPU's memory that the server may use, from 0 to 1."""
    image: str | None = Field(None, title="Image")
    """
    The container image.

    Defaults to the engine's official image. Pin a version in production. Required for custom.
    """
    maxConcurrentRequests: Annotated[int, Field(ge=1)] | None = Field(None, title="Maxconcurrentrequests")
    """The number of requests that one replica serves at the same time."""
    name: Name = Field(..., title="Name")
    """
    The inference server that runs the model.

    One of: ['vllm', 'tgi', 'sglang', 'llama_cpp', 'ollama', 'tei', 'custom'].
    """
    port: Annotated[int, Field(ge=1, le=65535)] | None = Field(None, title="Port")
    """
    The container port.

    Defaults to the engine's port. Required for custom.
    """
    tensorParallelSize: Annotated[int, Field(ge=1, le=16)] | None = Field(None, title="Tensorparallelsize")
    """The number of GPUs across which each replica splits the model."""
    trustRemoteCode: bool | None = Field(False, title="Trustremotecode")
    """
    Whether to run Python code from the model's repository.

    Enable it only for repositories that you trust.
    """


class SAMLLMHostHealthCheck(SAMModel):
    """The Kubernetes probes that decide when a replica is ready."""

    model_config = ConfigDict(
        extra="forbid",
    )
    path: str | None = Field(None, title="Path")
    """
    The HTTP health path.

    Defaults to the engine's, e.g. /health.
    """
    periodSeconds: Annotated[int, Field(ge=1, le=300)] | None = Field(10, title="Periodseconds")
    """The number of seconds between probes."""
    startupTimeoutSeconds: Annotated[int, Field(ge=60, le=21600)] | None = Field(3600, title="Startuptimeoutseconds")
    """
    The time the server has to download and load the weights before it is restarted.

    Large models need more.
    """


class SAMLLMHostMetadata(SAMModel):
    """The ``metadata`` of an LLMHost: the name and description of a self-hosted model."""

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


class Quantization(Enum):
    """
    The precision of the weights.

    One of: ['none', 'fp32', 'fp16', 'bf16', 'fp8', 'mxfp4', 'int8', 'int4', 'gguf', 'awq', 'gptq'].
    """

    none = "none"
    fp32 = "fp32"
    fp16 = "fp16"
    bf16 = "bf16"
    fp8 = "fp8"
    mxfp4 = "mxfp4"
    int8 = "int8"
    int4 = "int4"
    gguf = "gguf"
    awq = "awq"
    gptq = "gptq"


class Source(Enum):
    """
    Where the weights come from.

    One of: ['huggingface', 'ollama', 's3', 'url', 'pvc'].
    """

    huggingface = "huggingface"
    ollama = "ollama"
    s3 = "s3"
    url = "url"
    pvc = "pvc"


class Task(Enum):
    """
    The task that the model performs.

    One of: ['text-generation', 'embedding'].
    """

    text_generation = "text-generation"
    embedding = "embedding"


class SAMLLMHostModelCapabilities(SAMModel):
    """
    The features that a model supports, such as tool calls or images.

    Informational, for discovery and for the LLMClients that use it.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    functionCalling: bool | None = Field(False, title="Functioncalling")
    """
    Whether the model supports tool calls.

    Some engines also require args, e.g. vLLM's --enable-auto-tool-choice and --tool-call-parser.
    """
    reasoning: bool | None = Field(False, title="Reasoning")
    """Whether the model reasons before it answers."""
    streaming: bool | None = Field(True, title="Streaming")
    """Whether the model can stream its responses."""
    vision: bool | None = Field(False, title="Vision")
    """Whether the model accepts images."""


class SAMLLMHostNetwork(SAMModel):
    """
    How clients reach an LLMHost.

    It is always reachable inside the cluster, at its Service. With ``ingress``, it is also
    reachable at ``https://<hostname>``, with a TLS certificate from cert-manager. A public
    endpoint requires an API key, unless ``allowUnauthenticated``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    allowUnauthenticated: bool | None = Field(False, title="Allowunauthenticated")
    """
    Whether to permit an Ingress for an engine that does not authenticate requests, e.g. tgi or ollama.

    Anyone who knows the hostname can then use the model.
    """
    apiKeySecret: str | None = Field(None, title="Apikeysecret")
    """
    The name of a Smarter Secret with the API key that clients must send as a Bearer token.

    If omitted, Smarter generates one when the LLMHost is launched, and stores it in the Secret llmhost_<name>_api_key.
    """
    hostname: str | None = Field(None, title="Hostname")
    """
    The Ingress hostname.

    Defaults to <name>.llmhost.<account number>.<environment API domain>.
    """
    ingress: bool | None = Field(False, title="Ingress")
    """Whether to create an Ingress, which makes the LLMHost reachable from outside the cluster."""


class SAMLLMHostResources(SAMModel):
    """
    The GPUs, CPU and memory that each replica, one pod, requests.

    These are the pod's resource requests, not a node's capacity. They must fit a node of the
    LLMHost's compute, which also determines the GPU model.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    cpu: str | None = Field(None, title="Cpu")
    """The CPU request of each pod, e.g. 4 or 3500m."""
    gpuCount: Annotated[int, Field(ge=0, le=16)] | None = Field(0, title="Gpucount")
    """
    The number of GPUs of each replica.

    With 0, the model runs on the CPU.
    """
    gpuResource: str | None = Field("nvidia.com/gpu", title="Gpuresource")
    """The Kubernetes extended resource that represents a GPU, e.g. nvidia.com/gpu."""
    memory: str | None = Field(None, title="Memory")
    """The memory request and limit of each pod, e.g. 24Gi."""
    nodeSelector: dict[str, str] | None = Field(None, title="Nodeselector")
    """Additional labels that a node must have for the pods to run on it."""
    serviceAccountName: str | None = Field(None, title="Serviceaccountname")
    """The Kubernetes service account of the pods, e.g. one whose IAM role can read an S3 model source."""
    shmSize: str | None = Field("8Gi", title="Shmsize")
    """The size of the shared memory volume, /dev/shm, of each pod."""
    tolerations: list[dict[str, Any]] | None = Field(None, title="Tolerations")
    """
    The Kubernetes tolerations of the pods.

    If gpuCount is more than 0, a toleration of the gpuResource taint is added.
    """
    vramRequiredGb: Annotated[int, Field(ge=0)] | None = Field(None, title="Vramrequiredgb")
    """
    The GPU memory that the model requires, in GB.

    Informational.
    """


class SAMLLMHostScaling(SAMModel):
    """The number of replicas that serve the model."""

    model_config = ConfigDict(
        extra="forbid",
    )
    replicas: Annotated[int, Field(ge=1, le=16)] | None = Field(1, title="Replicas")
    """
    The number of replicas.

    More than one requires the storage.accessMode ReadWriteMany or ReadOnlyMany.
    """


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMLLMHostStatus(SAMModel):
    """
    The state, address and cost of an LLMHost.

    Read only. Besides ownership, it reports the LLMHost's lifecycle state, where it can be
    reached, and its accumulated cost, as of its most recent status check.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the LLMHost's owner.

    Read only.
    """
    apiKeySecret: str | None = Field(None, title="Apikeysecret")
    """
    The name of the Secret that holds the LLMHost's API key, if it has one.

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
    When the LLMHost was last deployed.

    Read only.
    """
    endpoint: str | None = Field(None, title="Endpoint")
    """
    The base URL at which programs in the cluster, such as LLMClients, reach the LLMHost.

    Read only.
    """
    estimatedCost: float | str | None = Field(None, title="Estimatedcost")
    """
    The estimated cost since deployedAt: uptimeHours, times replicas, times each replica's share of the price of its node.

    Read only.
    """
    healthy: bool | None = Field(None, title="Healthy")
    """
    Whether the last health check succeeded.

    Read only.
    """
    hostStatus: str | None = Field(None, title="Hoststatus")
    """
    The lifecycle state, e.g. pending, active or error.

    Read only.
    """
    lastCheckedAt: datetime | None = Field(None, title="Lastcheckedat")
    """
    When Smarter last checked the LLMHost's status.

    Read only.
    """
    message: str | None = Field(None, title="Message")
    """
    Why the LLMHost is in its state, e.g. a container error.

    Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    publicUrl: str | None = Field(None, title="Publicurl")
    """
    The base URL at which programs outside the cluster reach the LLMHost, if it has an Ingress.

    Read only.
    """
    readyReplicas: int | None = Field(None, title="Readyreplicas")
    """
    The number of replicas that are ready.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    replicas: int | None = Field(None, title="Replicas")
    """
    The number of replicas that should be running.

    Read only.
    """
    uptimeHours: float | None = Field(None, title="Uptimehours")
    """
    The number of hours since deployedAt.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the LLMHost's owner.

    Read only.
    """


class AccessMode(Enum):
    """
    The access mode of the volume.

    One of: ['ReadWriteOnce', 'ReadWriteMany', 'ReadOnlyMany'].
    """

    ReadWriteOnce = "ReadWriteOnce"
    ReadWriteMany = "ReadWriteMany"
    ReadOnlyMany = "ReadOnlyMany"


class SAMLLMHostStorage(SAMModel):
    """
    The volume that holds the model's weights: a PersistentVolumeClaim, mounted at /models.

    It caches the weights, so that a restarted server does not download them again. The
    cluster's storage class provisions its PersistentVolume.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    accessMode: AccessMode | None = Field(AccessMode.ReadWriteOnce, title="Accessmode")
    """
    The access mode of the volume.

    One of: ['ReadWriteOnce', 'ReadWriteMany', 'ReadOnlyMany'].
    """
    existingClaim: str | None = Field(None, title="Existingclaim")
    """
    An existing PersistentVolumeClaim to mount, instead of creating one.

    Required when model.source is pvc.
    """
    retain: bool | None = Field(True, title="Retain")
    """
    Whether to keep the volume, and the weights on it, when the LLMHost is undeployed.

    The volume is always deleted with the LLMHost.
    """
    size: str | None = Field("50Gi", title="Size")
    """The size of the volume that holds the model's weights, e.g. 50Gi."""
    storageClass: str | None = Field(None, title="Storageclass")
    """
    The Kubernetes storage class of the volume.

    Defaults to the cluster's default class.
    """


class SAMLLMHostModel(SAMModel):
    """The model that an LLMHost serves, and the source of its weights."""

    model_config = ConfigDict(
        extra="forbid",
    )
    architecture: str | None = Field(None, title="Architecture")
    """The architecture of the model, e.g. llama, qwen3 or gemma3."""
    capabilities: SAMLLMHostModelCapabilities | None = None
    """
    The features that the model supports, such as tool calls or images.

    Informational.
    """
    contextWindow: Annotated[int, Field(ge=0)] | None = Field(None, title="Contextwindow")
    """The largest context that the model supports, in tokens."""
    embeddingDimensions: Annotated[int, Field(ge=0)] | None = Field(None, title="Embeddingdimensions")
    """The number of dimensions of the vectors that an embedding model returns."""
    file: str | None = Field(None, title="File")
    """
    A single weights file within the repository, e.g. a GGUF file for llama_cpp.

    For ollama with a Hugging Face source, the quantization tag, e.g. Q4_K_M.
    """
    license: str | None = Field(None, title="License")
    """The license of the model's weights, e.g. apache-2.0."""
    parameterCount: Annotated[int, Field(ge=0)] | None = Field(None, title="Parametercount")
    """The number of parameters of the model."""
    quantization: Quantization | None = Field(Quantization.none, title="Quantization")
    """
    The precision of the weights.

    One of: ['none', 'fp32', 'fp16', 'bf16', 'fp8', 'mxfp4', 'int8', 'int4', 'gguf', 'awq', 'gptq'].
    """
    repository: str = Field(..., title="Repository")
    """The model, in the source's terms: a Hugging Face repository id, e.g. Qwen/Qwen3-8B; an Ollama tag, e.g. llama3.1:8b; an S3 prefix, e.g. s3://bucket/models/qwen3; a URL; or, for pvc, a path within the volume."""
    revision: str | None = Field(None, title="Revision")
    """
    A Hugging Face branch, tag or commit SHA.

    Pin a commit SHA for reproducible deployments. Defaults to main.
    """
    servedName: str | None = Field(None, title="Servedname")
    """
    The model name that clients send in their requests.

    Defaults to the LLMHost's name. Ollama always uses repository.
    """
    source: Source | None = Field(Source.huggingface, title="Source")
    """
    Where the weights come from.

    One of: ['huggingface', 'ollama', 's3', 'url', 'pvc'].
    """
    task: Task | None = Field(Task.text_generation, title="Task")
    """
    The task that the model performs.

    One of: ['text-generation', 'embedding'].
    """
    tokenSecret: str | None = Field(None, title="Tokensecret")
    """
    The name of a Smarter Secret with a Hugging Face access token, for gated models, e.g. Llama and Gemma.

    You must also accept the model's license on huggingface.co.
    """


class SAMLLMHostSpec(SAMModel):
    """The ``spec`` of an LLMHost manifest: the model, the server that runs it, and the resources that it needs."""

    model_config = ConfigDict(
        extra="forbid",
    )
    compute: str | None = Field(None, title="Compute")
    """
    The LLMHostCompute that the LLMHost runs on, e.g. gpu_l4_1x.

    Defaults to the cheapest one that its resources fit.
    """
    engine: SAMLLMHostEngineConfig
    """The inference server that runs the model."""
    healthCheck: SAMLLMHostHealthCheck | None = None
    """The probes that decide when a replica is ready."""
    model: SAMLLMHostModel
    """The model to serve, and the source of its weights."""
    network: SAMLLMHostNetwork | None = None
    """How clients reach the LLMHost."""
    resources: SAMLLMHostResources | None = None
    """The GPUs, CPU and memory of each replica."""
    scaling: SAMLLMHostScaling | None = None
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """
    storage: SAMLLMHostStorage | None = None
    """The volume that holds the model's weights."""


class SAMLLMHost(SAMModel):
    """The manifest of an LLMHost: a model that Smarter runs on the platform's own Kubernetes cluster."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of LLMHost.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-llmhost.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMLLMHostMetadata
    """The name, description, version, tags and annotations of the LLMHost."""
    spec: SAMLLMHostSpec
    """The settings of the LLMHost."""
    status: SAMLLMHostStatus | None = None
    """
    What Smarter reports about the LLMHost.

    Read only: it is ignored when a manifest is applied.
    """
