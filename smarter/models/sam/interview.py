"""
Interview: A structured conversation, whose steps, order and scoring Smarter controls rather than the LLM.

See `Interview <https://docs.smarter.sh/smarter-resources/smarter-interview.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime as datetime_aliased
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


class SAMInterviewMetadata(SAMModel):
    """
    The ``metadata`` of an Interview.

    An LLMClient refers to the interview by its ``name``.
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


class Mode(Enum):
    """
    What the Interview is for.

    One of: ['survey', 'quiz', 'order', 'booking', 'application', 'triage', 'attestation', 'poll', 'checklist'].
    """

    survey = "survey"
    quiz = "quiz"
    order = "order"
    booking = "booking"
    application = "application"
    triage = "triage"
    attestation = "attestation"
    poll = "poll"
    checklist = "checklist"


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMInterviewSpecGenerate(SAMModel):
    """The instructions with which the LLM writes a step when the person reaches it."""

    model_config = ConfigDict(
        extra="forbid",
    )
    instructions: Annotated[str, Field(min_length=1, max_length=4000)] = Field(..., title="Instructions")
    """How the LLM fills the step in when the person reaches it, e.g. which tool to look the options up with."""


class SAMInterviewSpecOption(SAMModel):
    """One of the options of a step, written as an object because it has a price."""

    model_config = ConfigDict(
        extra="forbid",
    )
    maxQuantity: Annotated[int, Field(ge=1, le=99)] | None = Field(None, title="Maxquantity")
    """
    How many of it the person may order.

    Defaults to 1. Only for mode: order.
    """
    price: Annotated[float, Field(ge=0.0, le=1000000.0)] | None = Field(None, title="Price")
    """
    What one of it costs, in order.currency.

    Only for mode: order.
    """
    text: str = Field(..., title="Text")
    """The text of the option, which the person sees."""


class SAMInterviewSpecOrder(SAMModel):
    """The currency of an order, and the Catalog from which it is made."""

    model_config = ConfigDict(
        extra="forbid",
    )
    catalog: Annotated[str, Field(min_length=1, max_length=50)] | None = Field(None, title="Catalog")
    """
    The name of the Catalog that the order's cart step sells from: the person's own, or one that is shared with their account.

    Smarter checks each line of the cart against it, and computes every price from it.
    """
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")] | None = Field(None, title="Currency")
    """
    The ISO 4217 code of the prices' currency, e.g. EUR.

    Defaults to USD. An order with a catalog takes the Catalog's currency, and sets none.
    """


class ShowResults(Enum):
    """
    When the person sees the totals.

    One of: ['afterVote', 'atEnd', 'never']. Defaults to afterVote.
    """

    afterVote = "afterVote"
    atEnd = "atEnd"
    never = "never"


class SAMInterviewSpecPoll(SAMModel):
    """Who sees the totals of a poll, and whether votes are anonymous."""

    model_config = ConfigDict(
        extra="forbid",
    )
    anonymous: bool | None = Field(False, title="Anonymous")
    """
    Whether the record of each vote leaves out who voted.

    Defaults to false.
    """
    showResults: ShowResults | None = Field(ShowResults.afterVote, title="Showresults")
    """
    When the person sees the totals.

    One of: ['afterVote', 'atEnd', 'never']. Defaults to afterVote.
    """


class ShowAnswers(Enum):
    """
    When the quiz shows the right answers.

    One of: ['never', 'afterEach', 'atEnd']. Defaults to atEnd.
    """

    never = "never"
    afterEach = "afterEach"
    atEnd = "atEnd"


class SAMInterviewSpecQuiz(SAMModel):
    """The passing score, attempts and time limit of a quiz."""

    model_config = ConfigDict(
        extra="forbid",
    )
    maxAttempts: Annotated[int, Field(ge=1, le=100)] | None = Field(None, title="Maxattempts")
    """
    How often a signed-in person may take the quiz.

    An anonymous person's attempts are not counted: see requireSignIn. Defaults to any number.
    """
    passingScore: Annotated[int, Field(ge=0, le=100)] | None = Field(70, title="Passingscore")
    """
    The percentage of the points that passes the quiz.

    Defaults to 70.
    """
    requireSignIn: bool | None = Field(False, title="Requiresignin")
    """
    Whether only a signed-in person may take the quiz, so that maxAttempts holds for everyone who takes it.

    An anonymous person is asked to sign in. Defaults to False.
    """
    showAnswers: ShowAnswers | None = Field(ShowAnswers.atEnd, title="Showanswers")
    """
    When the quiz shows the right answers.

    One of: ['never', 'afterEach', 'atEnd']. Defaults to atEnd.
    """
    timeLimitMinutes: Annotated[int, Field(ge=1, le=1440)] | None = Field(None, title="Timelimitminutes")
    """
    The number of minutes in which the person must finish the quiz.

    Defaults to no limit.
    """


class SAMInterviewSpecQuote(SAMModel):
    """The tool that prices an order before the person confirms it."""

    model_config = ConfigDict(
        extra="forbid",
    )
    tool: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Tool")
    """
    The name of one of the LLMClient's tools, e.g. a plugin, an MCP server's tool or an extension's tool, which Smarter calls with the order's record before the person confirms it.

    Its result is a JSON object whose status is quoted, with the charges to add to the order, e.g. delivery and taxes, each a label and an amount, or rejected, with a reason. Smarter adds the charges to the order's total itself.
    """


class SAMInterviewSpecRule(SAMModel):
    """A rule that chooses the next step from the person's answer."""

    model_config = ConfigDict(
        extra="forbid",
    )
    goTo: str = Field(..., title="Goto")
    """The name of the step that comes next, or end to finish."""
    when: list[str] | None = Field(None, title="When")
    """
    The answers that the rule applies to: an option's text, a rating, or one of ['correct', 'incorrect', 'both', 'neither'].

    Without it, the rule applies to every answer.
    """


class Format(Enum):
    """
    The format of a field's answer, which Smarter checks.

    One of: ['text', 'email', 'phone', 'date', 'number', 'url', 'address', 'datetime']. Defaults to text.
    """

    text = "text"
    email = "email"
    phone = "phone"
    date = "date"
    number = "number"
    url = "url"
    address = "address"
    datetime = "datetime"


class Type(Enum):
    """
    What the step shows or asks.

    One of: ['content', 'pair', 'multipleChoice', 'rating', 'text', 'field', 'check', 'outcome', 'attest', 'cart'].
    """

    content = "content"
    pair = "pair"
    multipleChoice = "multipleChoice"
    rating = "rating"
    text = "text"
    field = "field"
    check = "check"
    outcome = "outcome"
    attest = "attest"
    cart = "cart"


class SAMInterviewSpecSubmit(SAMModel):
    """The tool that receives the answers once the person finishes."""

    model_config = ConfigDict(
        extra="forbid",
    )
    tool: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Tool")
    """
    The name of one of the LLMClient's tools, e.g. a plugin, an MCP server's tool or an extension's tool, which Smarter calls with the run's record as JSON once the person finishes.

    If its result is a JSON object whose status is rejected, the submission failed, and its reason is shown.
    """


class SAMInterviewSpecValidator(SAMModel):
    """The tool that checks a person's answer."""

    model_config = ConfigDict(
        extra="forbid",
    )
    tool: Annotated[str, Field(min_length=1, max_length=100)] = Field(..., title="Tool")
    """
    The name of one of the LLMClient's tools, e.g. a plugin, an MCP server's tool or an extension's tool, which Smarter calls with a field's answer once it passes the format's own checks.

    Its result is a JSON object whose status is valid, invalid, with a reason, or suggestions, with the values to choose from. A valid result may give a value, e.g. the address that a geocoder found, which Smarter keeps in place of the answer's own.
    """


class SAMInterviewStatus(SAMModel):
    """
    The owner of an Interview, as ``smarter describe`` reports it.

    Read only. The LLMClients that use the Interview are reported in ``dependencies``.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Interview's owner.

    Read only.
    """
    created: datetime_aliased = Field(..., title="Created")
    """
    When the resource was created.

    Read only.
    """
    dependencies: list[SAMDependency] | None = Field(None, title="Dependencies")
    """
    The resources that refer to this one.

    It can't be deleted until each of them is deleted, or no longer refers to it. Lists only the resources that you can read. Read only.
    """
    modified: datetime_aliased = Field(..., title="Modified")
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
    The username of the Interview's owner.

    Read only.
    """


class SAMInterviewSpecStep(SAMModel):
    """One step of an interview: a question to answer, or content to read."""

    model_config = ConfigDict(
        extra="forbid",
    )
    allowOther: bool | None = Field(False, title="Allowother")
    """Whether the person may write an answer of their own to a multipleChoice. Defaults to false."""
    correct: list[str] | None = Field(None, title="Correct")
    """The right options of a quiz's multipleChoice. The answer is right if it picks all of them and no other."""
    format: Format | None = Field(None, title="Format")
    """
    The format of a field's answer, which Smarter checks.

    One of: ['text', 'email', 'phone', 'date', 'number', 'url', 'address', 'datetime']. Defaults to text.
    """
    future: bool | None = Field(None, title="Future")
    """
    Whether a field whose format is datetime refuses a time that has passed, e.g. for a delivery or a pickup.

    Defaults to false.
    """
    generate: SAMInterviewSpecGenerate | None = None
    """
    How the LLM fills in a pair's or a multipleChoice's options, or a content's text, when the person reaches the step.

    The step's own are shown if it fails.
    """
    instructions: Annotated[str, Field(min_length=1, max_length=4000)] | None = Field(None, title="Instructions")
    """What the LLM is told while it takes an order in a cart step, besides how to use the cart, e.g. to suggest a drink with every pizza."""
    maxPicks: Annotated[int, Field(ge=1)] | None = Field(None, title="Maxpicks")
    """
    How many options of a multipleChoice the person may pick.

    Defaults to 1, or to all of them if the step has several correct options.
    """
    maxValue: float | None = Field(None, title="Maxvalue")
    """The largest answer to a field whose format is number."""
    minValue: float | None = Field(None, title="Minvalue")
    """The smallest answer to a field whose format is number."""
    name: Annotated[str, Field(max_length=50)] = Field(..., title="Name")
    """
    The step's name, in snake_case, which goTo refers to.

    Unique.
    """
    next: list[SAMInterviewSpecRule] | None = Field(None, title="Next")
    """
    The rules that choose the next step, the first that matches the answer first.

    Without one that matches, the following step of the list comes next.
    """
    options: list[str | SAMInterviewSpecOption] | None = Field(None, title="Options")
    """
    The options of a pair (exactly 2, each at most 2000 characters of Markdown) or a multipleChoice (2 to 10, each at most 200 characters).

    An order's option may be an object, with its text, price and maxQuantity.
    """
    pattern: Annotated[str, Field(max_length=200)] | None = Field(None, title="Pattern")
    """A regular expression that the whole of a field's text answer must match."""
    points: Annotated[int, Field(ge=1, le=100)] | None = Field(None, title="Points")
    """
    What the right answer earns, for a step with correct or rubric.

    Defaults to 1.
    """
    prompt: Annotated[str, Field(min_length=1, max_length=8000)] = Field(..., title="Prompt")
    """The question, or the content to show, in Markdown."""
    required: bool | None = Field(None, title="Required")
    """
    Whether a field must be answered.

    Defaults to true. The person skips a field that isn't required by sending a message that says so, e.g. skip.
    """
    route: Annotated[str, Field(max_length=50)] | None = Field(None, title="Route")
    """
    Where a triage's outcome sends the record, e.g. billing.

    It is saved with the record, and submit.tool receives it.
    """
    rubric: Annotated[str, Field(max_length=4000)] | None = Field(None, title="Rubric")
    """
    What a good answer to a quiz's text says.

    The LLM grades the answer by it.
    """
    scale: Annotated[int, Field(ge=2, le=10)] | None = Field(None, title="Scale")
    """
    The highest number of a rating.

    Defaults to 5.
    """
    timezone: Annotated[str, Field(max_length=64)] | None = Field(None, title="Timezone")
    """
    The time zone in which a field whose format is datetime reads the person's answer, as an IANA name, e.g. America/Toronto.

    Defaults to UTC.
    """
    type: Type = Field(..., title="Type")
    """
    What the step shows or asks.

    One of: ['content', 'pair', 'multipleChoice', 'rating', 'text', 'field', 'check', 'outcome', 'attest', 'cart'].
    """
    validator: SAMInterviewSpecValidator | None = None
    """
    The tool that checks a field's answer, e.g. an address against a geocoder.

    Smarter asks the step again when the tool refuses the answer, or can't be reached.
    """


class SAMInterviewSpec(SAMModel):
    """The ``spec`` of an Interview manifest: the mode, the steps, and the rules of that mode."""

    model_config = ConfigDict(
        extra="forbid",
    )
    mode: Mode = Field(..., title="Mode")
    """
    What the Interview is for.

    One of: ['survey', 'quiz', 'order', 'booking', 'application', 'triage', 'attestation', 'poll', 'checklist'].
    """
    order: SAMInterviewSpecOrder | None = None
    """
    The currency of an order, or the Catalog that its cart sells from.

    Only for mode: order.
    """
    poll: SAMInterviewSpecPoll | None = None
    """
    Who sees the totals of a poll, and whether votes are anonymous.

    Only with mode: poll.
    """
    quiz: SAMInterviewSpecQuiz | None = None
    """
    The passing score, attempts and time limit of a quiz.

    Only with mode: quiz.
    """
    quote: SAMInterviewSpecQuote | None = None
    """
    The tool that prices an order's fees and taxes before the person confirms it.

    Only for mode: order. Without it, the person confirms the order's total.
    """
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """
    start: str | None = Field(None, title="Start")
    """
    The name of the first step.

    Defaults to the first one of steps.
    """
    steps: list[SAMInterviewSpecStep] = Field(..., max_length=200, min_length=1, title="Steps")
    """
    What the Interview shows and asks.

    At most 200.
    """
    submit: SAMInterviewSpecSubmit | None = None
    """
    The tool that receives the record when the person finishes.

    Only for modes order, booking, application, triage, checklist. Without it, the record is only saved.
    """


class SAMInterview(SAMModel):
    """The manifest of an Interview: a structured conversation, such as a form, a quiz, an order or a poll."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of Interview.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-interview.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMInterviewMetadata
    """The name, description, version, tags and annotations of the Interview."""
    spec: SAMInterviewSpec
    """The settings of the Interview."""
    status: SAMInterviewStatus | None = None
    """
    What Smarter reports about the Interview.

    Read only: it is ignored when a manifest is applied.
    """
