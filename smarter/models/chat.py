"""
Models of the Smarter Chat api contract, version 2.

An LLMClient's configuration, its prompt api's request and response, and the prompt's progress events.

These mirror ``smarter.apps.prompt.contract.models`` in the Smarter Project, whose JSON Schema is
``chat-contract.schema.json``. The SDK always asks for version 2 of the contract (with the
``X-Smarter-Capabilities: chat-contract-v2`` request header), so the deprecated version 1 models are
not mirrored.

Two deliberate differences from the platform's models, both so that an SDK keeps working when the
platform is upgraded:

- every model allows extra fields, including the models of Django rows, whose platform models forbid
  them, and
- values that the platform may add to, such as a plugin's class or a progress event's type, are
  ``str`` rather than ``Literal``. Their known values are listed in the field descriptions.

The SDK's tests validate the platform's published example of every contract model against these
models. See ``scripts/sync-contracts.sh``.
"""

from datetime import datetime
from typing import Annotated, Literal, Union

from pydantic import Field

from smarter.core.typing import SmarterJsonObjectType, SmarterJsonType

from .annotations import SmarterAnnotations
from .base import SmarterModel

CHAT_CONTRACT_V2 = 2
"""The version of the Smarter Chat api contract that the SDK reads."""

CHAT_CONTRACT_V2_CAPABILITY = "chat-contract-v2"
"""The ``X-Smarter-Capabilities`` value with which the SDK asks for version 2 of the contract."""

LLM_MESSAGE_ROLES = ("system", "assistant", "user", "tool")
"""The message roles that the LLM providers accept.

Smarter's own roles, ``smarter`` and ``smarter_error``, are informational.
"""


# ------------------------------------------------------------------------------
# messages
# ------------------------------------------------------------------------------


class PromptChatApiTextPart(SmarterModel):
    """A text part of a message's content."""

    type: Literal["text"]
    text: str


class PromptChatApiImageUrl(SmarterModel):
    """An image, by its url or as a data url."""

    url: str
    detail: Literal["auto", "low", "high"] | None = None


class PromptChatApiImagePart(SmarterModel):
    """An image part of a message's content."""

    type: Literal["image_url"]
    image_url: PromptChatApiImageUrl


class PromptChatApiInputAudio(SmarterModel):
    """Audio, base64 encoded."""

    data: str
    format: Literal["wav", "mp3"]


class PromptChatApiAudioPart(SmarterModel):
    """An audio part of a message's content."""

    type: Literal["input_audio"]
    input_audio: PromptChatApiInputAudio


class PromptChatApiFileRef(SmarterModel):
    """A file, base64 encoded, or by the provider's file id."""

    file_data: str | None = None
    file_id: str | None = None
    filename: str | None = None


class PromptChatApiFilePart(SmarterModel):
    """A file part of a message's content."""

    type: Literal["file"]
    file: PromptChatApiFileRef


class PromptChatApiRefusalPart(SmarterModel):
    """The LLM's refusal, as a part of a message's content."""

    type: Literal["refusal"]
    refusal: str


PromptChatApiContentPart = Annotated[
    Union[
        PromptChatApiTextPart,
        PromptChatApiImagePart,
        PromptChatApiAudioPart,
        PromptChatApiFilePart,
        PromptChatApiRefusalPart,
    ],
    Field(discriminator="type"),
]
"""A part of a message whose content is a list of parts, by its ``type``."""


class PromptChatApiFunctionCall(SmarterModel):
    """The function that a tool call calls."""

    name: str
    arguments: str = Field(..., description="The function's arguments, as a JSON string.")


class PromptChatApiToolCall(SmarterModel):
    """A tool call of an assistant message."""

    id: str
    type: str = "function"
    function: PromptChatApiFunctionCall


class PromptChatApiAttachment(SmarterModel):
    """A file that the person attached to a message, as Smarter Chat shows it."""

    token: str = Field(..., description="The file's token, by which the chat names it.")
    name: str | None = Field(None, description="The file's name, e.g. budget.xlsx.")
    kind: str | None = Field(
        None, description="image or document: whether the LLM sees the file, or reads its text. None until it is ready."
    )
    status: str = Field("ready", description="processing, ready or failed.")
    error: str | None = Field(None, description="Why the file can't be read, in words for the person.")
    size: int | None = Field(None, description="The file's size, in bytes.")
    width: int | None = Field(None, description="An image's width, in pixels.")
    height: int | None = Field(None, description="An image's height, in pixels.")
    number: int | None = Field(
        None, description="The file's number in the conversation, once it is sent, counting from 1."
    )
    url: str | None = Field(None, description="The link that shows the image, or downloads the document.")


class PromptChatApiMessage(SmarterModel):
    """
    A message of a chat thread, in the format of the OpenAI api.

    Smarter adds its own roles: ``smarter`` for informational messages (e.g. the prompt's
    configuration, the tools presented to the LLM, and its token charges), and ``smarter_error``.
    These are saved in the session's history, and are never sent to the LLM.
    """

    role: str = Field(..., description="system, assistant, user, tool, smarter or smarter_error.")
    content: str | list[PromptChatApiContentPart] | None = Field(
        None, description="The message's text, or a list of content parts."
    )
    tool_calls: list[PromptChatApiToolCall] | None = Field(None, description="An assistant message's tool calls.")
    tool_call_id: str | None = Field(None, description="The tool call that a tool message answers.")
    name: str | None = Field(None, description="The name of a tool message's function.")
    smarter_message_id: str | None = Field(
        None, description="The id that Smarter gave the LLM's message, which the feedback api takes."
    )
    smarter_sent_at: str | None = Field(
        None, description="When the message was added to the conversation, in ISO 8601."
    )
    smarter_source: str | None = Field(
        None, description="What wrote a smarter note: interview or team. The platform's own notes have none."
    )
    smarter_attachments: list[PromptChatApiAttachment] | None = Field(
        None, description="The files that the person attached to the message."
    )

    @property
    def text(self) -> str:
        """The message's text: its content, or the text of its text parts, joined by blank lines."""
        if isinstance(self.content, str):
            return self.content
        if not self.content:
            return ""
        return "\n\n".join(part.text for part in self.content if isinstance(part, PromptChatApiTextPart))


class PromptChatApiJournalMetadata(SmarterModel):
    """The ``metadata`` of a chat response."""

    command: str | None = Field(None, description="The journal's command, e.g. prompt.")
    thing: str | None = Field(None, description="The journal's thing, e.g. LLMClient.")
    key: str | None = None


class PromptChatApiErrorBody(SmarterModel):
    """The ``error`` of a chat error response."""

    errorClass: str = Field(..., description="The name of the error's class, e.g. NotFound or LLMProviderError.")
    description: str = Field(..., description="A human-readable description.")
    status: int = Field(..., description="The http status.")


class PromptChatApiErrorResponse(SmarterModel):
    """A chat error response."""

    error: PromptChatApiErrorBody
    api: str | None = None
    metadata: PromptChatApiJournalMetadata | None = None


class PromptChatApiEnvelope(SmarterModel):
    """The fields that every chat response adds beside ``data``."""

    api: str = Field(..., description='The api version, e.g. "smarter.sh/v1".')
    metadata: PromptChatApiJournalMetadata = Field(default_factory=PromptChatApiJournalMetadata)


# ------------------------------------------------------------------------------
# the configuration api
# ------------------------------------------------------------------------------


class PromptChatApiStyleSection(SmarterModel):
    """The colors of one section of the chat ui."""

    background_color: str | None = None
    color: str | None = None
    border_color: str | None = None
    info_color: str | None = None
    link_color: str | None = None
    editor_background_color: str | None = None
    placeholder_color: str | None = None


class PromptChatApiStyles(SmarterModel):
    """The LLMClient's chat ui styles."""

    app_logo_url: str | None = None
    app_background_image_url: str | None = None
    app_background_image_size: str | None = None
    assistant_avatar_url: str | None = None
    user_avatar_url: str | None = None
    font_family: str | None = None
    google_font: str | None = None
    font_size: str | None = None
    border_radius: str | None = None
    main_container: PromptChatApiStyleSection | None = None
    conversation_header: PromptChatApiStyleSection | None = None
    message_list: PromptChatApiStyleSection | None = None
    incoming_message: PromptChatApiStyleSection | None = None
    outgoing_message: PromptChatApiStyleSection | None = None
    message_input: PromptChatApiStyleSection | None = None
    buttons: PromptChatApiStyleSection | None = None
    typing_indicator: PromptChatApiStyleSection | None = None


class PromptChatApiFeedbackSettings(SmarterModel):
    """How people say whether they like one of the LLM's messages: the manifest's ``spec.config.feedback``."""

    buttons: bool = Field(False, description="Show a like and a dislike button beneath each of them.")
    swipe: bool = Field(False, description="Dragging one to the right likes it, and to the left dislikes it.")
    profile: bool = Field(
        False,
        description="The LLMClient remembers something about the visitors who agree to it, and can forget them.",
    )


class PromptChatApiLLMClient(SmarterModel):
    """The LLMClient, as its configuration describes it."""

    id: int
    name: str
    url_llmclient: str | None = Field(None, description="The url of the LLMClient's prompt api.")
    version: str | None = None
    deployed: bool | None = None
    provider: str | None = None
    default_model: str | None = None
    default_system_role: str | None = Field(None, description="The system prompt of a new chat session.")
    app_name: str | None = None
    app_assistant: str | None = None
    app_welcome_message: str | None = None
    app_example_prompts: list[str] | None = None
    app_placeholder: str | None = None
    app_info_url: str | None = None
    app_file_attachment: bool | None = None
    app_attachments: bool | None = Field(
        None, description="Whether the person can attach files: the manifest's spec.config.media.attachments."
    )
    app_microphone: bool | None = Field(
        None, description="Whether the chat shows a microphone: the manifest's spec.config.media.transcription."
    )
    feedback: PromptChatApiFeedbackSettings | None = Field(
        None, description="Whether, and how, the chat asks people if they like the LLM's messages."
    )
    styles: PromptChatApiStyles | None = None
    total_tools: int | None = Field(
        None, description="The number of the LLMClient's extensions, plugins and MCPClients."
    )


class PromptChatApiOrmModel(SmarterModel):
    """The fields of a Django row that the contract returns."""

    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None


class PromptChatApiPluginMeta(PromptChatApiOrmModel):
    """A plugin's metadata."""

    name: str
    description: str | None = None
    version: str | None = None
    tags: list[str] = []
    annotations: SmarterAnnotations | None = None
    plugin_class: str = Field(..., description="api, skill, sql, static, websearch or imagesearch.")


class PromptChatApiLLMClientPlugin(PromptChatApiOrmModel):
    """A plugin of the LLMClient."""

    llmclient: int
    plugin_meta: PromptChatApiPluginMeta


class PromptChatApiLLMClientExtension(PromptChatApiOrmModel):
    """An extension of the LLMClient, whose tools it offers the LLM."""

    llmclient: int
    extension: int = Field(..., description="The Extension's id.")
    name: str = Field(..., description="The Extension's slug, e.g. weather.")
    version: str | None = Field(None, description="The Extension's installed version, e.g. 1.0.0.")
    enabled: bool = Field(..., description="Whether the Extension is enabled, so that its tools are offered.")


class PromptChatApiToolDecision(SmarterModel):
    """
    The user's answer to the tool call that a prompt paused for, sent with the session's next prompt.

    The call is that of the last result's :attr:`PromptChatApiPromptResult.confirmation`.
    """

    toolCallId: str = Field(..., description="The id of the tool call that waits: the confirmation's toolCallId.")
    decision: Literal["allow", "deny"] = Field(
        ..., description="allow runs the call. deny tells the LLM that the user declined it."
    )
    always: bool = Field(
        False,
        description="With allow, whether the user agrees to this call for good, if its canAlwaysAllow is true.",
    )


class PromptChatApiToolConfirmation(SmarterModel):
    """
    A tool call that waits to be allowed or denied, before it runs.

    A call that waits for the user is answered with a :class:`PromptChatApiToolDecision`, in the
    session's next prompt. A call that waits for an approver is decided in the web console: until
    then, the only answer that the session accepts is a deny, which cancels the call.
    """

    toolCallId: str = Field(..., description="The id of the LLM's tool call.")
    server: str = Field(..., description="The name of the resource whose tool it is, e.g. its MCPClient's.")
    tool: str = Field(..., description="The tool's name.")
    arguments: SmarterJsonType = Field(None, description="The arguments that the LLM called it with.")
    canAlwaysAllow: bool = Field(False, description="Whether the user may allow the call for good.")
    waitsFor: str = Field("user", description="Who decides: user, or approver, one of the LLMClient's approvers.")
    expiresAt: datetime | None = Field(
        None, description="When a request for an approver expires, which denies it. None while it waits for the user."
    )


class PromptChatApiContentChoiceOption(SmarterModel):
    """One of the options of a question that the LLM asks."""

    title: str = Field(..., description="The option's short name.")
    content: str = Field("", description="One of a pair, in full, in Markdown. Empty for a multiple choice question.")
    price: float | None = Field(None, description="What one of it costs, for an order's item.")
    currency: str | None = Field(None, description="The ISO 4217 code of the price's currency, e.g. USD.")
    max_quantity: int | None = Field(
        None, description="How many of it the person may pick, by picking its number that many times. None for 1."
    )


class PromptChatApiContentChoiceAnswer(SmarterModel):
    """A person's answer to a question that the LLM asked: a ``smarter_content_choice_answer``."""

    smarter_message_id: str = Field(..., description="The id of the LLM's message that asked the question.")
    picks: list[int] = Field(
        ..., description="The numbers of the options that the person picked, from 1. Empty for neither of a pair."
    )
    other: str = Field(
        "", description="The answer that the person wrote themselves. The prompt's message must contain it too."
    )
    no_opinion: bool = Field(False, description="The person has no opinion about a pair that allows none.")


class PromptChatApiContentChoice(SmarterModel):
    """
    A question that the LLM or an Interview asks: a ``smarter_content_choice``.

    Answer it with a :class:`PromptChatApiContentChoiceAnswer`, in the session's next prompt.
    """

    smarter_message_id: str = Field(..., description="The id of the LLM's message that asked it.")
    kind: str = Field(..., description="pair, multiple_choice, rating, text, content or check.")
    question: str
    options: list[PromptChatApiContentChoiceOption] = Field(..., description="The options, numbered from 1.")
    min_picks: int = Field(..., description="The fewest options that the person may pick.")
    max_picks: int = Field(
        ..., description="The most options that the person may pick. An answer of their own counts as one."
    )
    allow_other: bool = Field(False, description="Whether the person may write an answer of their own.")
    allow_no_opinion: bool = Field(False, description="Whether the person may have no opinion about a pair.")
    scale: int | None = Field(None, description="The highest number of a rating. None for anything else.")
    side_by_side: bool = Field(
        False, description="Whether it is a pair of answers from an A/B test, which the feedback api answers."
    )
    status: str = Field("waiting", description="waiting, answered or skipped.")
    answer: PromptChatApiContentChoiceAnswer | None = Field(
        None, description="The person's answer, if its status is answered."
    )


class PromptChatApiSmarterContentChoice(SmarterModel):
    """One of the questions in the session's history, whose ``smarter_content_choice`` key says what it is."""

    smarter_content_choice: PromptChatApiContentChoice


class PromptChatApiCartLine(SmarterModel):
    """One line of an order's cart: an item, its choices, how many, and what it costs."""

    line_id: int = Field(..., description="The line's id, by which the LLM changes or removes it.")
    item_id: str = Field(..., description="The item's id in the Catalog.")
    name: str = Field(..., description="The item's name.")
    quantity: int = Field(..., description="How many of it.")
    options: list[str] = Field(
        default_factory=list, description="The options that it picked, each with its group's name, e.g. Size: Large."
    )
    removals: list[str] = Field(default_factory=list, description="The ingredients that it leaves off.")
    note: str = Field("", description="What the person asked for that no option covers.")
    unit_price: str = Field(..., description="What one costs, with its options: a decimal, e.g. 16.75.")
    total: str = Field(..., description="The unit price times the quantity: a decimal.")


class PromptChatApiCart(SmarterModel):
    """
    An order's cart, which an Interview's cart step fills from a Catalog, and Smarter prices.

    Its amounts are decimals written as strings, e.g. ``33.50``, so that they are exact.
    """

    currency: str = Field(..., description="The ISO 4217 code of the prices' currency.")
    lines: list[PromptChatApiCartLine] = Field(default_factory=list, description="The lines, in the order added.")
    subtotal: str = Field(..., description="The sum of the lines' totals: a decimal.")


class PromptChatApiInterviewProgress(SmarterModel):
    """How far a person is through the LLMClient's Interview: a ``smarter_interview``."""

    name: str = Field(..., description="The Interview's name.")
    mode: str = Field(
        ...,
        description="survey, quiz, order, booking, application, triage, attestation, poll or checklist.",
    )
    status: str = Field(..., description="in_progress, finished or timed_out.")
    answered: int = Field(..., description="The steps that the person has answered.")
    steps: int = Field(
        ..., description="The most steps that the Interview has: how many remain depends on the answers."
    )
    deadline: str | None = Field(None, description="When a quiz with a time limit must be finished, in ISO 8601.")
    score: float | None = Field(None, description="The points that a finished quiz's answers earned.")
    max_score: float | None = Field(None, description="The points of the steps that a quiz asked.")
    passed: bool | None = Field(None, description="Whether a finished quiz was passed.")
    cart: PromptChatApiCart | None = Field(None, description="An order's cart, once the person reaches its cart step.")


class PromptChatApiExperimentVariant(SmarterModel):
    """The variant of the LLMClient's A/B test that answered: a ``smarter_experiment``."""

    experiment: str = Field(..., description="The name of the A/B test: the manifest's spec.config.experiment.name.")
    variant: str = Field(..., description="a, the LLMClient's own settings, or the name of one of the variants.")
    model: str | None = Field(None, description="The model that wrote the variant's answer.")
    temperature: float | None = Field(None, description="The temperature of the variant's request.")


class PromptChatApiPromptRequest(SmarterModel):
    """The prompt api's request body."""

    session_key: str | None = None
    messages: list[PromptChatApiMessage]
    confirmation: PromptChatApiToolDecision | None = Field(
        None,
        description=(
            "The answer to the tool call that the session's last prompt paused for. A prompt with an answer continues "
            "that prompt, and its messages are ignored. A prompt without one declines every call that waits."
        ),
    )
    smarter_attachments: list[str] | None = Field(
        None, description="The tokens of the files that the last of the messages is sent with, once they are ready."
    )
    smarter_content_choice_answer: PromptChatApiContentChoiceAnswer | None = Field(
        None,
        description=(
            "The answer to the question that the session's last prompt ended with. A prompt without one skips the "
            "question."
        ),
    )


class PromptChatApiLLMClientRequest(PromptChatApiOrmModel):
    """A request that Smarter sent to the LLM."""

    llmclient: int
    request: PromptChatApiPromptRequest | None = None
    session_key: str | None = None
    is_aggregation: bool | None = None


class PromptChatApiPromptToolCall(PromptChatApiOrmModel):
    """A tool call of the chat session."""

    prompt: int
    plugin: int | None = None
    function_name: str | None = None
    function_args: str | None = None
    request: SmarterJsonType = None
    response: SmarterJsonType = None
    message_id: str = Field("", description="The smarter_message_id of the LLM's message that made it.")
    output: str = Field("", description="What the tool returned.")
    resource_locator: str = Field(
        "", description="The record locator of the plugin, MCPClient, Extension or Vectorsearch that answered it."
    )


class PromptChatApiPromptPluginUsage(PromptChatApiOrmModel):
    """A use of a plugin in the chat session."""

    prompt: int
    plugin: int
    input_text: str | None = None


class PromptChatApiPluginSelection(PromptChatApiOrmModel):
    """A plugin selector's decision in the chat session."""

    plugin_selector: int
    search_term: str | None = None
    messages: list[PromptChatApiMessage] | None = None
    session_key: str | None = None


class PromptChatApiFeedback(SmarterModel):
    """A person's like or dislike of one of the LLM's messages: a ``smarter_feedback``."""

    smarter_message_id: str = Field(..., description="The message's id, which the message has under the same key.")
    vote: Literal["like", "dislike", "neutral"] | None = Field(
        ..., description="like, dislike or neutral, or None when the person withdraws their vote."
    )


class PromptChatApiSmarterFeedback(SmarterModel):
    """A person's feedback, wherever the api sends or returns it."""

    smarter_feedback: PromptChatApiFeedback


class PromptChatApiHistory(SmarterModel):
    """
    The chat session's history.

    ``prompt_tool_call_history`` is returned only in the complete configuration, with ``verbose=True``.
    """

    chat_history: list[PromptChatApiMessage] = Field(
        default_factory=list, description="The session's messages, which restore the chat thread."
    )
    prompt_tool_call_history: list[PromptChatApiPromptToolCall] | None = None
    prompt_plugin_usage_history: list[PromptChatApiPromptPluginUsage] | None = None
    plugin_selector_history: list[PromptChatApiPluginSelection] | None = None
    llmclient_request_history: list[PromptChatApiLLMClientRequest] | None = None
    feedback: list[PromptChatApiSmarterFeedback] = Field(
        default_factory=list, description="The person's likes and dislikes of the session's messages."
    )
    content_choices: list[PromptChatApiSmarterContentChoice] = Field(
        default_factory=list,
        description="The questions with options that the session asked, with the person's answers.",
    )
    interview: PromptChatApiInterviewProgress | None = Field(
        None, description="How far the person is through the LLMClient's Interview, if the session started it."
    )
    approval: PromptChatApiToolConfirmation | None = Field(
        None, description="The tool call that waits for one of the LLMClient's approvers, if one does."
    )


class PromptChatApiMetaData(SmarterModel):
    """
    The LLMClient's state.

    The complete configuration, from :meth:`~smarter.resources.llmclients.LLMClients.config` with
    ``verbose=True``, adds the platform's other details of the LLMClient, which this model accepts as extra fields.
    """

    ready: bool | None = None
    is_valid: bool | None = None
    is_deployed: bool | None = None
    is_authentication_required: bool | None = Field(
        None, description="True if the LLMClient requires a Smarter api key, or a logged-in user."
    )
    is_custom_domain: bool | None = Field(None, description="True if the request's host is a custom domain.")


class PromptChatApiListMetaData(SmarterModel):
    """The counts of a list of the LLMClient's plugins or extensions."""

    total_plugins: int | None = None
    plugins_returned: int | None = None
    total_extensions: int | None = None
    extensions_returned: int | None = None


class PromptChatApiPluginList(SmarterModel):
    """
    The LLMClient's plugins.

    The list itself is returned only in the complete configuration, with ``verbose=True``. Otherwise
    ``plugins`` is empty, and ``meta_data`` has the counts.
    """

    meta_data: PromptChatApiListMetaData
    plugins: list[PromptChatApiLLMClientPlugin] = Field(default_factory=list)


class PromptChatApiExtensionList(SmarterModel):
    """
    The LLMClient's extensions.

    The list itself is returned only in the complete configuration, with ``verbose=True``. Otherwise
    ``extensions`` is empty, and ``meta_data`` has the counts.
    """

    meta_data: PromptChatApiListMetaData
    extensions: list[PromptChatApiLLMClientExtension] = Field(default_factory=list)


class PromptChatApiConfig(SmarterModel):
    """
    An LLMClient's chat configuration.

    The LLMClient, the chat session's key and history, and its plugins and extensions.

    A new session's configuration has an empty history. Pass its ``session_key`` to the prompt api
    to continue the session.
    """

    contract: int = CHAT_CONTRACT_V2
    session_key: str = Field(..., description="The chat session's key.")
    sandbox_mode: bool = Field(..., description="True for a workbench url.")
    debug_mode: bool = Field(..., description="The platform's ENABLE_REACTAPP_DEBUG_MODE waffle switch.")
    meta_data: PromptChatApiMetaData
    llmclient: PromptChatApiLLMClient
    history: PromptChatApiHistory
    plugins: PromptChatApiPluginList
    extensions: PromptChatApiExtensionList | None = None


class PromptChatApiConfigRequest(SmarterModel):
    """The configuration api's request body."""

    session_key: str | None = Field(None, description="The chat session's key, or None for a new session.")
    new_session: bool = Field(
        False, description="Start a new session, rather than continue an authenticated user's latest one."
    )


class PromptChatApiConfigResponse(PromptChatApiEnvelope):
    """The configuration api's response."""

    data: PromptChatApiConfig


class PromptChatApiProviderRequest(SmarterModel):
    """
    The chat session's conversation, as the request body that Smarter sends to the LLM provider.

    It is a request to an OpenAI-compatible ``v1/chat/completions`` api, without any of Smarter's own
    content: no ``smarter`` or ``smarter_error`` messages, no ``smarter_*`` fields, no api url or key.
    It can be sent with curl, or pasted into the Prompt Passthrough page. Its messages are the whole
    conversation, including the latest answer, so that a prompt engineer can add the next user
    message. Its model, temperature, token limit and tools are the latest prompt's.

    A prompt's result includes it, as ``smarter_provider_request``, in the web console's workbench
    only, whose Smarter Chat saves it as a JSON file. Fields without a value are left out.
    """

    model: str | None = Field(None, description="The LLM's model, e.g. gpt-4o-mini.")
    messages: list[PromptChatApiMessage] = Field(
        default_factory=list, description="The conversation's system, user, assistant and tool messages."
    )
    temperature: float | None = None
    max_completion_tokens: int | None = None
    tools: list[SmarterJsonObjectType] | None = Field(
        None, description="The function definitions that the LLM may call, in the OpenAI format."
    )
    tool_choice: str | None = Field(None, description="auto, when the request has tools.")
    reasoning_effort: str | None = Field(None, description="none, for a model that requires it with tools.")


class PromptChatApiAnthropicMessage(SmarterModel):
    """
    A turn of a conversation, in the format of Anthropic's Messages api.

    The api has no system or tool messages: the system prompt is the request's ``system``, an
    assistant's tool calls are its ``tool_use`` blocks, and the tools' results are ``tool_result``
    blocks of the user's turn that follows.
    """

    role: Literal["user", "assistant"] = Field(..., description="Whose turn it is.")
    content: str | list[SmarterJsonObjectType] = Field(
        ..., description="The turn's text, or its blocks: text, image, tool_use and tool_result blocks."
    )


class PromptChatApiAnthropicRequest(SmarterModel):
    """
    The chat session's conversation, as the body of a request to Anthropic's ``v1/messages`` api.

    It is what Smarter sends to a Provider whose ``api`` is ``anthropic-messages``: the conversation
    of :class:`PromptChatApiProviderRequest`, translated. Fields without a value are left out.
    """

    model: str | None = Field(None, description="The LLM's model, e.g. claude-opus-5-5.")
    max_tokens: int = Field(..., description="The most tokens that the answer may have, which the api requires.")
    system: str | None = Field(None, description="The system prompt.")
    messages: list[PromptChatApiAnthropicMessage] = Field(
        default_factory=list, description="The conversation's turns, the user's and the assistant's in turn."
    )
    tools: list[SmarterJsonObjectType] | None = Field(
        None, description="The tools that the LLM may call: a name, a description and an input_schema each."
    )
    tool_choice: SmarterJsonObjectType | None = Field(None, description='{"type": "auto"}, when the request has tools.')
    output_config: SmarterJsonObjectType | None = Field(
        None, description='The effort of the answer, e.g. {"effort": "low"}.'
    )


# ------------------------------------------------------------------------------
# the prompt api
# ------------------------------------------------------------------------------


class PromptChatApiChoice(SmarterModel):
    """A choice of a chat completion."""

    index: int = 0
    finish_reason: str | None = Field(None, description="e.g. stop, length or tool_calls.")
    message: PromptChatApiMessage | None = None


class PromptChatApiTokenDetails(SmarterModel):
    """The breakdown of a completion's tokens."""

    reasoning_tokens: int | None = None
    cached_tokens: int | None = None
    audio_tokens: int | None = None


class PromptChatApiUsage(SmarterModel):
    """A chat completion's token usage."""

    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    prompt_tokens_details: PromptChatApiTokenDetails | None = None
    completion_tokens_details: PromptChatApiTokenDetails | None = None


class PromptChatApiCompletion(SmarterModel):
    """The LLM's chat completion, in the format of the OpenAI api."""

    id: str | None = None
    object: str | None = None
    created: int | None = None
    model: str | None = None
    choices: list[PromptChatApiChoice] = Field(default_factory=list)
    usage: PromptChatApiUsage | None = None
    system_fingerprint: str | None = None
    service_tier: str | None = None


class PromptChatApiPromptResult(SmarterModel):
    """The result of a prompt."""

    contract: int = CHAT_CONTRACT_V2
    status: int = Field(..., description="The prompt's http status: 200, or the LLM provider's error status.")
    messages: list[PromptChatApiMessage] = Field(
        default_factory=list, description="The messages that the prompt added to the chat thread, in order."
    )
    completion: PromptChatApiCompletion | None = Field(None, description="The LLM's chat completion.")
    plugins: list[str] = Field(default_factory=list, description="The plugins that Smarter selected.")
    tools: list[str] = Field(default_factory=list, description="The functions that the LLM could call.")
    smarter_provider_request: PromptChatApiAnthropicRequest | PromptChatApiProviderRequest | None = Field(
        None,
        description=(
            "The conversation, after this prompt, as the request body that Smarter sends to the LLM provider, in the "
            "Provider's own api: OpenAI's Chat Completions, or Anthropic's Messages. In the web console's workbench "
            "only."
        ),
        # Anthropic's request first: it alone requires max_tokens, so an OpenAI request never matches it.
        union_mode="left_to_right",
    )
    confirmation: PromptChatApiToolConfirmation | None = Field(
        None,
        description=(
            "The tool call that the prompt paused for, until the user allows or denies it with the session's next "
            "prompt."
        ),
    )
    smarter_content_choice: PromptChatApiContentChoice | None = Field(
        None, description="The question that the LLM or an Interview asks, which the session's next prompt answers."
    )
    smarter_interview: PromptChatApiInterviewProgress | None = Field(
        None, description="How far the person is through the LLMClient's Interview, if the chat started it."
    )
    smarter_experiment: PromptChatApiExperimentVariant | None = Field(
        None, description="The variant of the LLMClient's split A/B test that answered, if the session is part of one."
    )

    @property
    def assistant_messages(self) -> list[PromptChatApiMessage]:
        """The assistant messages that the prompt added, which are the LLM's replies and tool calls."""
        return [message for message in self.messages if message.role == "assistant"]

    @property
    def text(self) -> str:
        """The text of the LLM's final reply: the last assistant message that has content, or an empty string."""
        for message in reversed(self.assistant_messages):
            if message.text:
                return message.text
        return ""


class PromptChatApiPromptResponse(PromptChatApiEnvelope):
    """
    The prompt api's response.

    A failed prompt has ``error`` too, and its ``data.messages`` include a ``smarter_error`` message.
    """

    data: PromptChatApiPromptResult
    error: PromptChatApiErrorBody | None = None

    @property
    def text(self) -> str:
        """The text of the LLM's final reply.

        See :attr:`PromptChatApiPromptResult.text`.
        """
        return self.data.text


# ------------------------------------------------------------------------------
# the feedback api
# ------------------------------------------------------------------------------


class PromptChatApiFeedbackRequest(PromptChatApiSmarterFeedback):
    """The feedback api's request body: a person's vote on one of the LLM's messages, which replaces their last."""

    session_key: str | None = Field(
        None, description="The chat session's key, unless the session_key query parameter has it."
    )


class PromptChatApiPickRequest(SmarterModel):
    """The feedback api's request body for a side-by-side pair: the person's pick, which is final."""

    session_key: str | None = Field(
        None, description="The chat session's key, unless the session_key query parameter has it."
    )
    smarter_content_choice_answer: PromptChatApiContentChoiceAnswer = Field(
        ..., description="The pick, whose smarter_message_id is that of the message that shows the pair."
    )


class PromptChatApiForgetRequest(SmarterModel):
    """
    The feedback api's request body that asks the LLMClient to forget the visitor.

    It deletes the visitor's profile, and the facts that the LLMClient remembers about them. Their
    chat sessions and votes stay, and no longer name them.
    """

    session_key: str | None = Field(
        None, description="The chat session's key, unless the session_key query parameter has it."
    )
    smarter_forget_me: Literal[True] = Field(..., description="Always true.")


class PromptChatApiSmarterForgotten(SmarterModel):
    """The answer to a request to forget the visitor."""

    smarter_forgotten: bool = Field(
        ..., description="True if the LLMClient had a profile of the visitor, which it deleted."
    )


class PromptChatApiFeedbackResponse(PromptChatApiEnvelope):
    """The feedback api's response: the saved vote, the pair with the person's pick, or whether it forgot them."""

    data: PromptChatApiSmarterFeedback | PromptChatApiSmarterContentChoice | PromptChatApiSmarterForgotten


# ------------------------------------------------------------------------------
# the transcription api
# ------------------------------------------------------------------------------


class PromptChatApiRecording(SmarterModel):
    """A recording of what a person said into the chat's microphone."""

    data: str = Field(..., description="The recording, base64-encoded: at most about three minutes.")
    format: Literal["webm", "ogg", "mp4", "m4a", "mp3", "wav"] = Field(..., description="The recording's format.")


class PromptChatApiTranscriptionRequest(SmarterModel):
    """The transcription api's request body: a recording, to turn into text."""

    session_key: str | None = Field(
        None, description="The chat session's key, unless the session_key query parameter has it."
    )
    smarter_transcription: PromptChatApiRecording


class PromptChatApiTranscript(SmarterModel):
    """What a recording says."""

    text: str = Field(..., description="The text.")


class PromptChatApiSmarterTranscript(SmarterModel):
    """The transcription api's data."""

    smarter_transcription: PromptChatApiTranscript


class PromptChatApiTranscriptionResponse(PromptChatApiEnvelope):
    """The transcription api's response: the recording's text."""

    data: PromptChatApiSmarterTranscript


# ------------------------------------------------------------------------------
# the attachment api
# ------------------------------------------------------------------------------


class PromptChatApiAttachmentRequest(SmarterModel):
    """
    The attachment api's request body, once a file is uploaded: which files are ready, or which one to delete.

    The upload itself is a form (``multipart/form-data``), whose ``file`` is the file.
    """

    session_key: str | None = Field(
        None, description="The chat session's key, unless the session_key query parameter has it."
    )
    smarter_attachments: list[str] = Field(
        default_factory=list, description="The tokens of the files that the chat asks about."
    )
    smarter_remove_attachment: str | None = Field(None, description="The token of a file to delete.")


class PromptChatApiSmarterAttachments(SmarterModel):
    """The attachment api's data."""

    smarter_attachments: list[PromptChatApiAttachment]


class PromptChatApiAttachmentResponse(PromptChatApiEnvelope):
    """The attachment api's response: the uploaded file, or the files that the chat asked about."""

    data: PromptChatApiSmarterAttachments


# ------------------------------------------------------------------------------
# the prompt's Server-Sent Events
# ------------------------------------------------------------------------------


class PromptChatApiProgressEvent(SmarterModel):
    """
    The data of a ``progress`` event: a step of a running prompt.

    Events may carry more fields, depending on their type, e.g. ``tool`` and ``arguments``.
    """

    type: str = Field(
        ...,
        description=(
            "llm_request, tool_requested, tool_responded, plugin_called, mcp_tool_called, "
            "mcp_tool_responded or mcp_tool_failed."
        ),
    )
    message: str = Field(..., description="A short sentence, which a chat ui can display as is.")


class PromptChatApiProgressResult(SmarterModel):
    """The data of the final ``result`` event."""

    status: int = Field(..., description="The prompt's http status.")
    response: PromptChatApiPromptResponse | PromptChatApiErrorResponse = Field(
        ..., description="Exactly the JSON of a non-streaming response."
    )


__all__ = [
    "CHAT_CONTRACT_V2",
    "CHAT_CONTRACT_V2_CAPABILITY",
    "LLM_MESSAGE_ROLES",
    "PromptChatApiAnthropicMessage",
    "PromptChatApiAnthropicRequest",
    "PromptChatApiAttachment",
    "PromptChatApiAttachmentRequest",
    "PromptChatApiAttachmentResponse",
    "PromptChatApiAudioPart",
    "PromptChatApiCart",
    "PromptChatApiCartLine",
    "PromptChatApiChoice",
    "PromptChatApiCompletion",
    "PromptChatApiConfig",
    "PromptChatApiConfigRequest",
    "PromptChatApiConfigResponse",
    "PromptChatApiContentChoice",
    "PromptChatApiContentChoiceAnswer",
    "PromptChatApiContentChoiceOption",
    "PromptChatApiContentPart",
    "PromptChatApiEnvelope",
    "PromptChatApiErrorBody",
    "PromptChatApiErrorResponse",
    "PromptChatApiExperimentVariant",
    "PromptChatApiExtensionList",
    "PromptChatApiFeedback",
    "PromptChatApiFeedbackRequest",
    "PromptChatApiFeedbackResponse",
    "PromptChatApiFeedbackSettings",
    "PromptChatApiFilePart",
    "PromptChatApiFileRef",
    "PromptChatApiForgetRequest",
    "PromptChatApiFunctionCall",
    "PromptChatApiHistory",
    "PromptChatApiImagePart",
    "PromptChatApiImageUrl",
    "PromptChatApiInputAudio",
    "PromptChatApiInterviewProgress",
    "PromptChatApiJournalMetadata",
    "PromptChatApiLLMClient",
    "PromptChatApiLLMClientExtension",
    "PromptChatApiLLMClientPlugin",
    "PromptChatApiLLMClientRequest",
    "PromptChatApiListMetaData",
    "PromptChatApiMessage",
    "PromptChatApiMetaData",
    "PromptChatApiOrmModel",
    "PromptChatApiPickRequest",
    "PromptChatApiPluginList",
    "PromptChatApiPluginMeta",
    "PromptChatApiPluginSelection",
    "PromptChatApiProgressEvent",
    "PromptChatApiProgressResult",
    "PromptChatApiPromptPluginUsage",
    "PromptChatApiPromptRequest",
    "PromptChatApiPromptResponse",
    "PromptChatApiPromptResult",
    "PromptChatApiPromptToolCall",
    "PromptChatApiProviderRequest",
    "PromptChatApiRecording",
    "PromptChatApiRefusalPart",
    "PromptChatApiSmarterAttachments",
    "PromptChatApiSmarterContentChoice",
    "PromptChatApiSmarterFeedback",
    "PromptChatApiSmarterForgotten",
    "PromptChatApiSmarterTranscript",
    "PromptChatApiStyleSection",
    "PromptChatApiStyles",
    "PromptChatApiTextPart",
    "PromptChatApiTokenDetails",
    "PromptChatApiToolCall",
    "PromptChatApiToolConfirmation",
    "PromptChatApiToolDecision",
    "PromptChatApiTranscript",
    "PromptChatApiTranscriptionRequest",
    "PromptChatApiTranscriptionResponse",
    "PromptChatApiUsage",
]
