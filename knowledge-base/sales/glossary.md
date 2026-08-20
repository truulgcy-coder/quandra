# Glossary

Terms used across agent instructions, the knowledge base, and test
scenarios in Quandra OS.

| Term | Meaning |
|---|---|
| **Lead** | A new, not-yet-qualified contact reaching Quandra for the first time (or first time on this topic). |
| **Route** | One of the 6 canonical destinations in `routing/routing-targets.yaml`. |
| **Handoff** | The structured object (`routing/handoff-schema.yaml`) the Sales Agent produces and the Master Router forwards. |
| **Placeholder route** | A route whose owning agent isn't built yet; currently falls back to `human_review` with `intended_route` tagged. |
| **Question budget** | The hard cap (5) on lead-facing questions the Sales Agent may ask before a routing decision, per `agents/sales-agent/qualification-flow.md`. |
| **Escalation trigger** | A condition that forces an immediate route to `human_review`, bypassing normal qualification. |
| **Bypass trigger** | A Master Router-level condition that skips the Sales Agent entirely and goes straight to `human_review`. |
| **CRM field** | A structured data point the Sales Agent collects, defined per category in `agents/sales-agent/crm-schema.yaml`. |
| **Secondary route** | A lower-priority second goal a lead expresses, captured but not fully qualified. |
| **Beauty professional** | Salon owner, independent stylist, booth renter, or similar — one of Quandra's two served audiences, not a routing category on its own. |
