# Triage model notes

The baseline model combines word and two-word phrase TF-IDF features with logistic
regression. The small CSV is only a runnable starter set; it is not a statistically
meaningful evaluation set. Before reporting a model accuracy number, use a larger
reviewed sample, a held-out split, and per-class precision/recall. Agents can change
the suggested priority in the queue, so the model is a recommendation rather than an
automatic customer-facing decision.
