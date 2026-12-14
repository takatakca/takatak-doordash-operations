# Public template data dictionary

These CSV files are **schemas only**. Keep them header-only in this public repository. Populate copies only in a private location explicitly authorized by the owner. Do not copy source documents, merchant identifiers, case references, customer information, amounts, correspondence or private links into GitHub.

## `cases.csv`

| Column | Meaning |
| --- | --- |
| `case_id` | Private reference assigned to the support case. |
| `topic` | Short issue category, not a copied message. |
| `store_reference` | Private reference to the relevant store. |
| `status` | Use only an evidence-backed state: observed, requested, awaiting response, confirmed, closed or unknown. |
| `source_reference` | Private pointer to the original support thread or source document. |
| `last_verified` | Timestamp of the last direct check; retain its timezone. |
| `next_action` | The next authorized step, not an assumed outcome. |
| `owner` | Person responsible for the next step, recorded only in private storage. |
| `deadline` | Source-backed deadline with timezone where applicable. |
| `amount` | Amount exactly as stated by the source; do not infer or aggregate it here. |
| `currency` | Currency associated with the amount. |
| `evidence_reference` | Private pointer to evidence supporting the recorded status. |

## `financial-statements.csv`

| Column | Meaning |
| --- | --- |
| `period` | Period covered; distinguish a completed month from month-to-date. |
| `report_type` | Source report type, using the source's own label. |
| `scope` | Businesses, stores and date range included, recorded privately. |
| `status` | Separate requested, generated, downloaded, archived and reconciled states. |
| `source_file_reference` | Private reference to the unmodified original export. |
| `private_storage_reference` | Private location where the original and working copy are retained. |
| `exported_at` | Time the export was generated or downloaded, with timezone. |
| `reconciled_at` | Time the reconciliation was completed, with timezone. |
| `notes` | Private exceptions and unresolved differences; never paste correspondence. |

## `store-routing.csv`

| Column | Meaning |
| --- | --- |
| `store_reference` | Private reference to one store. |
| `brand` | Brand associated with that store. |
| `location_reference` | Private reference to the premises/location. |
| `current_protocol` | Directly observed receiving protocol. |
| `requested_protocol` | Protocol requested from the provider; not proof of activation. |
| `legacy_provider_status` | Observed status of the previous provider/integration. |
| `replacement_ready` | Whether the replacement device/route is actually ready. |
| `test_status` | Result of an observed test order, or unknown if not tested. |
| `last_verified` | Timestamp of the direct check, with timezone. |
| `next_action` | Next authorized step. |

## Evidence discipline

- A request is not a confirmation. A closed case is not proof the operational issue is resolved.
- A protocol listed in a support reply is not proof of current provisioning or successful order receipt.
- Preserve original exports unchanged. Keep complete calendar months separate from current month-to-date.
- Do not double-count subtotals or infer a refund, credit, settlement or current balance without source evidence.
- Never put populated rows in this public repository. The automated validator rejects data rows and obvious private-content patterns without printing matched values.
