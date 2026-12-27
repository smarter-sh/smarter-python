"""
CustomDomain: A domain name of your own, from which LLMClients and Proxies are served over https.

See `CustomDomain <https://docs.smarter.sh/smarter-resources/smarter-custom-domain.html>`__ in the Smarter documentation.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import ConfigDict, Field

from smarter.models.sam.base import SAMModel


class SAMCustomDomainMetadata(SAMModel):
    """
    The metadata of a CustomDomain manifest: how people and other manifests refer to the custom domain.

    A custom domain has two names. The domain name, such as ``example.com``, is part of the addresses that visitors
    use, and belongs to ``spec.config.domainName``. The resource name in the metadata, such as ``example_com``, is
    what the owner uses within Smarter: in ``smarter describe``, in the web console's list, and in the
    ``spec.customDomain`` of a Proxy that is served on the domain.

    It is the ``metadata`` section of the manifest that ``smarter apply`` sends, and that ``smarter describe``
    returns.

    **Fields**

    - ``name``: the name of the resource, in snake_case, which is unique among the owner's custom domains.
    - ``description``, ``version``, ``tags`` and ``annotations``: descriptive information, which has no effect on how
      the domain is served.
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


class SAMCustomDomainSpecConfig(SAMModel):
    """
    The configuration of a custom domain: the domain that the organization delegates to Smarter.

    It can be a root domain, or a subdomain that is set aside for Smarter. If the organization delegates a subdomain,
    such as ``ai.example.edu``, its website and email on ``example.edu`` are not affected. If it delegates the root
    domain, Smarter's zone answers for all of the domain's DNS, including the records of any website and email that
    already use it.

    It is the ``spec.config`` section of a CustomDomain manifest.

    **Fields**

    - ``domainName``: the domain, e.g. ``llmclients.example.com``. It is converted to lower case, and a trailing dot
      is removed. It must be a valid host name. Once ``smarter deploy`` has registered the domain, it cannot be
      changed: create another CustomDomain instead.
    """

    domainName: str = Field(..., title="Domainname")
    """
    The domain name, e.g. 'llmclients.example.com'.

    It cannot be changed once the domain has been registered.
    """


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


class SAMCustomDomainSpec(SAMModel):
    """
    The specification of a custom domain: which domain it is, and who in the account may see it.

    It is the part of a CustomDomain manifest that the owner writes, whereas Smarter writes the ``status``. The
    specification doesn't list the applications on the domain. Each LLMClient or Proxy refers to the custom domain,
    and ``status.dependencies`` lists the ones that do.

    **Fields**

    - ``config``: the domain name.
    - ``sharing``: ``private``, the default, or ``shared``. Only the owner sees a private custom domain. The members
      of the owner's account also see a shared one, and can use it for their own Proxies, for example when an
      administrator registers one domain for a whole department.
    """

    config: SAMCustomDomainSpecConfig
    """The domain name that the organization delegates to Smarter."""
    sharing: Sharing | None = Field(None, title="Sharing")
    """
    Who may see the resource: private or shared.

    A private resource is visible to its owner only, not even to the admins of the owner's account. A shared resource is also visible to the members of the owner's account, and of the accounts that it shares its resources with. Optional. The default is private, so applying a manifest without it makes the resource private. Only the Smarter account's own resources default to shared. Example: shared.
    """


class SAMCustomDomainStatus(SAMModel):
    """
    The current state of a custom domain: whether applications can be served on it, and what is missing if not.

    An organization that registers a domain must wait for a change to DNS, which can take a day to take effect. The
    status answers the questions that arise in the meantime: which NS records to add, whether Smarter has seen them,
    and which applications use the domain.

    ``smarter describe`` returns it as the ``status`` of the manifest. It is read-only: a ``status`` in a manifest
    that a client applies is ignored.

    **Fields**

    - ``verificationStatus``: ``Not Verified`` until ``smarter deploy`` registers the domain, ``Verifying`` while
      Smarter waits for the delegation, then ``Verified`` or ``Failed``. LLMClients and Proxies are served on the
      domain only while it is ``Verified``.
    - ``verificationMessage``: the step that is incomplete, e.g. the NS records that the owner must add to the DNS
      settings of the root domain. It is empty once the domain is verified.
    - ``verifiedAt``: the time of the last successful verification. It is empty unless the domain is verified.
    - ``awsHostedZoneId``: the id of the domain's DNS zone, an AWS Route53 hosted zone. It is empty until ``smarter
      deploy`` registers the domain.
    - ``dnsRecords``: the DNS records that Smarter created in the zone, each as ``<name> <ttl> <type> <value>``.
    - ``dependencies``: the LLMClient and the Proxies that use the domain. The domain cannot be deleted while there
      are any.
    - ``accountNumber`` and ``username``: the account and the user name of the user who requested the description.
    - ``recordLocator``, ``created`` and ``modified``: the identifier of the resource, and the times at which it was
      created and last changed.
    """

    accountNumber: str = Field(..., title="Accountnumber")
    """
    The account number of the CustomDomain's owner.

    Read only.
    """
    awsHostedZoneId: str | None = Field(None, title="Awshostedzoneid")
    """
    The AWS Route53 hosted zone of this CustomDomain, once it is registered with smarter deploy.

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
    dnsRecords: list[str] | None = Field(None, title="Dnsrecords")
    """
    The DNS records of the domain's hosted zone.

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
    username: str = Field(..., title="Username")
    """
    The username of the CustomDomain's owner.

    Read only.
    """
    verificationMessage: str | None = Field(None, title="Verificationmessage")
    """
    Why the domain is not verified yet, or why its verification failed.

    Read only.
    """
    verificationStatus: str | None = Field("Not Verified", title="Verificationstatus")
    """
    Not Verified, Verifying, Verified or Failed.

    The domain is Verified when its NS records are delegated to its hosted zone, and its certificate issuer is ready. Read only.
    """
    verifiedAt: datetime | None = Field(None, title="Verifiedat")
    """
    When the domain was verified.

    Read only.
    """


class SAMCustomDomain(SAMModel):
    """
    A CustomDomain manifest: an internet domain of an organization's own, on which Smarter serves its applications.

    An LLMClient that is deployed on Smarter has an address on the platform's domain by default. With a custom domain,
    the people who use the application see the organization's own name instead. For example, a company registers
    ``example.com``, and its customers chat with the LLMClient ``support`` at ``support.example.com``. A university
    registers ``ai.example.edu``, and its developers call an LLM provider through the Proxy ``openai`` at
    ``openai.ai.example.edu``.

    The organization already owns the domain, and keeps it at its registrar. The manifest only tells Smarter which
    domain it is. The applications on it are resources of their own: one LLMClient, and any number of Proxies. An
    LLMClient is attached to the domain with the REST API, ``POST /api/v1/llm-clients/<id>/customdomains/<id>``, and a
    Proxy names it in the ``spec.customDomain`` of its own manifest.

    **From manifest to use**

    1. ``smarter apply`` creates or updates the custom domain. Nothing changes in DNS yet.
    2. ``smarter deploy`` registers the domain, which creates its DNS zone.
    3. The organization delegates the domain to Smarter, by adding the NS records in ``status.verificationMessage`` to
       the domain's DNS settings. This also proves that it controls the domain.
    4. Smarter detects the delegation, and ``status.verificationStatus`` becomes ``Verified``. The LLMClient, if it is
       deployed, and the Proxies that use the domain are then served on it.

    ``smarter describe`` returns the manifest with its current ``status`` at every step.

    .. code-block:: yaml

        apiVersion: smarter.sh/v1
        kind: CustomDomain
        metadata:
          name: example_com
          description: The domain of our support assistant.
          version: 1.0.0
        spec:
          config:
            domainName: example.com

    **Fields**

    - ``metadata``: the name and description of the resource.
    - ``spec``: the domain name, and who may see the resource.
    - ``status``: the state of the domain, such as whether it is verified. Smarter sets it, and ``smarter apply``
      ignores it.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "externalDocs": {
                "description": "The documentation of CustomDomain.",
                "url": "https://docs.smarter.sh/smarter-resources/smarter-custom-domain.html",
            }
        },
    )
    apiVersion: str = Field(..., title="Apiversion")
    """The version of the manifest's format: smarter.sh/v1."""
    kind: str = Field(..., title="Kind")
    """The kind of resource that the manifest declares."""
    metadata: SAMCustomDomainMetadata
    """The name, description, version, tags and annotations of the CustomDomain."""
    spec: SAMCustomDomainSpec
    """The settings of the CustomDomain."""
    status: SAMCustomDomainStatus | None = None
    """
    What Smarter reports about the CustomDomain.

    Read only: it is ignored when a manifest is applied.
    """
