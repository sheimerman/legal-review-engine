# contracts/

Synthetic commercial agreements used as experimental inputs.

- **Synthetic only.** No real, confidential or customer-derived agreements may be added here.
- Initial document categories: Master Services Agreements (MSAs) and associated Order Forms.
- Initial clause family: limitation of liability.

Contracts may be authored or deliberately revised while the dataset is being built. During review and recorded experimental runs they are immutable inputs: record the contract version used. The system must never modify them.

Contract sets should be able to represent each document availability status (charter §7): *available*, *exists but unavailable*, *not yet created* and *unknown*. These must stay distinguishable so dependency handling and withheld determinations can be tested.
