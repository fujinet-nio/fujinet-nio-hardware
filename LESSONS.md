# Routing is hard

- Concentrate on routing-aware component placement.

Otherwise we spend considerable effort getting components positioned correctly in functional clusters, but ideally we'd have performed preliminary routing of those clusters before considering placement complete.

For example, rotating a buffer by 180 degrees could eliminate several crossovers. Moving a capacitor by 1 mm might free a critical via location. Shifting an IC by 2 mm might open an entire routing channel.

- Placement and routing should be iterative. Validate critical component escapes before freezing placement.
- Distinguish engineering requirements from proposed implementation choices. Our original USB corridor is a perfect example.
- Validate saved CAD geometry independently. The PNS transaction defect demonstrated why successful tool responses are insufficient.
- Use intermediate commits as recovery points. Allow the agent to continue working autonomously across successful checkpoints.
