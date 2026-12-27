Models
======

Every request and response of the SDK is a Pydantic model, as the platform's own API is
(`Smarter ADR-031 <https://docs.smarter.sh/en/latest/adr/031-pydantic-over-json.html>`__). The SDK's models are in :mod:`smarter.models`.

Every model keeps fields that it doesn't declare, so that the SDK keeps working when the platform
adds fields to a response. ``to_dict()`` and ``to_json()`` return a model with the API's own field
names, and a model's extra fields are in ``model_extra``.

SAM models
----------

:mod:`smarter.models.sam` has a typed model of every `manifest <https://docs.smarter.sh/en/latest/smarter-framework/smarter-manifests.html>`__ kind,
e.g. ``SAMLLMClient``, ``SAMGuardrail`` and ``SAMSecret``. ``SAM_MODELS`` maps each kind to its model.

.. code-block:: python

   from smarter.models.sam import SAM_MODELS, SAMLLMClient

   llmclient: SAMLLMClient = client.llm_clients.describe("customer_support").to_sam()
   print(llmclient.spec.config.prompt.provider, llmclient.spec.config.prompt.defaultModel, llmclient.status.deployed)
   print(sorted(SAM_MODELS))

The platform's own manifest models depend on Django, so the SDK can't import them. Its models are
generated from the JSON Schema that the platform publishes for each kind, which is the same schema
that ``client.manifests.json_schema(kind)`` returns, and the tests check that every kind's example
manifest parses. The generated models check a manifest's structure. The platform's models also
apply business rules that a JSON Schema can't express, so validate a manifest with
``client.manifests.validate()`` before you rely on it.

API contracts
-------------

The platform publishes the contracts of its APIs as Pydantic models, and the SDK mirrors them:

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - SDK module
     - Platform contract
   * - :mod:`smarter.models.chat`
     - The `Smarter Chat API contract <https://docs.smarter.sh/en/latest/smarter-framework/smarter-chat/api-contract.html>`__, version 2: an LLMClient's
       configuration (``PromptChatApiConfig``), the prompt API's request and response, the
       prompt's progress events, and the request that Smarter sends to the LLM provider
       (``PromptChatApiProviderRequest``, or ``PromptChatApiAnthropicRequest`` for Anthropic's Messages API).
   * - :mod:`smarter.models.journal`
     - The `Smarter Journal <https://docs.smarter.sh/en/latest/smarter-framework/smarter-api/smarter-journal.html>`__ contract: the envelope of every
       journaled response, its error body, and a journal entry.
   * - :mod:`smarter.models.react`
     - The `Django-React integration <https://docs.smarter.sh/en/latest/smarter-framework/developer-reference/react-integration.html>`__ contract: a
       React app's Vite manifest, and the assets that a template includes, for tools that build React
       apps for a Smarter installation.

The SDK's tests compare the chat and journal mirrors with the platform's committed JSON Schemas
and examples, and fail when the platform adds a field that the SDK doesn't declare yet.

REST models
-----------

The other modules model the REST API's resources, e.g. :class:`~smarter.models.llmclient.LLMClient`,
:class:`~smarter.models.guardrail.Guardrail` and :class:`~smarter.models.vectorstore.Vectorstore`.
Their attributes are snake_case, and they read the API's camelCase fields. Every resource has the
metadata of its manifest (``name``, ``description``, ``version``, ``tags`` and ``annotations``), its
``manifest_url``, and its ``detail_url``: the page of the web console that shows its manifest, the
resources that it uses, and those that use it.
