"""
FileLibraryPlugin: A tool that finds files, such as images, slides or documents, and shows or links them in the chat.

See `FileLibraryPlugin <https://docs.smarter.sh/smarter-resources/llmtool/plugin/file-library.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import ConfigDict, Field, PositiveInt

from smarter.models.sam.base import SAMModel


class FileLibraryCloudFront(SAMModel):
    """The CloudFront distribution that serves the files of an S3 bucket, and the key that signs their URLs."""

    domain: str = Field(..., title="Domain")
    """The domain name of the distribution, e.g. files.example.com."""
    keyPairId: str = Field(..., title="Keypairid")
    """The id of the public key, in the distribution's key group, that verifies the urls that Smarter signs, e.g. K2JCJMDEHXQW5F."""
    privateKey: str = Field(..., title="Privatekey")
    """
    The name of the Smarter Secret that holds the matching RSA private key, in PEM format.

    The key itself is never included in the manifest.
    """


class Selection(Enum):
    """
    How to choose among the files that match.

    One of: ['random', 'newest', 'oldest', 'mostShown', 'leastShown', 'recentlyOpened', 'mostOpened']
    """

    random = "random"
    newest = "newest"
    oldest = "oldest"
    mostShown = "mostShown"
    leastShown = "leastShown"
    recentlyOpened = "recentlyOpened"
    mostOpened = "mostOpened"


class FileLibraryDropboxSource(SAMModel):
    """A folder of a Dropbox, which Smarter reads through the operator's Dropbox app."""

    clientId: str = Field(..., title="Clientid")
    """The client id of your OAuth app at the provider."""
    clientSecret: str = Field(..., title="Clientsecret")
    """
    The name of the Smarter Secret that holds your OAuth app's client secret.

    The secret itself is never included in the manifest.
    """
    folder: str | None = Field("", title="Folder")
    """The folder, with its subfolders, e.g. /Course/Slides, or empty for the whole Dropbox, or the whole app folder of an app with App folder access."""


class Access(Enum):
    """
    What the plugin does: read finds files and links to them, write saves a file or replaces it, and delete deletes one.

    Use a plugin for each that the app needs.
    """

    read = "read"
    write = "write"
    delete = "delete"


class FileLibraryFileStoreSource(SAMModel):
    """A FileStore, which holds the files that an application makes."""

    access: Access | None = Field(Access.read, title="Access")
    """
    What the plugin does: read finds files and links to them, write saves a file or replaces it, and delete deletes one.

    Use a plugin for each that the app needs.
    """
    name: Annotated[str, Field(min_length=1, max_length=255)] = Field(..., title="Name")
    """The name of your FileStore, which holds the app's own files."""


class FileLibraryFilters(SAMModel):
    """The files of the source that the plugin may show, by extension and content type."""

    contentTypes: list[str] | None = Field(None, title="Contenttypes")
    """Only files of these content types, which their extensions decide, e.g. [application/pdf, image/*]."""
    extensions: list[str] | None = Field(None, title="Extensions")
    """The extensions of the files that the plugin may show, e.g. [pdf, png]."""


class FileLibraryGoogleDriveSource(SAMModel):
    """
    A folder of a Google Drive.

    Smarter reads the folder as a Google Cloud service account, which the operator shares the folder with.
    """

    folderId: str = Field(..., title="Folderid")
    """The id of the folder, with its subfolders: the last part of its url, after folders/."""
    serviceAccountKey: str = Field(..., title="Serviceaccountkey")
    """
    The name of the Smarter Secret that holds the service account's JSON key.

    The key itself is never included in the manifest.
    """


class FileLibraryOneDriveSource(SAMModel):
    """
    A folder of a OneDrive or SharePoint drive, which Smarter reads through the operator's Microsoft app.

    The folder is a path, ``folder``, or a drive item's id, ``itemId``, in the authorizing person's own OneDrive, or in
    the drive ``driveId``, e.g. a SharePoint document library.
    """

    clientId: str = Field(..., title="Clientid")
    """The client id of your OAuth app at the provider."""
    clientSecret: str = Field(..., title="Clientsecret")
    """
    The name of the Smarter Secret that holds your OAuth app's client secret.

    The secret itself is never included in the manifest.
    """
    driveId: str | None = Field(None, title="Driveid")
    """
    Optional, the id of the drive, e.g. a SharePoint document library.

    By default, the OneDrive of the person who authorizes the plugin.
    """
    folder: str | None = Field("", title="Folder")
    """The folder's path in the drive, with its subfolders, e.g. /Course/Slides, or empty for the whole drive."""
    itemId: str | None = Field(None, title="Itemid")
    """The drive item id of the folder, which can be given in place of its path."""
    tenant: str | None = Field("common", title="Tenant")
    """The Microsoft Entra tenant that signs people in: common (the default), organizations, consumers, or your directory's id or domain for an app of one organization."""


class FileLibraryPlatformSource(SAMModel):
    """A folder of the S3 bucket that belongs to the Smarter platform."""

    prefix: str = Field(..., title="Prefix")
    """
    The folder of the platform's own bucket.

    It must be under stackademy/, e.g. stackademy/syllabi/.
    """


class FileLibraryS3Source(SAMModel):
    """An S3 bucket in the operator's own AWS account, which Smarter reads through an IAM role."""

    bucket: str = Field(..., title="Bucket")
    """The name of the bucket."""
    cloudfront: FileLibraryCloudFront | None = None
    """Optional, a CloudFront distribution in front of the bucket, which serves the files instead."""
    prefix: str | None = Field("", title="Prefix")
    """Only files under this folder, e.g. slides/, or empty for the whole bucket."""
    region: str = Field(..., title="Region")
    """The AWS region of the bucket, e.g. us-east-1."""
    roleArn: str = Field(..., title="Rolearn")
    """
    The ARN of the IAM role in your account that Smarter assumes to read the bucket.

    Its trust policy requires the externalId in the plugin's status.
    """


class FileLibrarySource(SAMModel):
    """
    The location of a FileLibraryPlugin's files.

    Where the files are: an S3 bucket of the operator's, a folder of the platform's own bucket, a folder of a cloud
    drive, or an app's own FileStore. Exactly one.
    """

    dropbox: FileLibraryDropboxSource | None = None
    """A folder of a Dropbox, read through your Dropbox app."""
    fileStore: FileLibraryFileStoreSource | None = None
    """A FileStore, which holds the files that an application makes."""
    googleDrive: FileLibraryGoogleDriveSource | None = None
    """A folder of a Google Drive, shared with a Google Cloud service account."""
    oneDrive: FileLibraryOneDriveSource | None = None
    """A folder of a OneDrive or SharePoint drive, read through your app in Microsoft Entra ID."""
    platform: FileLibraryPlatformSource | None = None
    """A folder under stackademy/ of the platform's own bucket, read with the platform's own credentials."""
    s3: FileLibraryS3Source | None = None
    """An S3 bucket in your AWS account, read through an IAM role."""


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


class SAMFileLibraryPluginStatus(SAMModel):
    """
    The owner of a FileLibraryPlugin, and what its source needs in order to grant Smarter access.

    Adds what the operator needs to give Smarter access to the files (ADR-040). For a bucket, what the operator's IAM
    role needs to trust Smarter: the platform's AWS account, and the external id that Smarter must present. For a cloud
    drive that signs in with OAuth, e.g. Dropbox or OneDrive, whether the plugin is authorized, the url that authorizes
    it, and the redirect url to register with the OAuth app. For Google Drive, the service account's email address,
    with which to share the folder.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the Plugin's owner.

    Read only.
    """
    authorizeUrl: str | None = Field(None, title="Authorizeurl")
    """For a cloud drive that signs in with OAuth, the url that authorizes this plugin: open it while signed in to Smarter, and sign in to the drive. Read only."""
    authorized: bool | None = Field(None, title="Authorized")
    """
    For a cloud drive that signs in with OAuth, whether a person authorized this plugin to read the drive, and Smarter holds its refresh token.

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
    externalId: str | None = Field(None, title="Externalid")
    """
    The external id that Smarter generated for this FileLibraryPlugin.

    Your IAM role's trust policy requires it, as the condition sts:ExternalId, so that no other Smarter user can read your bucket through the role. Read only.
    """
    modified: datetime = Field(..., title="Modified")
    """
    When the resource was last changed.

    Read only.
    """
    platformAccountId: str | None = Field(None, title="Platformaccountid")
    """
    The AWS account of this Smarter platform, which your IAM role's trust policy names as the account that may assume it.

    Read only.
    """
    recordLocator: str = Field(..., title="Recordlocator")
    """
    The resource's unique identifier in Smarter's reports and logs.

    Read only.
    """
    redirectUrl: str | None = Field(None, title="Redirecturl")
    """
    For a cloud drive that signs in with OAuth, this platform's redirect url, which the OAuth app must list.

    Read only.
    """
    serviceAccountEmail: str | None = Field(None, title="Serviceaccountemail")
    """
    For Google Drive, the email address of the service account whose key the manifest names.

    Share the folder with it, as a Viewer. Read only.
    """
    username: str = Field(..., title="Username")
    """
    The username of the Plugin's owner.

    Read only.
    """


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


class FileLibraryData(SAMModel):
    """The files of a FileLibraryPlugin, and how the plugin searches and shows them."""

    cacheTtl: Annotated[int, Field(ge=0, le=86400)] | None = Field(3600, title="Cachettl")
    """
    The number of seconds for which the list of files is cached, at most 86400.

    With 0, the files are listed on every call.
    """
    filters: FileLibraryFilters | None = None
    """The rules that decide which files of the source the plugin may show."""
    limit: Annotated[int, Field(ge=1, le=20)] | None = Field(5, title="Limit")
    """The most files that one tool call returns, 1 to 20."""
    selection: Selection | None = Field(Selection.random, title="Selection")
    """
    How to choose among the files that match.

    One of: ['random', 'newest', 'oldest', 'mostShown', 'leastShown', 'recentlyOpened', 'mostOpened']
    """
    source: FileLibrarySource
    """The location of the files."""


class SAMFileLibraryPluginSpec(SAMModel):
    """The ``spec`` of a FileLibraryPlugin manifest: the plugin fields, and the files that the tool can find."""

    fileLibraryData: FileLibraryData
    """The location of the files, and how the plugin searches and shows them."""
    prompt: SAMPluginCommonSpecPrompt
    selector: SAMPluginCommonSpecSelector
    """When the plugin's tool is offered to the LLM."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMFileLibraryPlugin(SAMModel):
    """The manifest of a FileLibraryPlugin: a tool that finds files and shows or links them in the chat."""

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of FileLibraryPlugin.",
                "url": "https://docs.smarter.sh/smarter-resources/llmtool/plugin/file-library.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMPluginCommonMetadata
    """The name, description, version, tags and annotations of the Plugin."""
    spec: SAMFileLibraryPluginSpec
    """The settings of the FileLibraryPlugin."""
    status: SAMFileLibraryPluginStatus | None = None
    """
    Read-only.

    Stateful status information about the FileLibraryPlugin, including the external id that its IAM role requires.
    """
