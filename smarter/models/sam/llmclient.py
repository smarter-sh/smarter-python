"""
LLMClient: An AI application that people or programs talk to: an LLM with its instructions, tools, rules and chat window.

See `LLMClient <https://docs.smarter.sh/smarter-resources/smarter-llmclient.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import ConfigDict, EmailStr, Field, PositiveInt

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


class SAMLLMClientCustomDomain(SAMModel):
    """The custom domain on which an LLMClient is served."""

    aws_hosted_zone_id: str = Field(..., title="Aws Hosted Zone Id")
    """The id of the domain's AWS Route53 hosted zone, e.g. Z0123456789ABCDEFGHIJ."""
    domain_name: str = Field(..., title="Domain Name")
    """The domain name, e.g. example.com."""


class SAMLLMClientMetadata(SAMModel):
    """
    The ``metadata`` of an LLMClient.

    Its ``name`` is part of the URL at which the LLMClient is deployed.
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


class SAMLLMClientSpecConfigActionsEmail(SAMModel):
    """
    The recipients of the emails that the LLM may send.

    Example::

        email:
          to:
            - registrar@example.com
          subjectPrefix: "[Stackademy]"
    """

    subjectPrefix: Annotated[str, Field(max_length=60)] | None = Field("", title="Subjectprefix")
    """
    Text that starts the subject of every email, before the LLM's, at most 60 characters.

    Example: '[Stackademy]'.
    """
    to: list[EmailStr] = Field(..., min_length=1, title="To")
    """
    The addresses that every email goes to.

    The LLM can't change them. Example: ['registrar@example.com'].
    """


class SAMLLMClientSpecConfigActionsSlack(SAMModel):
    """
    The Slack channel to which the LLM may post.

    The channel must be one of the platform's ``SMARTER_SUBSYSTEM_SLACK_ACTION_CHANNELS``, which the operator lists:
    the bot token is the platform's, so a manifest can't choose where it posts.

    Example::

        slack:
          channel: registrar
    """

    channel: Annotated[str, Field(min_length=1, max_length=80)] = Field(..., title="Channel")
    """
    The Slack channel, by name, with or without its #, that every message goes to.

    It must be one of the channels that the platform's operator allows. The LLM can't change it. Example: 'registrar'.
    """


class SAMLLMClientSpecConfigAgentsLLMClient(SAMModel):
    """
    Another LLMClient, which this one can call as a tool.

    Example::

        - name: stackademy_registrar
          description: Knows the course catalog, and which courses have seats left.
    """

    accountNumber: str | None = Field(None, title="Accountnumber")
    """
    The account that the LLMClient belongs to, e.g. a department's, which this LLMClient's owner must be able to read.

    Example: '2718-2818-0002'.
    """
    description: Annotated[str, Field(max_length=1000)] | None = Field(None, title="Description")
    """
    What the LLM reads about the LLMClient, to decide when to ask it.

    The LLMClient's own description by default. Example: 'Knows which courses have seats left.'
    """
    name: Annotated[str, Field(min_length=1)] = Field(..., title="Name")
    """
    The name of the LLMClient that the LLM may ask.

    Without accountNumber, the nearest LLMClient of that name in the owner's account tree. Example: 'stackademy_registrar'.
    """


class SAMLLMClientSpecConfigApproval(SAMModel):
    """
    The tool calls that wait for a person's approval, and who can give it.

    Example::

        approval:
          tools:
            - issue_refund
            - send_*
          approvers:
            - jane_doe
          expiresAfterHours: 24
    """

    approvers: list[str] | None = Field(None, title="Approvers")
    """
    The usernames of the users of the LLMClient's account who may approve or deny its calls.

    Without them, the account's admins may. Nobody approves their own request. Example: ['jane_doe'].
    """
    expiresAfterHours: Annotated[int, Field(ge=1, le=720)] | None = Field(24, title="Expiresafterhours")
    """
    How long a request waits for an approver before it expires, and its call is denied.

    24 by default, at most 720. Example: 4.
    """
    tools: list[str] | None = Field(None, title="Tools")
    """
    Glob patterns of the names of the tools whose every call waits for an approver, whatever resource offers them: a plugin's name, an Extension's or an MCP server's tool.

    Example: ['issue_refund', 'send_*'].
    """


class Mode(Enum):
    """
    How the chat treats people who are not signed in.

    anonymous, the default: every chat session is anonymous. optional: a session is authenticated if the page that embeds the chat says who its user is, and anonymous otherwise. required: the chat answers only users whom the page identifies. Example: optional.
    """

    anonymous = "anonymous"
    optional = "optional"
    required = "required"


class SAMLLMClientSpecConfigAuthentication(SAMModel):
    """
    How an LLMClient identifies the people who chat with it.

    Example::

        authentication:
          mode: optional
          secret: my_chat_signing_secret

    or, with an identity provider::

        authentication:
          mode: required
          issuer: https://login.example.com/
          audience: my-application
    """

    audience: str | None = Field(None, title="Audience")
    """
    The audience of your users' tokens, their aud claim, e.g. your application's client id with the identity provider.

    A token for anyone else is refused. Required with issuer. Example: my-application.
    """
    issuer: str | None = Field(None, title="Issuer")
    """
    The https url of the identity provider that issues your users' tokens, exactly as it is in their iss claim.

    Smarter reads the provider's public keys from its OpenID Connect configuration. Requires audience. Example: https://login.example.com/.
    """
    mode: Mode | None = Field(Mode.anonymous, title="Mode")
    """
    How the chat treats people who are not signed in.

    anonymous, the default: every chat session is anonymous. optional: a session is authenticated if the page that embeds the chat says who its user is, and anonymous otherwise. required: the chat answers only users whom the page identifies. Example: optional.
    """
    secret: str | None = Field(None, title="Secret")
    """
    The name of the Secret that your application's backend signs its users' tokens with, with the HS256 algorithm.

    Its value is at least 32 characters. Set either secret or issuer, unless mode is anonymous. Example: my_chat_signing_secret.
    """


class SAMLLMClientSpecConfigCompaction(SAMModel):
    """
    When the earlier turns of a long conversation are summarized, and by which model.

    Example::

        compaction:
          maxContextTokens: 64000
          threshold: 0.8
          keepRecentTurns: 2
          model: gpt-5-mini
          instructions: Keep every course code and price that the student asked about.
    """

    clearToolResults: bool | None = Field(True, title="Cleartoolresults")
    """
    Clears the results of old tool calls before anything is summarized: the LLM reads that the result was cleared, and may call the tool again.

    False keeps them until their turns are summarized. True by default. Example: false.
    """
    enabled: bool | None = Field(True, title="Enabled")
    """
    Compacts a long conversation before it passes the budget: the results of old tool calls are cleared, then the older turns are summarized.

    False cuts the oldest turns instead, without a summary. True by default. Example: false.
    """
    instructions: Annotated[str, Field(min_length=1, max_length=2000)] | None = Field(None, title="Instructions")
    """
    What the summaries must keep, in addition to what every summary keeps: the person's goals, the facts and numbers they gave, the decisions, and what is still open.

    Example: 'Keep every course code and price that the student asked about.'
    """
    keepRecentTurns: Annotated[int, Field(ge=1, le=20)] | None = Field(2, title="Keeprecentturns")
    """
    How many of the latest turns (a person's message, and everything that answers it) a compaction keeps word for word, with their tool results.

    Fewer are kept when they alone pass the budget. 2 by default, at most 20. Example: 3.
    """
    maxContextTokens: Annotated[int, Field(ge=2000, le=10000000)] | None = Field(None, title="Maxcontexttokens")
    """
    The most tokens of the conversation that one request sends the LLM.

    More keeps more of a long chat word for word, and costs more per prompt. The model's context window, less its answer's tokens, is the most that it can be. The platform's SMARTER_LLM_MAX_CONTEXT_TOKENS by default. At least 2000. Example: 64000.
    """
    model: Annotated[str, Field(min_length=1, max_length=255)] | None = Field(None, title="Model")
    """
    The model that writes the summaries, one of the LLMClient's Provider's models, e.g. a smaller and cheaper one.

    The LLMClient's own model by default. Example: 'gpt-5-mini'.
    """
    threshold: Annotated[float, Field(ge=0.5, le=0.95)] | None = Field(0.8, title="Threshold")
    """
    The share of maxContextTokens at which the conversation is compacted.

    0.8 by default, from 0.5 to 0.95. Example: 0.75.
    """


class Mode1(Enum):
    """'sideBySide': a share of the person's messages get two answers, the control's and a variant's, unnamed and in random order, and the person picks the better one.

    'split': each new chat session is answered by the control or one variant, chosen by the variants' weights, and keeps it.
    """

    sideBySide = "sideBySide"
    split = "split"


class SAMLLMClientSpecConfigExperimentPrompt(SAMModel):
    """
    The prompt settings that a variant of an experiment changes.

    The settings of ``spec.config.prompt`` that a variant changes. Every setting that it leaves out is the control's.

    Example::

        prompt:
          defaultModel: gpt-6-sol
          defaultTemperature: 0.3
    """

    defaultMaxTokens: Annotated[int, Field(ge=1)] | None = Field(None, title="Defaultmaxtokens")
    """
    The most tokens of the variant's answers.

    Example: 1024.
    """
    defaultModel: str | None = Field(None, title="Defaultmodel")
    """
    The variant's model.

    Example: gpt-6-sol.
    """
    defaultSystemRole: Annotated[str, Field(max_length=32768)] | None = Field(None, title="Defaultsystemrole")
    """The variant's system prompt, in place of the control's whole system prompt."""
    defaultTemperature: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(None, title="Defaulttemperature")
    """
    The variant's temperature.

    Example: 0.3.
    """
    provider: str | None = Field(None, title="Provider")
    """
    The variant's LLM provider.

    Example: openai.
    """


class SAMLLMClientSpecConfigExperimentSideBySide(SAMModel):
    """
    How many messages of a side-by-side experiment are answered twice.

    Example::

        sideBySide:
          percent: 10
    """

    percent: Annotated[int, Field(ge=1, le=100)] | None = Field(10, title="Percent")
    """
    The share of a person's messages, in percent, that get two answers to choose from.

    Each of them costs about twice as much as a message with one answer. 10 by default. Example: 10.
    """


class SAMLLMClientSpecConfigExperimentVariant(SAMModel):
    """
    One variant of an experiment, and its share of the conversations.

    Example::

        - name: b
          weight: 50
          prompt:
            defaultModel: gpt-6-sol
    """

    name: Annotated[str, Field(max_length=50)] = Field(..., title="Name")
    """
    The variant's name, which the report shows.

    Any name but 'a', the control's. Example: b.
    """
    prompt: SAMLLMClientSpecConfigExperimentPrompt
    """The settings of spec.config.prompt that the variant changes: provider, defaultModel, defaultSystemRole, defaultTemperature and defaultMaxTokens."""
    weight: Annotated[int, Field(ge=1, le=99)] | None = Field(None, title="Weight")
    """
    The percentage of new chat sessions that the variant answers.

    The control answers the rest. Only in a split experiment. Example: 50.
    """


class SAMLLMClientSpecConfigFeedback(SAMModel):
    """
    How a person rates the LLM's answers.

    Example::

        feedback:
          buttons: true
          swipe: true
    """

    buttons: bool | None = Field(False, title="Buttons")
    """
    Shows a like and a dislike button beneath each of the LLM's answers.

    False by default. Example: true.
    """
    swipe: bool | None = Field(False, title="Swipe")
    """
    Lets people drag one of the LLM's answers to the right to like it, or to the left to dislike it, with a finger or a pen.

    A mouse's drag selects text, so a device whose main pointer is a mouse shows the buttons instead. Turn on buttons too, for the people who use a screen reader on a phone. False by default. Example: true.
    """


class SAMLLMClientSpecConfigMediaAttachments(SAMModel):
    """
    The files that a person can attach to a message.

    It lets the person attach files to their messages. The LLM sees an image, which takes a model that reads images, and
    reads the text of a document: a PDF, an office document, an email, or any file of text, e.g. a CSV, SQL or Python
    file. With ``transcription``, it also reads what is said in a recording.

    Example::

        attachments:
          maxPerConversation: 50
    """

    maxPerConversation: Annotated[int, Field(ge=1, le=200)] | None = Field(50, title="Maxperconversation")
    """
    How many files the person may attach in one conversation.

    50 by default, at most 200. Example: 50.
    """


class Quality(Enum):
    """
    The quality of every image: low, medium, high, or auto.

    A higher quality takes longer, and costs more. Example: 'low'.
    """

    auto = "auto"
    low = "low"
    medium = "medium"
    high = "high"


class Size(Enum):
    """The size of every image: 1024x1024, 1536x1024 (landscape), 1024x1536 (portrait), or auto, the model's choice. Example: '1024x1024'."""

    auto = "auto"
    field_1024x1024 = "1024x1024"
    field_1536x1024 = "1536x1024"
    field_1024x1536 = "1024x1536"


class SAMLLMClientSpecConfigMediaImages(SAMModel):
    """
    The model, size and quality of the images that the LLM creates.

    Example::

        images:
          model: gpt-image-2
          size: 1024x1024
          quality: low
    """

    model: Annotated[str, Field(min_length=1, max_length=255)] | None = Field("gpt-image-2", title="Model")
    """
    The image model, one that the provider lists.

    Example: 'gpt-image-2'.
    """
    provider: Annotated[str, Field(min_length=1, max_length=255)] | None = Field(None, title="Provider")
    """
    The Provider that creates the images, one that speaks OpenAI's api.

    The LLMClient's own provider by default. Example: 'openai'.
    """
    quality: Quality | None = Field(Quality.low, title="Quality")
    """
    The quality of every image: low, medium, high, or auto.

    A higher quality takes longer, and costs more. Example: 'low'.
    """
    size: Size | None = Field(Size.field_1024x1024, title="Size")
    """The size of every image: 1024x1024, 1536x1024 (landscape), 1024x1536 (portrait), or auto, the model's choice. Example: '1024x1024'."""


class SAMLLMClientSpecConfigMediaSpeech(SAMModel):
    """
    The model and voice that read a text aloud.

    Example::

        speech:
          model: gpt-audio-mini
          voice: alloy
    """

    model: Annotated[str, Field(min_length=1, max_length=255)] | None = Field("gpt-audio-mini", title="Model")
    """
    A chat model that answers with audio, one that the provider lists.

    Example: 'gpt-audio-mini'.
    """
    provider: Annotated[str, Field(min_length=1, max_length=255)] | None = Field(None, title="Provider")
    """
    The Provider that reads the texts aloud, one that speaks OpenAI's api.

    The LLMClient's own provider by default. Example: 'openai'.
    """
    voice: Annotated[str, Field(min_length=1, max_length=255)] | None = Field("alloy", title="Voice")
    """
    The voice, one of the model's.

    Example: 'alloy'.
    """


class SAMLLMClientSpecConfigMediaTranscription(SAMModel):
    """
    The model that converts a person's speech to text.

    It adds a microphone to the chat. The person's recording is turned into text, which they can read and change
    before they send it.

    Example::

        transcription:
          model: gpt-transcribe
    """

    model: Annotated[str, Field(min_length=1, max_length=255)] | None = Field("gpt-transcribe", title="Model")
    """
    The transcription model, one that the provider lists.

    Example: 'gpt-transcribe'.
    """
    provider: Annotated[str, Field(min_length=1, max_length=255)] | None = Field(None, title="Provider")
    """
    The Provider that transcribes the recordings, one that speaks OpenAI's api.

    The LLMClient's own provider by default. Example: 'openai'.
    """


class SAMLLMClientSpecConfigMemory(SAMModel):
    """
    What an LLMClient remembers about a person between conversations.

    Example::

        memory:
          enabled: true
          maxMemories: 50
    """

    enabled: bool | None = Field(False, title="Enabled")
    """
    Lets the LLM remember facts that a visitor tells it, and read them in the visitor's later chat sessions.

    Smarter remembers a visitor only when the page that embeds the chat says that they agreed to it. False by default. Example: true.
    """
    maxMemories: Annotated[int, Field(ge=1, le=200)] | None = Field(50, title="Maxmemories")
    """
    How many of a visitor's facts, the newest, the LLM reads in each prompt.

    Older facts are deleted when a new one is saved. 50 by default, at most 200. Example: 20.
    """


class SAMLLMClientSpecConfigProfile(SAMModel):
    """
    What an LLMClient learns about each person's preferences, and for how long it keeps it.

    Example::

        profile:
          enabled: true
          retentionDays: 90
          rankedTools:
            - generate_image
    """

    enabled: bool | None = Field(False, title="Enabled")
    """
    Builds a profile of each visitor's tastes from their likes and dislikes, and uses it to choose what the LLMClient shows them next.

    Smarter profiles a visitor only when the page that embeds the chat says that they agreed to it. Needs spec.config.feedback's buttons or swipe. False by default. Example: true.
    """
    rankedTools: list[str] | None = Field(None, max_length=20, title="Rankedtools")
    """
    The names of tools whose parameters the profile ranks, in addition to the tools that only read, e.g. an MCP tool that creates an image.

    The LLM is told which values a visitor liked, and chooses for itself. Example: ['generate_image'].
    """
    retentionDays: Annotated[int, Field(ge=1, le=730)] | None = Field(90, title="Retentiondays")
    """
    How many days after a visitor's last visit Smarter keeps their profile. 90 by default, at most 730.

    Example: 30.
    """


class DefaultReasoningEffort(Enum):
    """
    How much a reasoning model reasons before it answers: none, minimal, low, medium, high or xhigh.

    When it is not set, the model reasons at its own default effort. Each model supports some of these values, and models that don't reason, e.g. gpt-4o, support none of them: an effort that the model doesn't support is left out, with a warning in the chat's sandbox mode. Some models use function tools only with none, e.g. gpt-6-luna, so the requests that offer the llmclient's tools use none, and the final answer uses this effort. A reasoning model ignores defaultTemperature at any effort but none. Example: high.
    """

    none = "none"
    minimal = "minimal"
    low = "low"
    medium = "medium"
    high = "high"
    xhigh = "xhigh"


class SAMLLMClientSpecConfigPrompt(SAMModel):
    """
    The model and system prompt of an LLMClient, the text of its chat, and where it is published.

    What the LLMClient is and does: its LLM provider, model and system prompt, the text of its chat
    (its name, welcome message, example prompts and placeholder), and where it is published.
    """

    allowedOrigins: list[str] | None = Field(None, title="Allowedorigins")
    """
    The origins of the web pages that may call this llmclient from a browser, with the @smarter.sh/ui-chat React component, in addition to those that the Smarter installation allows.

    An origin is a scheme, a host and an optional port, without a path or a wildcard. Example: ['https://www.example.com', 'http://localhost:5173'].
    """
    appAssistant: str | None = Field(None, title="Appassistant")
    """
    The name of the assistant, which the chat shows beside its answers.

    Example: 'Joe'.
    """
    appExamplePrompts: list[str] | None = Field(None, title="Appexampleprompts")
    """
    A few short prompts that the chat suggests at the start of a conversation, to show what the LLMClient can do.

    Example: ['How do I get a refund?', 'What is the return policy?'].
    """
    appFileAttachment: bool | None = Field(True, title="Appfileattachment")
    """
    Whether the LLMClient accepts file attachments, for clients that read this setting.

    Smarter Chat reads config.media.attachments instead. Defaults to true.
    """
    appInfoUrl: str | None = Field(None, title="Appinfourl")
    """The URL of a page about the LLMClient, for clients that show a link to one."""
    appName: str | None = Field(None, title="Appname")
    """
    The name of the application, which the chat shows.

    Example: 'Sales Support'.
    """
    appPlaceholder: str | None = Field(None, title="Appplaceholder")
    """
    The text that the message box shows while it is empty.

    Example: 'Ask me anything...'
    """
    appWelcomeMessage: str | None = Field(None, title="Appwelcomemessage")
    """
    The message with which the chat greets the person.

    Example: 'Hello! How can I help you with your order?'
    """
    customDomain: SAMLLMClientCustomDomain | None = None
    """The custom domain on which the LLMClient is published, e.g. example.com."""
    defaultMaxTokens: PositiveInt | None = Field(None, title="Defaultmaxtokens")
    """
    The largest number of tokens in each of the LLM's answers.

    The most that a model accepts is in its provider's documentation. Defaults to 2048.
    """
    defaultModel: str | None = Field(None, title="Defaultmodel")
    """
    The model that answers.

    Defaults to gpt-6-luna.
    """
    defaultReasoningEffort: DefaultReasoningEffort | None = Field(None, title="Defaultreasoningeffort")
    """
    How much a reasoning model reasons before it answers: none, minimal, low, medium, high or xhigh.

    When it is not set, the model reasons at its own default effort. Each model supports some of these values, and models that don't reason, e.g. gpt-4o, support none of them: an effort that the model doesn't support is left out, with a warning in the chat's sandbox mode. Some models use function tools only with none, e.g. gpt-6-luna, so the requests that offer the llmclient's tools use none, and the final answer uses this effort. A reasoning model ignores defaultTemperature at any effort but none. Example: high.
    """
    defaultSystemRole: Annotated[str, Field(max_length=32768)] | None = Field(None, title="Defaultsystemrole")
    """
    The system prompt: the instructions that tell the LLM who it is and how to answer.

    It is sent with every message, so its tokens count towards the cost of each one. At most 32768 characters. Defaults to:
    You are a helpful llmclient. When given the opportunity to utilize function calling, you should always do so. This will allow you to provide the best possible responses to the user. If you are unable to provide a response, you should prompt the user for more information. If you are still unable to provide a response, you should inform the user that you are unable to help them at this time.
    """
    defaultTemperature: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(None, title="Defaulttemperature")
    """
    How much the LLM's answers vary, from 0 to 1.

    Low values suit factual answers, and high values suit creative ones. Defaults to 1.0.
    """
    deployed: bool | None = Field(None, title="Deployed")
    """
    Whether the llmclient is deployed.

    Deployed means that the llmclient is available for use outside the Smarter Prompt Engineer Workbench, at its own url. true deploys it and false undeploys it, as smarter deploy and smarter undeploy do. Leave it out to keep the llmclient's deployed state as it is, e.g. when a deployed llmclient's manifest is applied again.
    """
    provider: str | None = Field(None, title="Provider")
    """The name of the Provider whose LLM answers, e.g. openai."""
    staffOnly: bool | None = Field(False, title="Staffonly")
    """
    Whether only the platform's own staff may see and use the llmclient: the staff users of the Smarter account that runs the platform, not the admins of other accounts.

    Defaults to False. A staff-only llmclient is in no other user's lists, workbench or apis, including at its deployed url, and only the platform's staff may apply one. Use it for an llmclient whose tools read what only staff may see, e.g. one with the smarter_operations MCPClient, of the MCPServer's staff-only tools.
    """
    subdomain: str | None = Field(None, title="Subdomain")
    """
    The first label of the hostname at which the LLMClient is published.

    Example: support, in https://support.3141-5926-5359.api.example.com.
    """


class AppBackgroundImageSize(Enum):
    """How the background image fills the conversation: 'cover' (the default) fills it and crops the image's edges, 'contain' shows the whole image, and 'auto' shows the image at its own size, repeated like tiles."""

    cover = "cover"
    contain = "contain"
    auto = "auto"


class SAMLLMClientStatus(SAMModel):
    """The owner of an LLMClient, whether it is deployed, and the URLs at which it answers."""

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the LLMClient's owner.

    Read only.
    """
    created: datetime = Field(..., title="Created")
    """
    When the resource was created.

    Read only.
    """
    customUrl: str | None = Field(..., title="Customurl")
    """
    The URL at which the LLMClient answers on its custom domain, if it has a verified one.

    Read only.
    """
    defaultHost: str = Field(..., title="Defaulthost")
    """
    The hostname of the LLMClient on the platform's own domain.

    Read only.
    """
    defaultUrl: str = Field(..., title="Defaulturl")
    """
    The URL at which the LLMClient answers on the platform's own domain once it is deployed.

    Read only.
    """
    dependencies: list[SAMDependency] | None = Field(None, title="Dependencies")
    """
    The resources that refer to this one.

    It can't be deleted until each of them is deleted, or no longer refers to it. Lists only the resources that you can read. Read only.
    """
    deployed: bool = Field(..., title="Deployed")
    """
    Whether the LLMClient is deployed.

    Read only.
    """
    dnsVerificationStatus: str = Field(..., title="Dnsverificationstatus")
    """
    Whether the DNS records of the LLMClient's hostname have been verified.

    Read only.
    """
    hostname: str = Field(..., title="Hostname")
    """
    The hostname in use: that of the custom domain or defaultHost when the LLMClient is deployed, and otherwise sandboxHost.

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
    sandboxHost: str = Field(..., title="Sandboxhost")
    """
    The hostname of the web console, where the LLMClient can be tested before it is deployed.

    Read only.
    """
    sandboxUrl: str = Field(..., title="Sandboxurl")
    """
    The URL of the LLMClient's test page in the web console.

    Read only.
    """
    url: str = Field(..., title="Url")
    """
    The URL in use: customUrl or defaultUrl when the LLMClient is deployed, and otherwise sandboxUrl.

    Read only.
    """
    urlChatConfig: str = Field(..., title="Urlchatconfig")
    """
    The URL of the API from which the chat reads its configuration.

    Read only.
    """
    urlChatapp: str = Field(..., title="Urlchatapp")
    """
    Deprecated.

    The URL of the LLMClient's chat page in the web console. Read only.
    """
    urlLLMClient: str = Field(..., title="Urlllmclient")
    """
    The URL of the API to which the chat sends prompts.

    Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the LLMClient's owner.

    Read only.
    """


class SAMLLMClientStylesButtons(SAMModel):
    """
    ``spec.config.styles.buttons``: the send and attach buttons, on the message input.

    The header's buttons take the header's text color, ``conversationHeader.color``, so that
    they contrast with the header, whose background is usually the opposite of the input's.

    chatscope's ``Button``, class ``.cs-button``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    color: str | None = Field(None, title="Color")
    """
    The color of the send and attach buttons' icons, on the message input.

    The header's buttons use conversationHeader.color, or this color if it is not set. chatscope's $button-color. Example: '#6ea9d7'.
    """


class SAMLLMClientStylesConversationHeader(SAMModel):
    """
    ``spec.config.styles.conversationHeader``: the bar at the top of the chat.

    It holds the logo, the LLMClient's name, its model, and the buttons. chatscope's
    ``ConversationHeader``, class ``.cs-conversation-header``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    backgroundColor: str | None = Field(None, title="Backgroundcolor")
    """
    The header's background color.

    chatscope's $conversation-header-bg-color. Example: '#1b1f3b'.
    """
    borderColor: str | None = Field(None, title="Bordercolor")
    """
    The color of the line under the header.

    chatscope's $conversation-header-border-bottom. Example: '#ff5733'.
    """
    color: str | None = Field(None, title="Color")
    """
    The color of the LLMClient's name, and of the header's buttons: new chat, show or hide the Console, sandbox or production, and Docs.

    Choose a color that contrasts with backgroundColor. chatscope's $conversation-header-user-name-color. Example: '#ffffff'.
    """
    infoColor: str | None = Field(None, title="Infocolor")
    """
    The color of the line under the name, which names the LLM provider and model.

    chatscope's $conversation-header-info-color. Example: '#c0c4e0'.
    """


class SAMLLMClientStylesMainContainer(SAMModel):
    """
    ``spec.config.styles.mainContainer``: the frame around the whole chat.

    chatscope's ``MainContainer``, class ``.cs-main-container``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    backgroundColor: str | None = Field(None, title="Backgroundcolor")
    """
    The color behind the whole chat.

    chatscope's $main-container-bg-color. Example: '#ffffff'.
    """
    borderColor: str | None = Field(None, title="Bordercolor")
    """
    The color of the line around the chat.

    chatscope's $main-container-border. Example: '#ff5733'.
    """
    color: str | None = Field(None, title="Color")
    """
    The default text color of the chat.

    chatscope's $main-container-color. Example: '#212121'.
    """


class SAMLLMClientStylesMessage(SAMModel):
    """
    ``spec.config.styles.incomingMessage`` and ``outgoingMessage``: the message bubbles.

    Incoming messages are the assistant's, on the left. Outgoing messages are the user's, on the
    right. chatscope's ``Message``, classes ``.cs-message--incoming`` and ``.cs-message--outgoing``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    backgroundColor: str | None = Field(None, title="Backgroundcolor")
    """
    The bubble's color.

    chatscope's $message-content-incoming-bg-color and $message-content-outgoing-bg-color. Example: '#c6e3fa'.
    """
    borderColor: str | None = Field(None, title="Bordercolor")
    """
    The color of a thin line around the bubble, which has none by default.

    Example: '#6ea9d7'.
    """
    color: str | None = Field(None, title="Color")
    """
    The color of the text in the bubble.

    chatscope's $message-content-incoming-color and $message-content-outgoing-color. Example: '#212121'.
    """
    linkColor: str | None = Field(None, title="Linkcolor")
    """
    The color of links in the bubble.

    Example: '#0b57d0'.
    """


class SAMLLMClientStylesMessageInput(SAMModel):
    """
    ``spec.config.styles.messageInput``: the box at the bottom, in which the user types.

    chatscope's ``MessageInput``, class ``.cs-message-input``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    backgroundColor: str | None = Field(None, title="Backgroundcolor")
    """
    The color of the strip around the box.

    chatscope's $message-input-bg-color. Example: '#ffffff'.
    """
    borderColor: str | None = Field(None, title="Bordercolor")
    """
    The color of the line above the box.

    chatscope's $chat-container-message-input-border-top. Example: '#d1dbe3'.
    """
    color: str | None = Field(None, title="Color")
    """
    The color of the text that the user types.

    chatscope's $message-input-content-editor-color. Example: '#212121'.
    """
    editorBackgroundColor: str | None = Field(None, title="Editorbackgroundcolor")
    """
    The color of the box itself.

    chatscope's $message-input-content-editor-wrapper-bg-color. Example: '#c6e3fa'.
    """
    placeholderColor: str | None = Field(None, title="Placeholdercolor")
    """
    The color of the placeholder, the hint in the empty box (spec.config.prompt.appPlaceholder).

    chatscope's $message-input-placeholder-color. Example: '#9e9e9e'.
    """


class SAMLLMClientStylesMessageList(SAMModel):
    """
    ``spec.config.styles.messageList``: the scrolling area that holds the conversation.

    It is painted over ``appBackgroundImageUrl``, so a semi-transparent ``backgroundColor`` tints the
    image. chatscope's ``MessageList``, class ``.cs-message-list``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    backgroundColor: str | None = Field(None, title="Backgroundcolor")
    """
    The color of the conversation's background.

    Over a background image, use a semi-transparent color, such as 'rgba(255, 255, 255, 0.6)', which tints the image. chatscope's $message-list-bg-color. Example: '#f6fbff'.
    """
    color: str | None = Field(None, title="Color")
    """
    The color of text in the conversation outside of the messages, such as the typing indicator's.

    chatscope's $message-list-color. Example: '#212121'.
    """


class SAMLLMClientStylesTypingIndicator(SAMModel):
    """
    ``spec.config.styles.typingIndicator``: "Assistant is typing", and its dots, while the LLM answers.

    chatscope's ``TypingIndicator``, class ``.cs-typing-indicator``.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    color: str | None = Field(None, title="Color")
    """
    The color of the text and of the animated dots.

    chatscope's $typing-indicator-text-color and $typing-indicator-dot-bg-color. Example: '#6ea9d7'.
    """


class SAMLLMClientSpecConfigActions(SAMModel):
    """
    The actions that the LLM may take on its own: sending an email, or posting to Slack.

    Example::

        actions:
          email:
            to:
              - registrar@example.com
            subjectPrefix: "[Stackademy]"
          slack:
            channel: registrar
          maxPerConversation: 3
    """

    email: SAMLLMClientSpecConfigActionsEmail | None = None
    """Lets the LLM send an email, whose subject and text it writes, to the addresses that the manifest gives, through the platform's email service."""
    maxPerConversation: Annotated[int, Field(ge=1, le=20)] | None = Field(3, title="Maxperconversation")
    """
    How many actions the LLM may take in one conversation, of every kind together.

    A call past it is refused. 3 by default, at most 20. Example: 1.
    """
    slack: SAMLLMClientSpecConfigActionsSlack | None = None
    """Lets the LLM post a message, whose text it writes, to the Slack channel that the manifest gives, one of those that the platform's operator allows."""


class SAMLLMClientSpecConfigAgents(SAMModel):
    """
    The LLMClients that this one can call as tools, and how often.

    Example::

        agents:
          llmClients:
            - name: stackademy_registrar
          maxPerConversation: 3
    """

    llmClients: list[SAMLLMClientSpecConfigAgentsLLMClient] = Field(
        ..., max_length=10, min_length=1, title="Llmclients"
    )
    """
    The LLMClients that the LLM may ask, each as a tool, at most 10.

    Each answers with its own tools, guardrails and budgets, and is charged for its answer.
    """
    maxPerConversation: Annotated[int, Field(ge=1, le=20)] | None = Field(3, title="Maxperconversation")
    """
    How many questions the LLM may ask the LLMClients in one conversation, all of them together.

    A question past it is refused. 3 by default, at most 20. Example: 5.
    """


class SAMLLMClientSpecConfigExperiment(SAMModel):
    """
    An A/B test, which compares variants of the LLMClient's prompt settings.

    Example::

        experiment:
          name: luna_vs_sol
          mode: split
          variants:
            - name: b
              weight: 50
              prompt:
                defaultModel: gpt-6-sol
                defaultTemperature: 0.3
    """

    mode: Mode1 = Field(..., title="Mode")
    """'sideBySide': a share of the person's messages get two answers, the control's and a variant's, unnamed and in random order, and the person picks the better one.

    'split': each new chat session is answered by the control or one variant, chosen by the variants' weights, and keeps it.
    """
    name: Annotated[str, Field(max_length=50)] = Field(..., title="Name")
    """
    The experiment's name.

    A new name starts a new experiment, whose results are counted from the start, and the old experiment's results stay readable. Example: luna_vs_sol.
    """
    sideBySide: SAMLLMClientSpecConfigExperimentSideBySide | None = None
    """How many messages are answered twice. Only with a side-by-side experiment."""
    variants: list[SAMLLMClientSpecConfigExperimentVariant] = Field(..., min_length=1, title="Variants")
    """
    The variants that the control is compared with.

    Side by side, each sampled message compares the control with one of them, chosen at random.
    """


class SAMLLMClientSpecConfigMedia(SAMModel):
    """
    The images, speech, transcription and attachments of a chat.

    Example::

        media:
          images:
            size: 1024x1024
            quality: low
          speech:
            voice: alloy
          transcription: {}
          attachments: {}
          maxPerConversation: 3
    """

    attachments: SAMLLMClientSpecConfigMediaAttachments | None = None
    """Lets the person attach files to their messages: images, which the LLM sees, and documents and recordings, whose text it reads."""
    images: SAMLLMClientSpecConfigMediaImages | None = None
    """Lets the LLM create an image, or edit an image that the person uploaded or that it created, from a description that it writes."""
    maxPerConversation: Annotated[int, Field(ge=1, le=20)] | None = Field(3, title="Maxperconversation")
    """
    How many images and recordings the LLM may make in one conversation, of every kind together.

    A call past it is refused. Transcriptions and attachments don't count. 3 by default, at most 20. Example: 5.
    """
    speech: SAMLLMClientSpecConfigMediaSpeech | None = None
    """Lets the LLM read a text that it writes aloud, as a recording that the chat plays."""
    transcription: SAMLLMClientSpecConfigMediaTranscription | None = None
    """Adds a microphone to the chat, whose recording becomes the text of the person's message."""


class SAMLLMClientSpecConfigStyles(SAMModel):
    """
    The colors, fonts and spacing of an LLMClient's chat.

    The look of Smarter Chat for this LLMClient. Every setting is optional. See the module's docstring.
    """

    model_config = ConfigDict(
        extra="forbid",
    )
    appBackgroundImageSize: AppBackgroundImageSize | None = Field(None, title="Appbackgroundimagesize")
    """How the background image fills the conversation: 'cover' (the default) fills it and crops the image's edges, 'contain' shows the whole image, and 'auto' shows the image at its own size, repeated like tiles."""
    appBackgroundImageUrl: str | None = Field(None, title="Appbackgroundimageurl")
    """
    The url of an image that is displayed behind the conversation.

    Choose a quiet image, so that the messages stay readable, or tint it with a semi-transparent messageList.backgroundColor. Example: 'https://cdn.example.com/images/background.png'.
    """
    appLogoUrl: str | None = Field(None, title="Applogourl")
    """
    The url of the LLMClient's logo, a square image that is displayed in a circle at the left of the chat's header, and on the LLMClient's card in the web console.

    chatscope's Avatar. Example: 'https://cdn.example.com/images/logo.png'.
    """
    assistantAvatarUrl: str | None = Field(None, title="Assistantavatarurl")
    """
    The url of a small square picture, displayed in a circle beside each of the assistant's messages.

    chatscope's Message Avatar. Example: 'https://cdn.example.com/images/assistant.png'.
    """
    borderRadius: str | None = Field(None, title="Borderradius")
    """How round the corners of the message bubbles and of the message input box are.

    '0' is square. chatscope's $default-border-radius. Example: '0.7em' (the default) or '18px'.
    """
    buttons: SAMLLMClientStylesButtons | None = None
    """The chat's buttons."""
    conversationHeader: SAMLLMClientStylesConversationHeader | None = None
    """The bar at the top of the chat."""
    fontFamily: str | None = Field(None, title="Fontfamily")
    """
    The chat's fonts, the first that the visitor's browser has, in order.

    chatscope's $default-font-family. Example: '"Fredoka", system-ui, sans-serif'.
    """
    fontSize: str | None = Field(None, title="Fontsize")
    """
    The size of the chat's text, of which every other size is a proportion.

    chatscope's $main-container-font-size. Example: '16px' or '1.1rem'.
    """
    googleFont: str | None = Field(None, title="Googlefont")
    """
    The name of a font from https://fonts.google.com, which the chat downloads.

    When fontFamily is not set, the chat uses this font. Example: 'Fredoka'.
    """
    incomingMessage: SAMLLMClientStylesMessage | None = None
    """The assistant's message bubbles, on the left."""
    mainContainer: SAMLLMClientStylesMainContainer | None = None
    """The frame around the whole chat."""
    messageInput: SAMLLMClientStylesMessageInput | None = None
    """The box in which the user types."""
    messageList: SAMLLMClientStylesMessageList | None = None
    """The area that holds the conversation."""
    outgoingMessage: SAMLLMClientStylesMessage | None = None
    """The user's message bubbles, on the right."""
    typingIndicator: SAMLLMClientStylesTypingIndicator | None = None
    """The indicator that the assistant is answering."""
    userAvatarUrl: str | None = Field(None, title="Useravatarurl")
    """
    The url of a small square picture, displayed in a circle beside each of the user's messages.

    chatscope's Message Avatar. Example: 'https://cdn.example.com/images/user.png'.
    """


class SAMLLMClientSpecConfig(SAMModel):
    """
    The settings of an LLMClient.

    ``prompt``, which is required, configures the LLMClient. The rest is optional: ``styles`` is the look of its chat,
    ``authentication`` how it recognizes the users of the application that embeds it, and ``feedback`` how people say
    whether they like its answers, ``interview`` the survey or quiz that starts each chat, ``experiment`` an A/B
    test of its prompt settings, and ``profile`` the profiles of its visitors' tastes, learned from their likes.

    Manifests written before the split have their settings directly in ``spec.config``. Apply
    rejects them, with an error that says where each setting belongs now. See
    :meth:`smarter.apps.frontoffice.llmclient.manifest.brokers.llmclient.SAMLLMClientBroker.raise_for_unknown_keys`.
    """

    actions: SAMLLMClientSpecConfigActions | None = None
    """
    Things that the LLM may do outside the chat, through the channels that the platform's operator set up, e.g. send an email to the addresses that the manifest gives.

    The LLM writes only what each one says. Without it, the LLM takes no actions.
    """
    agents: SAMLLMClientSpecConfigAgents | None = None
    """
    Other LLMClients that the LLM may ask a question, each as a tool, e.g. a department's assistant.

    Each answers as its owner, with its own tools, guardrails and budgets, and is charged for its answer. Without it, the LLM asks no other LLMClient.
    """
    approval: SAMLLMClientSpecConfigApproval | None = None
    """
    Tool calls that an approver of the account must allow before they run, and who the approvers are.

    The prompt waits for the decision, and finishes when it comes. Without it, the account's admins approve the calls that the tools' own resources require them to.
    """
    authentication: SAMLLMClientSpecConfigAuthentication | None = None
    """
    How the deployed LLMClient recognizes the users of the application that embeds its chat, so that each has chat sessions of their own.

    Without it, every chat session is anonymous.
    """
    compaction: SAMLLMClientSpecConfigCompaction | None = None
    """
    How a long conversation is kept within what the LLM may read: the results of old tool calls are cleared, then the older turns are summarized, and the requests send the summary in their place, with the latest turns word for word.

    Without it, compaction is on, with its defaults and the platform's budget of tokens.
    """
    experiment: SAMLLMClientSpecConfigExperiment | None = None
    """
    An A/B test of the LLMClient: its prompt settings, the control, against variants that change some of them, side by side or split between chat sessions.

    Smarter reports which people liked better, and never applies the winner itself.
    """
    feedback: SAMLLMClientSpecConfigFeedback | None = None
    """
    How the people who chat with the LLMClient say whether they like an answer.

    Without it, the chat doesn't ask.
    """
    interview: str | None = Field(None, title="Interview")
    """
    The name of an Interview, a survey or a quiz, that the chat holds with each person before it chats freely.

    Smarter asks its steps, and the LLM chats once it is over.
    """
    media: SAMLLMClientSpecConfigMedia | None = None
    """
    Images, speech, transcription and attachments: lets the LLM create or edit an image and read a text aloud, and adds a microphone and file attachments to the chat.

    The manifest chooses each one's settings. Without it, the LLM makes no media, and the chat takes no recordings or files.
    """
    memory: SAMLLMClientSpecConfigMemory | None = None
    """
    Facts that a visitor tells the LLMClient, which it remembers in their later chat sessions.

    Only visitors whose page says that they agreed to it are remembered. Without it, Smarter remembers nothing between chat sessions.
    """
    profile: SAMLLMClientSpecConfigProfile | None = None
    """
    A profile of each visitor's tastes, learned from their likes and dislikes, that the LLMClient uses to choose what it shows them next.

    Only visitors whose page says that they agreed to it are profiled. Without it, Smarter keeps no profiles.
    """
    prompt: SAMLLMClientSpecConfigPrompt
    """The LLMClient's LLM provider, model and system prompt, the text of its chat, and where it is published."""
    styles: SAMLLMClientSpecConfigStyles | None = None
    """
    The look of the LLMClient's chat, in the Smarter workbench and on every page that embeds it: its logo, background image, fonts and colors.

    See https://docs.smarter.sh/smarter-resources/llmclient/styles.html
    """


class SAMLLMClientSpec(SAMModel):
    """The ``spec`` of an LLMClient manifest: its settings, and the tools and guardrails that it uses."""

    apiKey: str | None = Field(None, title="Apikey")
    """
    The name of the API key that this llmclient uses for authentication.

    Example: 'my_api_key'. API keys are only necessary for llmclients that are not public facing. This is the name of the API key that is used to authenticate the llmclient with the Smarter API. API keys are issued by an administrator of the Smarter installation and are used to authenticate the llmclient with the Smarter API.
    """
    config: SAMLLMClientSpecConfig
    """The LLMClient's prompt, look, authentication and optional features."""
    extensions: list[str] | None = Field(None, title="Extensions")
    """
    The slugs of the Extensions whose tools the LLMClient offers the LLM.

    Example: ['weather', 'calculator']. Extensions are Python packages that a platform administrator installs; each must be installed, enabled and available to your account. See https://docs.smarter.sh/ for more information.
    """
    guardrails: list[str] | None = Field(None, title="Guardrails")
    """
    The names of the Guardrails that protect the LLMClient's prompts.

    Example: ['pii_redaction_input', 'prompt_injection_keyword_input']. Each must be a Guardrail that you own, or that is shared with you, such as Smarter's built-in guardrails. Input guardrails run on the user's message before it is sent to the LLM, and output guardrails on the LLM's reply before it is returned to the user, in order of their priority. Experimental.
    """
    mcpClients: list[str] | None = Field(None, title="Mcpclients")
    """
    The names of the MCPClients whose MCP servers' tools the LLMClient offers the LLM.

    Example: ['deepwiki']. Each must be an MCPClient that you own, or that is shared with you. Experimental.
    """
    plugins: list[str] | None = Field(None, title="Plugins")
    """
    The names of existing plugins (Plugin, ApiPlugin, SqlPlugin, WebsearchPlugin, ImageSearchPlugin, SkillPlugin) whose tools the LLMClient offers the LLM.

    Example: ['image_search']. Each must be a plugin that you own, or that is shared with you. Plugins are a proprietary extensibility model for tool calling and are not the same as OpenAI plugins. See https://docs.smarter.sh/smarter-resources/smarter-llmtool.html for more information.
    """
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """
    vectorsearches: list[str] | None = Field(None, title="Vectorsearches")
    """
    The names of the Vectorsearches that the LLMClient offers the LLM, each as a tool that searches the documents of its Vectorstore.

    Example: ['stackademy_handbook']. Each must be a Vectorsearch that you own, or that is shared with you. The LLM calls one with a search query of its own, and answers from the passages that it returns.
    """


class SAMLLMClient(SAMModel):
    """The manifest of an LLMClient: an AI application, made of an LLM, its instructions and its tools."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of LLMClient.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-llmclient.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMLLMClientMetadata
    """The name, description, version, tags and annotations of the LLMClient."""
    spec: SAMLLMClientSpec
    """The settings of the LLMClient."""
    status: SAMLLMClientStatus | None = None
    """
    What Smarter reports about the LLMClient.

    Read only: it is ignored when a manifest is applied.
    """
