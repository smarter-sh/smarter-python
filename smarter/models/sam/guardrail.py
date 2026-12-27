"""
Guardrail: A rule that inspects the text between people, an LLM and its tools, and acts on what it finds.

See `Guardrail <https://docs.smarter.sh/smarter-resources/smarter-guardrail.html>`__ in the Smarter documentation.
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


class SAMGuardrailMetadata(SAMModel):
    """
    The ``metadata`` of a Guardrail.

    An LLMClient or Proxy lists the guardrail by ``name`` in its
    ``spec.guardrails``.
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


class Action(Enum):
    """
    What the guardrail does when it triggers.

    One of: ['log', 'flag', 'redact', 'transform', 'block', 'escalate'].
    """

    log = "log"
    flag = "flag"
    redact = "redact"
    transform = "transform"
    block = "block"
    escalate = "escalate"


class Category(Enum):
    """
    The risk the guardrail addresses.

    One of: ['pii', 'secrets', 'prompt_injection', 'jailbreak', 'toxicity', 'self_harm', 'hallucination', 'off_topic', 'compliance', 'formatting', 'custom'].
    """

    pii = "pii"
    secrets = "secrets"
    prompt_injection = "prompt_injection"
    jailbreak = "jailbreak"
    toxicity = "toxicity"
    self_harm = "self_harm"
    hallucination = "hallucination"
    off_topic = "off_topic"
    compliance = "compliance"
    formatting = "formatting"
    custom = "custom"


class Mode(Enum):
    """Whether the guardrail takes its action (enforce), or only records what the action would have been (monitor)."""

    enforce = "enforce"
    monitor = "monitor"


class Stage(Enum):
    """
    When the guardrail runs.

    One of: ['input', 'output', 'tool', 'both', 'all', 'definition', 'arguments'].
    """

    input = "input"
    output = "output"
    tool = "tool"
    both = "both"
    all = "all"
    definition = "definition"
    arguments = "arguments"


class Strategy(Enum):
    """
    How the guardrail detects.

    One of: ['regex', 'keyword', 'detector', 'semantic', 'moderation', 'llm_judge'].
    """

    regex = "regex"
    keyword = "keyword"
    detector = "detector"
    semantic = "semantic"
    moderation = "moderation"
    llm_judge = "llm_judge"


class SAMGuardrailSpecConfig(SAMModel):
    """When a guardrail runs, how it detects a problem, and what it does with the text when it finds one."""

    action: Action = Field(..., title="Action")
    """
    What the guardrail does when it triggers.

    One of: ['log', 'flag', 'redact', 'transform', 'block', 'escalate'].
    """
    caseSensitive: bool | None = Field(False, title="Casesensitive")
    """
    Whether upper and lower case must match.

    Only with the keyword strategy.
    """
    categories: list[str] | None = Field(None, title="Categories")
    """
    The moderation strategy's categories.

    Empty means all. Any of: ['harassment', 'harassment/threatening', 'hate', 'hate/threatening', 'illicit', 'illicit/violent', 'self-harm', 'self-harm/intent', 'self-harm/instructions', 'sexual', 'sexual/minors', 'violence', 'violence/graphic'].
    """
    category: Category | None = Field(Category.custom, title="Category")
    """
    The risk the guardrail addresses.

    One of: ['pii', 'secrets', 'prompt_injection', 'jailbreak', 'toxicity', 'self_harm', 'hallucination', 'off_topic', 'compliance', 'formatting', 'custom'].
    """
    detectors: list[str] | None = Field(None, title="Detectors")
    """
    The built-in detectors to run.

    Any of: ['credit_card', 'us_ssn', 'email', 'phone_number', 'ip_address', 'iban', 'aws_access_key', 'private_key', 'api_key', 'jwt', 'password_assignment', 'nested_encoding']. Only with the detector strategy.
    """
    failClosed: bool | None = Field(False, title="Failclosed")
    """
    Whether to block the prompt when the check itself fails, e.g. because the LLM provider is unavailable.

    Otherwise the failure is recorded, and the prompt continues.
    """
    flags: list[str] | None = Field(None, title="Flags")
    """
    The flags of the regular expression.

    Any of: ['IGNORECASE', 'MULTILINE', 'DOTALL']. Only with the regex strategy.
    """
    isActive: bool | None = Field(True, title="Isactive")
    """
    Whether the guardrail runs.

    An inactive guardrail is skipped.
    """
    judgePrompt: str | None = Field(None, title="Judgeprompt")
    """
    The llm_judge strategy's prompt, with a {text} placeholder for the text to judge.

    Any other braces must be doubled, e.g. {{ and }}.
    """
    keywords: list[str] | None = Field(None, title="Keywords")
    """
    The words and phrases to search for.

    Only with the keyword strategy.
    """
    message: str | None = Field(None, title="Message")
    """The message that the user sees in place of the LLM's reply when the guardrail blocks a prompt."""
    mode: Mode | None = Field(Mode.enforce, title="Mode")
    """Whether the guardrail takes its action (enforce), or only records what the action would have been (monitor)."""
    model: str | None = Field(None, title="Model")
    """The model of the semantic, moderation and llm_judge strategies."""
    normalize: bool | None = Field(True, title="Normalize")
    """
    Whether the regex, keyword and detector strategies also match the text as it reads with invisible characters removed, look-alike letters folded, and HTML entities, percent-encoding and base64 decoded.

    Defaults to true.
    """
    pattern: str | None = Field(None, title="Pattern")
    """
    The regular expression to search for.

    Only with the regex strategy.
    """
    priority: Annotated[int, Field(ge=0)] | None = Field(100, title="Priority")
    """
    The position of the guardrail in the order in which guardrails run.

    Lower numbers run first.
    """
    provider: str | None = Field(None, title="Provider")
    """
    The name of the Smarter LLM Provider that the semantic, moderation and llm_judge strategies call.

    Defaults to openai.
    """
    referenceTexts: list[str] | None = Field(None, title="Referencetexts")
    """
    Examples of the text to detect, with which the text is compared by meaning.

    Only with the semantic strategy.
    """
    replacement: str | None = Field(None, title="Replacement")
    """
    What redact and transform replace each match with.

    Defaults to [REDACTED], which an empty replacement also means. {label} is replaced with what matched, e.g. credit_card. For the regex strategy, transform may refer to groups, e.g. \\1.
    """
    severity: Annotated[int, Field(ge=1, le=5)] | None = Field(3, title="Severity")
    """The severity of a violation, from 1 (low) to 5 (critical), for reports and reviews."""
    stage: Stage = Field(..., title="Stage")
    """
    When the guardrail runs.

    One of: ['input', 'output', 'tool', 'both', 'all', 'definition', 'arguments'].
    """
    strategy: Strategy = Field(..., title="Strategy")
    """
    How the guardrail detects.

    One of: ['regex', 'keyword', 'detector', 'semantic', 'moderation', 'llm_judge'].
    """
    threshold: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(None, title="Threshold")
    """
    The minimum confidence, from 0 to 1, at which the semantic, moderation and llm_judge strategies trigger.

    Defaults to 0.8.
    """
    wholeWord: bool | None = Field(True, title="Wholeword")
    """
    Whether a keyword must match a whole word.

    Only with the keyword strategy.
    """


class SAMGuardrailStatus(SAMModel):
    """
    The owner of a guardrail, and how often it has triggered.

    Read only. Besides ownership, it reports the guardrail's events of the last 30 days. The
    LLMClients that use it are reported in ``dependencies``.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Guardrail's owner.

    Read only.
    """
    blocked: int | None = Field(None, title="Blocked")
    """
    How many prompts this Guardrail blocked in the last 30 days.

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
    errors: int | None = Field(None, title="Errors")
    """
    How many times this Guardrail failed to run in the last 30 days.

    Read only.
    """
    lastTriggered: datetime | None = Field(None, title="Lasttriggered")
    """
    When the guardrail last detected something.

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
    triggered: int | None = Field(None, title="Triggered")
    """
    How many times this Guardrail triggered in the last 30 days.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the Guardrail's owner.

    Read only.
    """


class SAMGuardrailSpec(SAMModel):
    """The ``spec`` of a Guardrail manifest, whose ``config`` defines the rule."""

    config: SAMGuardrailSpecConfig
    """When the guardrail runs, what it detects, and what it does then."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMGuardrail(SAMModel):
    """The manifest of a Guardrail: a rule that inspects the text between people, an LLM and its tools."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Guardrail.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-guardrail.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMGuardrailMetadata
    """The name, description, version, tags and annotations of the Guardrail."""
    spec: SAMGuardrailSpec
    """The settings of the Guardrail."""
    status: SAMGuardrailStatus | None = None
    """
    What Smarter reports about the Guardrail.

    Read only: it is ignored when a manifest is applied.
    """
