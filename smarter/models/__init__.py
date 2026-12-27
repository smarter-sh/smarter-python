"""
The SDK's models of the Smarter api's requests and responses.

Every model is a Pydantic model that keeps fields it does not declare, so that the SDK keeps
working when the platform adds fields. See :mod:`smarter.models.base`.

- :mod:`smarter.models.sam`: a typed model of every SAM manifest kind, e.g. ``SAMLLMClient``
- :mod:`smarter.models.chat`: the Smarter Chat api contract, e.g. ``PromptChatApiConfig``
- :mod:`smarter.models.journal`: the Smarter Journal api contract
- :mod:`smarter.models.react`: the Django-React integration contract, e.g. ``ViteManifest``
- the other modules: the REST api's resources, e.g. ``LLMClient`` and ``Guardrail``
"""

from .account import Account, AccountContact, User, UserProfile
from .base import SmarterModel, SmarterResource
from .chat import (
    PromptChatApiAnthropicRequest,
    PromptChatApiConfig,
    PromptChatApiMessage,
    PromptChatApiProgressEvent,
    PromptChatApiPromptResponse,
    PromptChatApiPromptResult,
    PromptChatApiProviderRequest,
)
from .extension import (
    ExtensionActionResult,
    ExtensionDetail,
    ExtensionList,
    ExtensionRegistry,
    ExtensionRegistryEntry,
    ExtensionSummary,
)
from .guardrail import Guardrail, GuardrailEvaluation, GuardrailEvent, GuardrailEvents
from .journal import (
    JournalEntry,
    JournalPage,
    SAMJournalApiErrorBody,
    SmarterJournaledResponse,
)
from .kinds import SAMKinds
from .llmclient import (
    LLMClient,
    LLMClientApiKey,
    LLMClientCustomDomain,
    LLMClientExtension,
    LLMClientPlugin,
)
from .llmhost import (
    DiscoveredModel,
    DiscoveredModels,
    LLMHost,
    LLMHostLogs,
    LLMHostPlan,
    LLMHostReport,
    LLMHostStatus,
)
from .manifest import KindInfo, Manifest, ManifestList, ManifestMetadata
from .mcpclient import (
    MCPClient,
    MCPClientStatus,
    MCPClientTools,
    MCPTool,
    MCPToolResult,
)
from .misc import (
    OrchestrationRun,
    OrchestrationStep,
    Orchestrator,
    PromptPluginUsage,
    PromptSession,
    PromptToolCall,
    Provider,
    ProviderModel,
    Proxy,
    Secret,
    Vectorsearch,
    VectorsearchResults,
)
from .platform import PlatformStatus, PlatformVersion, WhoAmI
from .plugin import Plugin
from .react import ReactAppAssets, ReactAppBuildInfo, ViteManifest, ViteManifestChunk
from .usage import DataExport, DataExportOverview, TokenUsage, TokenUsagePoint
from .vectorstore import (
    Vectorstore,
    VectorstoreDocument,
    VectorstoreDocumentDeleted,
    VectorstoreDocuments,
    VectorstoreDocumentsAdded,
    VectorstoreRestored,
    VectorstoreSearchResult,
    VectorstoreSearchResults,
    VectorstoreSnapshot,
    VectorstoreSnapshots,
    VectorstoreStatus,
)

__all__ = [
    "Account",
    "AccountContact",
    "DataExport",
    "DataExportOverview",
    "DiscoveredModel",
    "DiscoveredModels",
    "ExtensionActionResult",
    "ExtensionDetail",
    "ExtensionList",
    "ExtensionRegistry",
    "ExtensionRegistryEntry",
    "ExtensionSummary",
    "Guardrail",
    "GuardrailEvaluation",
    "GuardrailEvent",
    "GuardrailEvents",
    "JournalEntry",
    "JournalPage",
    "KindInfo",
    "LLMClient",
    "LLMClientApiKey",
    "LLMClientCustomDomain",
    "LLMClientExtension",
    "LLMClientPlugin",
    "LLMHost",
    "LLMHostLogs",
    "LLMHostPlan",
    "LLMHostReport",
    "LLMHostStatus",
    "MCPClient",
    "MCPClientStatus",
    "MCPClientTools",
    "MCPTool",
    "MCPToolResult",
    "Manifest",
    "ManifestList",
    "ManifestMetadata",
    "OrchestrationRun",
    "OrchestrationStep",
    "Orchestrator",
    "PlatformStatus",
    "PlatformVersion",
    "Plugin",
    "PromptChatApiAnthropicRequest",
    "PromptChatApiConfig",
    "PromptChatApiMessage",
    "PromptChatApiProgressEvent",
    "PromptChatApiPromptResponse",
    "PromptChatApiPromptResult",
    "PromptChatApiProviderRequest",
    "PromptPluginUsage",
    "PromptSession",
    "PromptToolCall",
    "ReactAppAssets",
    "ReactAppBuildInfo",
    "Provider",
    "ProviderModel",
    "Proxy",
    "SAMJournalApiErrorBody",
    "SAMKinds",
    "Secret",
    "SmarterJournaledResponse",
    "SmarterModel",
    "SmarterResource",
    "TokenUsage",
    "TokenUsagePoint",
    "User",
    "UserProfile",
    "Vectorsearch",
    "VectorsearchResults",
    "Vectorstore",
    "VectorstoreDocument",
    "VectorstoreDocumentDeleted",
    "VectorstoreDocuments",
    "VectorstoreDocumentsAdded",
    "VectorstoreRestored",
    "VectorstoreSearchResult",
    "VectorstoreSearchResults",
    "VectorstoreSnapshot",
    "VectorstoreSnapshots",
    "VectorstoreStatus",
    "ViteManifest",
    "ViteManifestChunk",
    "WhoAmI",
]
