"""
ImageSearchPlugin: A tool that searches the web for images, and gives the LLM their urls to show in the chat.

See `ImageSearchPlugin <https://docs.smarter.sh/smarter-resources/llmtool/plugin/image-search.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import ConfigDict, Field, PositiveInt

from smarter.models.sam.base import SAMModel


class ImageSearchFilters(SAMModel):
    """
    The rules by which Smarter discards images from the search results.

    Smarter applies these to the Brave Image Search API's results.
    """

    allowedDomains: list[str] | None = Field(None, title="Alloweddomains")
    """If not empty, only images from web pages on these domains, and their subdomains."""
    blockedDomains: list[str] | None = Field(None, title="Blockeddomains")
    """Never images on these domains, nor from web pages on them, including their subdomains."""
    fileType: str | None = Field(None, title="Filetype")
    """
    Only images of these file types, separated by '|', e.g. jpg|png.

    Any of: ['jpg', 'png', 'gif', 'svg', 'webp', 'avif', 'bmp', 'ico']
    """
    minHeight: Annotated[int, Field(ge=1, le=10000)] | None = Field(None, title="Minheight")
    """
    Only images at least this many pixels high.

    Images whose height Brave does not report are skipped.
    """
    minWidth: Annotated[int, Field(ge=1, le=10000)] | None = Field(None, title="Minwidth")
    """Only images at least this many pixels wide. Images whose width Brave does not report are skipped."""


class Safesearch(Enum):
    """
    Adult content filtering.

    One of: ['off', 'strict']
    """

    off = "off"
    strict = "strict"


class ImageSearchParams(SAMModel):
    """
    The parameters of each request to the Brave Image Search API.

    These map 1:1 to the query parameters of the Brave Image Search API, except for ``q``, the
    query itself, which the LLM supplies. See ``imageSearchData.queryTerms``.
    """

    count: Annotated[int, Field(ge=1, le=20)] | None = Field(10, title="Count")
    """The largest number of images that one search returns, from 1 to 20."""
    country: str | None = Field(None, title="Country")
    """The two-letter code of the country whose results are preferred, e.g. us, or all for worldwide results."""
    safesearch: Safesearch | None = Field(Safesearch.strict, title="Safesearch")
    """
    Adult content filtering.

    One of: ['off', 'strict']
    """
    searchLang: str | None = Field(None, title="Searchlang")
    """Prefer images from content in this language, e.g. en or pt-br."""
    spellcheck: bool | None = Field(True, title="Spellcheck")
    """Whether Brave may correct the spelling of the query."""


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


class Sharing(Enum):
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """

    private = "private"
    shared = "shared"


class SAMPluginCommonMetadata(SAMModel):
    """
    The ``metadata`` of a plugin.

    An LLMClient lists the plugin by ``name`` in its ``spec.plugins``.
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
    pluginClass: str = Field(..., title="Pluginclass")
    """
    The class of the plugin.

    One of: ['static', 'api', 'skill', 'sql', 'websearch', 'imagesearch', 'filelibrary'].
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    Labels for categorizing and finding resources.

    Example: ['support', 'english'].
    """
    version: str | None = Field(..., title="Version")
    """The author's own version of the manifest, as a semantic version, e.g. 0.1.0."""


class SAMPluginCommonSpecPrompt(SAMModel):
    """The LLM, and the settings, with which a prompt that uses the plugin is answered."""

    maxTokens: PositiveInt | None = Field(2048, title="Maxtokens")
    """
    The largest number of tokens in the LLM's answer.

    Defaults to 2048.
    """
    model: str | None = Field("gpt-6-luna", title="Model")
    """
    The model that answers the prompt.

    Defaults to gpt-6-luna. One of: ['chat-latest', 'gpt-4.1', 'gpt-4.1-2025-04-14', 'gpt-4.1-mini', 'gpt-4.1-mini-2025-04-14', 'gpt-4o', 'gpt-4o-2024-08-06', 'gpt-4o-2024-11-20', 'gpt-4o-mini', 'gpt-4o-mini-2024-07-18', 'gpt-5-search-api', 'gpt-5-search-api-2025-10-14', 'gpt-5.2', 'gpt-5.2-2025-12-11', 'gpt-5.4', 'gpt-5.4-2026-03-05', 'gpt-5.4-mini', 'gpt-5.4-mini-2026-03-17', 'gpt-5.5', 'gpt-5.5-2026-04-23', 'gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra', 'gpt-6-luna', 'gpt-6-sol', 'gpt-6.1-sol'].
    """
    provider: str | None = Field("openai", title="Provider")
    """
    The name of the Provider whose LLM answers the prompt, e.g. openai.

    Defaults to openai.
    """
    systemRole: Annotated[str, Field(max_length=32768)] = Field(..., title="Systemrole")
    """
    The instructions that tell the LLM how to use the data that the plugin returns.

    Specific instructions give better answers. At most 32768 characters.
    """
    temperature: Annotated[float, Field(ge=0.0, le=1.0)] | None = Field(1.0, title="Temperature")
    """How much the LLM's answers vary, from 0, the most predictable, to 1, the most creative. Defaults to 1.0."""


class SAMPluginCommonSpecSelector(SAMModel):
    """When a plugin's tool is offered to the LLM: always, or only for prompts that contain a search term."""

    directive: str = Field(..., title="Directive")
    """
    When the plugin's tool is offered to the LLM.

    One of: ['search_terms', 'always'].
    """
    searchTerms: list[str] | None = Field(None, title="Searchterms")
    """
    The words that offer the tool to the LLM when one of them is in the prompt.

    Only with the directive search_terms. Terms of one or two words work best, in a list of a few dozen at most.
    """


class SAMPluginCommonStatus(SAMModel):
    """The owner of a plugin, as ``smarter describe`` reports it."""

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Plugin's owner.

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
    The username of the Plugin's owner.

    Read only.
    """


class ImageSearchData(SAMModel):
    """The API key, parameters, filters and cache lifetime of an ImageSearchPlugin's searches."""

    apiKey: str | None = Field("brave_search_api_key", title="Apikey")
    """
    The name of the Smarter Secret that contains a Brave Search API key.

    The api key itself is never included in the manifest.
    """
    cacheTtl: Annotated[int, Field(ge=0, le=604800)] | None = Field(604800, title="Cachettl")
    """
    The number of seconds for which search results are cached.

    0 disables the cache.
    """
    filters: ImageSearchFilters | None = None
    """The rules by which Smarter discards images from the search results."""
    llmSearchParams: bool | None = Field(False, title="Llmsearchparams")
    """
    Whether the LLM may set every Brave Image Search API parameter in each tool call: count (up to 20), country, search_lang, safesearch and spellcheck.

    searchParams are then the defaults. If false, the LLM may only lower the count.
    """
    queryTerms: Annotated[str, Field(max_length=400)] | None = Field(None, title="Queryterms")
    """
    Optional search terms appended to every query that the LLM sends, e.g. 'black and white photograph'.

    The LLM always supplies the query itself, e.g. 'formula 1 race cars', so that Brave searches for 'formula 1 race cars black and white photograph'.
    """
    searchParams: ImageSearchParams | None = None
    """The parameters of each request to the Brave Image Search API."""
    timeout: Annotated[int, Field(ge=1, le=60)] | None = Field(10, title="Timeout")
    """The number of seconds to wait for each web request, from 1 to 60."""
    validateUrls: bool | None = Field(True, title="Validateurls")
    """
    Only return image urls that respond to a request with HTTP 200, and not with a web page.

    Urls are always https.
    """


class SAMImageSearchPluginSpec(SAMModel):
    """The ``spec`` of an ImageSearchPlugin manifest: the plugin fields, and the settings of the image search."""

    imageSearchData: ImageSearchData | None = None
    """The API key, parameters, filters and cache lifetime of the image search."""
    prompt: SAMPluginCommonSpecPrompt
    selector: SAMPluginCommonSpecSelector
    """When the plugin's tool is offered to the LLM."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMImageSearchPlugin(SAMModel):
    """The manifest of an ImageSearchPlugin: a tool that searches the web for images."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of ImageSearchPlugin.",
                "url": "https://docs.smarter.sh/smarter-resources/llmtool/plugin/image-search.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMPluginCommonMetadata
    """The name, description, version, tags and annotations of the Plugin."""
    spec: SAMImageSearchPluginSpec
    """The settings of the ImageSearchPlugin."""
    status: SAMPluginCommonStatus | None = None
    """
    What Smarter reports about the Plugin.

    Read only: it is ignored when a manifest is applied.
    """
