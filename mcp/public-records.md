---
layout: default
title: "Public records MCP server"
description: "An MCP server that lets AI agents pull US and French business registries, contractor licenses, LEI records, and Medicare provider data as Apify Actors."
permalink: /mcp/public-records/
---
# MCP server for public records: business registries, licences and providers

Find newly registered LLCs in the supported US states. You can also check existing business names, officers, contractor licenses, LEIs and healthcare providers. Each tool runs on your Apify account as part of the [Apify Public Data MCP](/) catalog.

For a recurring export, choose a separate `feed_id` for each territory and run one job at a time. Your Apify storage remembers IDs for 93 days. Repeat a capped window before it expires and use `registry_key` to reconcile interrupted exports. Omit the key to replay a window. A high `shared_address_count` can indicate a shared office. It does not invalidate individual registrations.

For a repeatable watchlist rather than a one-off lookup, follow the [CMS healthcare-provider change-monitoring tutorial](/tutorials/monitor-healthcare-provider-changes/).

## Additional domestic LLC feeds

| Official data via Apify | MCP tool | Coverage |
|---|---|---|
| [Pennsylvania](https://apify.com/captainhandsome/pa-new-llc-filings) | `pennsylvania_new_llc_filings` | Active registrations by creation date, updated monthly. Multiple parties collapse to one filing. |
| [Iowa](https://apify.com/captainhandsome/ia-new-llc-filings) | `iowa_new_llc_filings` | Active LLCs by effective date in a monthly snapshot. Check the home office fields. |

## What an agent can ask

- "Which domestic LLCs appeared in Miami in the past four calendar days?" -> florida_new_filings_search(mode="filings", city="Miami", days=4)
- "List up to ten new Denver LLCs." -> colorado_new_llc_filings(city="Denver", days=7)
- "Find New York articles of organization." -> new_york_new_llc_filings(days=7)
- "Find registrations in Stamford." -> connecticut_new_llc_filings(city="Stamford")
- "Show the most recent published report for Portland." -> oregon_new_llc_registrations(city="Portland")

- "Is Acme LLC registered in Florida?" -> florida_new_filings_search(search_query="Acme LLC")
- "Which Florida companies list Jane Doe as an officer?" -> florida_officer_search(search_query="Doe")
- "Is Acme a licensed California contractor?" -> california_contractor_license_search(search_query="Acme")
- "Look up the LEI for Siemens." -> gleif_lei_search(query="Siemens")
- "List Medicare-certified hospitals in Houston." -> cms_healthcare_provider_search(state="TX", city="Houston")

## Tools

### us_business_entity_search - Florida & Alabama Business Entity Search

Searches Florida and Alabama registries in one call.

| Argument | Required | What it does |
|---|---|---|
| search_query | Yes | Business name to search. |
| states | No | States to search; default: florida, alabama. |
| max_results | No | Records to bill; default: 10. |
| include_details | No | Adds registered agent, filing date and addresses; Florida also adds officers and FEI/EIN; default: false. |

Returns: source, entity_name, entity_id, document_number, status, entity_type, location, date_filed, registered_agent, fei_ein, officers_list

Price: $0.0025 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/us-business-entity-search)

Not for: single-state or officer search.

### alabama_business_search - Alabama Business Entity Registry Search

Searches Alabama business-entity records by name.

| Argument | Required | What it does |
|---|---|---|
| search_query | Yes | Alabama business name. |
| max_results | No | Records to bill; default: 10. |
| include_details | No | Adds formation date, agent; default: false. |

Returns: entity_id, entity_name, entity_type, status, location, formation_date, registered_agent, principal_address

Price: $0.0025 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/al-business-entity-search)

Not for: other states or officer search.

### florida_new_filings_search - Florida Sunbiz Business Entity Search - New LLC Filings

Search Florida Sunbiz by company name or download new domestic LLC filings by publication date, city and ZIP. Export document IDs, filing dates and addresses. Skip previously delivered IDs on scheduled runs.

Use search_query for a name lookup. Set mode to filings for published files. The publication window can extend beyond filed_from and filed_through to include late entries. Use max_results to cap the call at 1 to 100 rows.

Returns: entity_name, document_number, status, entity_type, date_filed, fei_ein, state_of_formation, principal_address, mailing_address, registered_agent, registered_agent_address, officers, last_event, last_event_date, last_annual_report_year, last_annual_report_date, registry_key, publication_date, city, address_state, zip_code, shared_address_count, source_url

The base price is $0.003 per result plus $0.001 Actor-start per GB of allocated memory, with a one-GB minimum. [Open the Actor in Apify](https://apify.com/captainhandsome/fl-sos-new-filings)

### colorado_new_llc_filings - Colorado New LLC Filings by City & ZIP | Colorado SOS

Find newly formed domestic LLCs from Colorado’s Secretary of State by formation date, principal city and ZIP. Review shared addresses before importing a Denver or Colorado Springs list into your CRM.

Choose a rolling window with days or set both start_date and end_date. Filter by city or five-digit ZIP. Use max_results to cap the call at 1 to 100 rows.

Returns: registry_key, entity_name, document_number, entity_type, state_of_formation, date_filed, publication_date, city, address_state, zip_code, status, principal_address, shared_address_count, source_url

The base price is $0.003 per result plus $0.001 Actor-start per GB of allocated memory, with a one-GB minimum. [Open the Actor in Apify](https://apify.com/captainhandsome/co-new-llc-filings)

### new_york_new_llc_filings - New York New LLC Filings | NY DOS Articles of Organization

Export newly formed New York domestic LLCs by date from NY DOS articles of organization. Get one record per DOS ID with filing and effective dates. Skip previously delivered entities.

The state feed covers 30 processing days. A filer may be an intermediary, so no business address is inferred. Use max_results to cap the call at 1 to 100 rows.

Returns: registry_key, entity_name, document_number, entity_type, state_of_formation, date_filed, source_url, filing_id, effective_date

The base price is $0.003 per result plus $0.001 Actor-start per GB of allocated memory, with a one-GB minimum. [Open the Actor in Apify](https://apify.com/captainhandsome/ny-new-llc-filings)

### connecticut_new_llc_filings - Connecticut New LLC Filings | CT Business Registry

Track domestic LLC registrations in Connecticut by registration date and business location. Foreign registrations are excluded. ZIP codes retain their leading zeros in JSON.

Choose a rolling window with days or set both start_date and end_date. Filter by city or five-digit ZIP. Use max_results to cap the call at 1 to 100 rows.

Returns: registry_key, entity_name, document_number, entity_type, state_of_formation, date_filed, publication_date, city, address_state, zip_code, status, principal_address, shared_address_count, source_url

The base price is $0.003 per result plus $0.001 Actor-start per GB of allocated memory, with a one-GB minimum. [Open the Actor in Apify](https://apify.com/captainhandsome/ct-new-llc-filings)

### oregon_new_llc_registrations - Oregon New LLC Registrations | Monthly SOS Report

Read domestic LLCs with a principal place of business in the latest available Oregon monthly report. Agent, member and mailing rows are excluded. The report can lag. Check report_month in SUMMARY and date_filed before using a list.

This report can lag by a month or more. Inspect date_filed before relying on freshness. Use max_results to cap the call at 1 to 100 rows.

Returns: registry_key, entity_name, document_number, entity_type, state_of_formation, date_filed, publication_date, city, address_state, zip_code, status, principal_address, shared_address_count, source_url

The base price is $0.003 per result plus $0.001 Actor-start per GB of allocated memory, with a one-GB minimum. [Open the Actor in Apify](https://apify.com/captainhandsome/or-new-llc-filings)

### florida_officer_search - Florida Sunbiz Officer and Registered Agent Search

Searches Florida Sunbiz by officer or agent name.

| Argument | Required | What it does |
|---|---|---|
| search_query | Yes | Officer or agent name. |
| max_results | No | Records to bill; default: 10. |
| include_details | No | Adds status, filing date; default: false. |

Returns: officer_name, entity_name, document_number, detail_url, entity_type, status, date_filed, principal_address

Price: $0.003 per result plus $0.001 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/fl-sunbiz-officer-search)

Not for: company-name search or other states.

### california_contractor_license_search - California CSLB Contractor License Search

Searches California CSLB records by name.

| Argument | Required | What it does |
|---|---|---|
| search_query | Yes | Contractor or business name. |
| max_results | No | Records to bill; default: 10. |
| include_details | No | Adds dates, classifications; default: false. |

Returns: contractor_name, license_number, name_type, city, status, business_entity, issue_date, expire_date

Price: $0.003 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/ca-contractor-license-search)

Not for: Oregon or non-contractor trades.

### us_contractor_license_search - US Multi-State Contractor License Search

Searches CA CSLB and OR CCB records in one call.

| Argument | Required | What it does |
|---|---|---|
| search_query | Yes | Business or person name. |
| states | No | States to search; default: california, oregon. |
| max_results | No | Records to bill; default: 10. |
| include_details | No | Adds bonding, insurance; default: false. |

Returns: source, business_name, contractor_name, license_number, status, city, name_type, business_entity

Price: $0.003 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/us-contractor-license-search)

Not for: single-state or entity registries.

### gleif_lei_search - GLEIF Legal Entity Identifier Search

Searches GLEIF for Legal Entity Identifiers.

| Argument | Required | What it does |
|---|---|---|
| query | Yes | Name, LEI, or free text. |
| search_mode | No | name/fulltext/lei; default: name. |
| country | No | ISO country filter. |
| jurisdiction | No | Jurisdiction code filter. |
| status | No | Operating status filter. |
| include_relationships | No | Adds parent/subsidiary data; default: false. |
| max_results | No | Records to retrieve; default: 10. |

Returns: lei, legal_name, status, registration_status, jurisdiction, legal_form_name, registered_as, registered_at_name, legal_country, legal_city, corroboration_level, next_renewal_date, gleif_profile_url

Price: $0.003 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/gleif-lei-search)

Not for: SEC filings or state registries.

### french_company_search - French Company Registry Search (SIRENE)

Searches France's SIRENE company register.

| Argument | Required | What it does |
|---|---|---|
| query | Yes | Company name or keyword. |
| department | No | Department code filter. |
| naf_code | No | NAF/APE activity code filter. |
| active_only | No | Active companies only; default: true. |
| max_results | No | Records to retrieve; default: 10. |

Returns: siren, name, legal_name, status, naf_code, hq_city, employees, revenue

Price: $0.002 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/french-company-search)

Not for: US environmental or finance data.

### cms_healthcare_provider_search - CMS Healthcare Provider Search

Searches CMS directories for Medicare-certified facilities.

| Argument | Required | What it does |
|---|---|---|
| provider_types | No | Directory types; default: hospitals. |
| state | Yes | State or territory. |
| city | No | City filter, exact match. |
| zip | No | ZIP code filter. |
| county | No | County filter, exact match. |
| name_contains | No | Substring of provider name. |
| max_results | No | Records to bill; default: 10. |

Returns: provider_type, ccn, name, address, city, state, zip, county, phone, ownership, subtype, star_rating, certification_date, beds, chain, emergency_services

Price: $0.005 per result plus $0.0005 Actor-start per run (free-tier price; 10-30% lower on paid Apify plans)

Store listing: [Apify Store](https://apify.com/captainhandsome/cms-healthcare-provider-search)

Not for: clinical trials or licensing.

## Pairs well with

- us_census_geocoder - adds census tract and county FIPS to a registry address - [Store](https://apify.com/captainhandsome/us-census-geocoder)
- sec_edgar_filings - pulls 10-K, 10-Q, and 8-K filings for a company found in a registry search - [Store](https://apify.com/captainhandsome/sec-edgar-filings-search)

## Install the MCP server

The server is a Python stdio MCP server published on PyPI as `apify-data-scrapers`. Every tool runs an Apify Actor on **your own** Apify account, so you need a free Apify account and its API token (Apify Console -> Settings -> Integrations).

**Claude Desktop / Claude Code** - add to `claude_desktop_config.json` (or `.mcp.json`):

```json
{
  "mcpServers": {
    "apify-scrapers": {
      "command": "uvx",
      "args": ["apify-data-scrapers"],
      "env": { "APIFY_TOKEN": "YOUR_APIFY_API_TOKEN" }
    }
  }
}
```

**Cursor** - Settings -> MCP -> Add server, same command (`uvx apify-data-scrapers`) and the `APIFY_TOKEN` environment variable.

**Smithery** - one-click install from [smithery.ai/servers/jlucasmcrell/apify-scrapers](https://smithery.ai/servers/jlucasmcrell/apify-scrapers).

**Without an MCP client** - the same Actors are callable from Python (`apify-client`), Node.js, n8n, Make or the Apify Console; see the [project README](/).

## Other use-case pages

- [/mcp/sec-edgar/](/mcp/sec-edgar/)
- [/mcp/google-maps/](/mcp/google-maps/)
- [/mcp/job-search/](/mcp/job-search/)
- [/mcp/government-data/](/mcp/government-data/)
- [/](/) - home page, all 49 tools

## FAQ

**How does authentication work?** Requires `APIFY_TOKEN`; runs bill the caller's own Apify account.

**How fast are these tools?** Most searches take 10-30 seconds; multi-state tools take 15-45 seconds, and `gleif_lei_search` takes 5-30 seconds. All are timeout-capped at 120 seconds.

**What isn't this data?** Not job listings, procurement awards, SEC filings, or clinical trial data; `gleif_lei_search` covers only LEI holders, and CMS data covers only Medicare-certified facilities.

**How are results returned?** JSON records, one row per match, with the fields listed under "Returns" for each tool.
