"""Typed Pydantic data contracts for all connectors and the degraded-mode brief."""

from __future__ import annotations

# Literal: define a variable that can only be from a few words
from typing import Literal

# BaseModel: check correct type of variables
# Field: Allows to add description to a varible
from pydantic import BaseModel, Field

# Every upstream source reports one of these explicit states instead of crashing the server.
'''
ok: It worked and got the data.
not_found: The site answered, but it did not have anything for that company.
rate_limited: We sent too many requests too fast, so the site blocked us for now.
timeout: The site took too long to answer, so our server stopped waiting.
circuit_open: That site kept failing recently, so our server skipped calling it to avoid wasting time.
denied: The person asking is not allowed to see this data.
error: Something else went wrong.
'''
SourceHealth = Literal[
    "ok",
    "not_found",
    "rate_limited",
    "timeout",
    "circuit_open",
    "denied",
    "error",
]

# We start a new group of related variables called SecFilingRecord.
# then put (BaseModel) after the name so pydantic will check all the variables inside it.
class SecFilingRecord(BaseModel):
    """One normalized SEC filing with a direct citation URL."""

    form: str = Field(description="SEC form type, e.g. 10-K, 10-Q, or 8-K")
    filing_date: str = Field(description="YYYY-MM-DD date submitted to the SEC")
    
    #'|' in report_date can be text OR empty (None).
    # default=None means if it's not given a value, it is set to None.
    report_date: str | None = Field(default=None, description="Reporting period end date")
    accession_number: str = Field(description="Unique SEC filing identifier")
    
    # 'None = None' does the same thing as default=None, just shorter without Field.
    primary_doc_description: str | None = None
    filing_url: str = Field(description="Direct link to the official SEC Archives document")


class SecFilingsResult(BaseModel):
    status: SourceHealth
    ticker: str | None = None
    cik: str | None = None
    legal_name: str | None = None

    # list[SecFilingRecord]: a list where every item is a SecFilingRecord.
    # Field(default_factory=list): if it's not given a list, Python creates a new empty list [].
    filings: list[SecFilingRecord] = Field(default_factory=list)
    warning: str | None = None


class CompanyProfileResult(BaseModel):
    status: SourceHealth
    title: str | None = None
    description: str | None = None
    summary: str | None = None
    page_url: str | None = None
    warning: str | None = None


class HnMention(BaseModel):
    title: str
    created_at: str
    points: int
    num_comments: int
    hn_url: str
    article_url: str | None = None


class HnSignalsResult(BaseModel):
    status: SourceHealth
    query: str
    mentions: list[HnMention] = Field(default_factory=list)
    warning: str | None = None


class InternalContractResult(BaseModel):
    status: SourceHealth
    ticker: str | None = None
    company_name: str | None = None
    tier: str | None = None
    annual_spend_usd: int | None = None
    security_status: str | None = None
    renewal_date: str | None = None
    notes: str | None = None
    warning: str | None = None


class VendorBriefResponse(BaseModel):
    """Combined partial-failure-safe envelope returned by get_vendor_brief."""

    query: str
    caller_role: str
    generated_at_utc: str

    # dict[str, SourceHealth]: pairs of values. Each key is text (str), and each value must be one of the 7 SourceHealth strings.
    # Example: {"sec_edgar": "ok", "wikipedia": "error"}.
    source_status: dict[str, SourceHealth]
    warnings: list[str]
    sec_edgar: SecFilingsResult
    wikipedia: CompanyProfileResult
    hacker_news: HnSignalsResult
    internal_contract: InternalContractResult

# Test first run with 
# uv run python -c "from vendor_mcp.config import load_settings; from vendor_mcp.models import VendorBriefResponse; s = load_settings(); print('Config OK ->', s.sec_user_agent); print('Brief fields ->', list(VendorBriefResponse.model_fields.keys()))"