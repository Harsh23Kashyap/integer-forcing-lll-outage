# validate

validate_extension.py: a separately implemented check of the extension, using only NumPy and the standard library. It recomputes the primary difference, its interval, the verdict, the mechanism counts and the secondary curves from results/extension/, recomputes 4 receivers for the first 200 primary draws from the seed, and rejects planted corruptions. It writes results/extension-validation.json once and refuses to overwrite it.
