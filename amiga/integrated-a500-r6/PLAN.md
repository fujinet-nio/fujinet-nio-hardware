# R6 plan
- [x] Separate electrical-baseline project and handover files; preserve J40 and R5.
- [x] Validate clean parity, rules and four-layer reference planes.
- [x] Compare actual buffer/U20 pin orders and candidate orientations.
- [x] Place whole board with GPIO escape room, critical-cell support and edge access; commit unrouted checkpoint/image.
- [x] One disposable routing trial; record version, exact command, scope, elapsed time, joins and failed/excluded nets.
- [x] Native refill/DRC/parity/manufacturing checks and images; compare clean baseline.
- [ ] Optional second placement trial ONLY for a measured obstruction, comparable settings.
- [x] Review recommendation and updated handover commit; STOP.

Production routing and fabrication require later review. Connectivity alone is insufficient.

- [ ] Routability demonstrated: **NOT MET — trial timed out without a saved result.**
Optional revised-placement trial remains unused; there is no measured obstruction supporting a revision. Paused for review, not a production-routing acceptance.

Owner-approved continuation: repeat identical Trial 01 placement/scope with a 12-hour internal budget, no external watchdog. Standalone runner committed; owner will launch. This is a duration-only repeat, not the optional revised-placement trial. Await result review before further work.

Extended trial review complete: 661 joins closed, 75 remain (20 excluded USB). Partial routability demonstrated; critical electrical quality and full connectivity remain unmet. Review evidence committed separately; root PCB remains unrouted. Await focused critical-routing approval.
