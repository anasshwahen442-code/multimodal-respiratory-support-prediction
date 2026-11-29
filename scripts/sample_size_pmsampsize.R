# Sample size for a clinical prediction model with a binary outcome
# Method: Riley et al., implemented in the 'pmsampsize' package
#
# IMPORTANT: every number in the `scenarios` table below is a PLACEHOLDER.
# Replace them with values taken from published studies of a similar population,
# and cite the sources in docs/sample_size_inputs.md before freezing the SAP.
#
#   prevalence  = expected proportion of patients with the primary outcome
#   cstatistic  = anticipated C-statistic of the largest primary model (M3)
#   parameters  = number of candidate predictor PARAMETERS in that model,
#                 counted BEFORE any selection (spline terms and dummy
#                 variables each count as one parameter)
#
# This script has not been run against real inputs. Check the output
# against the package documentation (?pmsampsize).

# install.packages("pmsampsize")
library(pmsampsize)

scenarios <- data.frame(
  scenario   = c("conservative", "central", "optimistic"),
  prevalence = c(0.10, 0.15, 0.20),   # PLACEHOLDER
  cstatistic = c(0.70, 0.75, 0.80),   # PLACEHOLDER
  parameters = c(40, 30, 30)          # PLACEHOLDER
)

results <- vector("list", nrow(scenarios))
names(results) <- scenarios$scenario

for (i in seq_len(nrow(scenarios))) {
  s <- scenarios[i, ]
  cat("\n==============================\n")
  cat("Scenario:", s$scenario, "\n")
  cat("==============================\n")
  results[[i]] <- pmsampsize(
    type       = "b",
    cstatistic = s$cstatistic,
    parameters = s$parameters,
    prevalence = s$prevalence
  )
  print(results[[i]])
}

# Save the printed output so it can be committed with the SAP.
# Record the minimum sample size and the minimum number of events
# for each scenario in docs/sample_size_inputs.md.
sink("docs/sample_size_output.txt")
for (i in seq_len(nrow(scenarios))) {
  cat("\nScenario:", scenarios$scenario[i], "\n")
  print(results[[i]])
}
sink()
